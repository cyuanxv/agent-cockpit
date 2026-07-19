from __future__ import annotations

import json
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "task_workspace.py"


def run(
    args: list[str],
    *,
    cwd: Path | None = None,
    check: bool = True,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        args,
        cwd=cwd,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if check and result.returncode:
        raise AssertionError(
            f"command failed: {args}\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
    return result


def git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return run(["git", "-C", str(repo), *args], check=check)


class TaskWorkspaceIntegrationTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = Path(tempfile.mkdtemp(prefix="cockpit-task-test-"))
        self.root = self.temp / "cockpit"
        self.root_remote = self.temp / "cockpit.git"
        self.kb = self.root / "nested" / "kb"
        self.kb_remote = self.temp / "kb.git"
        self._make_repo(self.root, self.root_remote, root_repo=True)
        self._make_repo(self.kb, self.kb_remote)
        self.policy = self.temp / "policy.json"
        self._write_policy()

    def tearDown(self) -> None:
        shutil.rmtree(self.temp, ignore_errors=True)

    def _make_repo(self, repo: Path, remote: Path, *, root_repo: bool = False) -> None:
        repo.mkdir(parents=True)
        run(["git", "init", "-b", "main", str(repo)])
        git(repo, "config", "user.name", "Cockpit Test")
        git(repo, "config", "user.email", "cockpit-test@example.invalid")
        if root_repo:
            (repo / ".gitignore").write_text(
                ".worktrees/\n.cockpit-runs/\nnested/kb/\nnested/bad/\n",
                encoding="utf-8",
            )
            (repo / "conflict").mkdir()
            (repo / "conflict" / "marker.txt").write_text("tracked\n", encoding="utf-8")
        (repo / "README.md").write_text(f"# {repo.name}\n", encoding="utf-8")
        git(repo, "add", "README.md", *(".gitignore", "conflict/marker.txt") if root_repo else ())
        git(repo, "commit", "-m", "初始化测试仓库")
        run(["git", "init", "--bare", str(remote)])
        git(repo, "remote", "add", "origin", str(remote))
        git(repo, "push", "-u", "origin", "main")

    def _write_policy(
        self,
        *,
        root_integration: str = "direct_main",
        root_auto_merge: bool = False,
        include_bad: bool = False,
    ) -> None:
        repositories = {
            "cockpit": {
                "path": ".",
                "mount_path": ".",
                "base_branch": "main",
                "base_ref": "origin/main",
                "remote": "origin",
                "integration": root_integration,
                "auto_merge": root_auto_merge,
            },
            "kb": {
                "path": "nested/kb",
                "mount_path": "nested/kb",
                "base_branch": "main",
                "base_ref": "origin/main",
                "remote": "origin",
                "integration": "manual",
                "auto_merge": False,
            },
        }
        if include_bad:
            bad = self.root / "nested" / "bad"
            bad_remote = self.temp / "bad.git"
            self._make_repo(bad, bad_remote)
            repositories["bad"] = {
                "path": "nested/bad",
                "mount_path": "conflict",
                "base_branch": "main",
                "base_ref": "origin/main",
                "remote": "origin",
                "integration": "manual",
                "auto_merge": False,
            }
        self.policy.write_text(
            json.dumps(
                {
                    "version": 1,
                    "branch_prefix": "task/",
                    "workspace_repo": "cockpit",
                    "repositories": repositories,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

    def cli(
        self,
        *args: str,
        check: bool = True,
        env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        return run(
            [
                sys.executable,
                str(SCRIPT),
                "--root",
                str(self.root),
                "--registry",
                str(self.policy),
                *args,
            ],
            check=check,
            env=env,
        )

    def state(self, task_id: str) -> dict:
        path = self.root / ".cockpit-runs" / "task-workspaces" / task_id / "state.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def test_multi_repo_start_prepare_and_cleanup(self) -> None:
        self.cli("start", "multi-one", "--repo", "kb")
        state = self.state("multi-one")
        workspace = Path(state["workspace"])
        kb_worktree = workspace / "nested" / "kb"
        self.assertTrue((workspace / ".git").exists())
        self.assertTrue((kb_worktree / ".git").exists())
        self.assertEqual(git(workspace, "branch", "--show-current").stdout.strip(), "task/multi-one")
        self.assertEqual(git(kb_worktree, "branch", "--show-current").stdout.strip(), "task/multi-one")

        (workspace / "root-change.txt").write_text("root\n", encoding="utf-8")
        (kb_worktree / "kb-change.txt").write_text("kb\n", encoding="utf-8")
        self.cli(
            "prepare",
            "multi-one",
            "--repo",
            "cockpit",
            "--path",
            "root-change.txt",
            "--message",
            "新增根仓测试文件",
        )
        self.cli(
            "prepare",
            "multi-one",
            "--repo",
            "kb",
            "--path",
            "kb-change.txt",
            "--message",
            "新增知识库测试文件",
        )
        inspected = self.cli("status", "multi-one", "--json")
        payload = json.loads(inspected.stdout)
        self.assertEqual({item["ahead"] for item in payload["inspection"]}, {1})

        self.cli("cleanup", "multi-one")
        self.assertFalse(workspace.exists())
        self.assertEqual(
            git(self.root, "show-ref", "--verify", "refs/heads/task/multi-one").returncode,
            0,
        )
        self.assertEqual(
            git(self.kb, "show-ref", "--verify", "refs/heads/task/multi-one").returncode,
            0,
        )

    def test_prepare_rejects_non_chinese_sensitive_and_dirty_cleanup(self) -> None:
        self.cli("start", "guard-one")
        workspace = Path(self.state("guard-one")["workspace"])
        (workspace / "normal.txt").write_text("normal\n", encoding="utf-8")
        checked = self.cli(
            "prepare",
            "guard-one",
            "--repo",
            "cockpit",
            "--path",
            "normal.txt",
            "--message",
            "检查普通测试文件",
            "--check-only",
        )
        self.assertIn("已撤销本次暂存", checked.stdout)
        self.assertEqual(git(workspace, "diff", "--cached", "--name-only").stdout, "")
        (workspace / "credentials.json").write_text(
            '{"api_key":"example-secret-token-for-guard-tests"}\n',
            encoding="utf-8",
        )
        english = self.cli(
            "prepare",
            "guard-one",
            "--repo",
            "cockpit",
            "--path",
            "credentials.json",
            "--message",
            "add credentials",
            check=False,
        )
        self.assertEqual(english.returncode, 2)
        self.assertIn("必须包含中文", english.stderr)
        sensitive = self.cli(
            "prepare",
            "guard-one",
            "--repo",
            "cockpit",
            "--path",
            "credentials.json",
            "--message",
            "新增凭据文件",
            check=False,
        )
        self.assertEqual(sensitive.returncode, 2)
        self.assertIn("凭据形状", sensitive.stderr)
        self.assertEqual(git(workspace, "diff", "--cached", "--name-only").stdout, "")

        refused = self.cli("cleanup", "guard-one", check=False)
        self.assertEqual(refused.returncode, 2)
        self.assertIn("dirty Worktree", refused.stderr)
        (workspace / "credentials.json").unlink()
        (workspace / "normal.txt").unlink()
        self.cli("cleanup", "guard-one")

    def test_repair_restores_deleted_worktree(self) -> None:
        self.cli("start", "repair-one")
        workspace = Path(self.state("repair-one")["workspace"])
        git(self.root, "worktree", "remove", str(workspace))
        report = self.cli("repair", "repair-one")
        self.assertIn("缺失 Worktree", report.stdout)
        self.assertFalse(workspace.exists())
        restored = self.cli("repair", "repair-one", "--restore-worktrees")
        self.assertIn("已恢复", restored.stdout)
        self.assertTrue(workspace.exists())
        self.cli("cleanup", "repair-one")

    def test_finish_requires_confirmation_and_fast_forwards_remote(self) -> None:
        self.cli("start", "finish-one")
        workspace = Path(self.state("finish-one")["workspace"])
        (workspace / "finished.txt").write_text("done\n", encoding="utf-8")
        self.cli(
            "prepare",
            "finish-one",
            "--repo",
            "cockpit",
            "--path",
            "finished.txt",
            "--message",
            "完成远端快进测试",
        )
        task_head = git(workspace, "rev-parse", "HEAD").stdout.strip()
        remote_before = run(
            ["git", "--git-dir", str(self.root_remote), "rev-parse", "main"]
        ).stdout.strip()
        dry = self.cli("finish", "finish-one", "--dry-run")
        self.assertIn("push_fast_forward_main", dry.stdout)
        self.assertEqual(
            run(["git", "--git-dir", str(self.root_remote), "rev-parse", "main"]).stdout.strip(),
            remote_before,
        )
        denied = self.cli("finish", "finish-one", check=False)
        self.assertEqual(denied.returncode, 2)
        self.assertIn("--confirm", denied.stderr)
        stale_lock = self.root / ".cockpit-runs" / "task-workspaces" / ".finish.lock"
        stale_lock.mkdir()
        (stale_lock / "owner.json").write_text(
            '{"task_id":"old-task","pid":99999999}\n',
            encoding="utf-8",
        )
        self.cli("finish", "finish-one", "--confirm", "完成并合并")
        self.assertEqual(
            run(["git", "--git-dir", str(self.root_remote), "rev-parse", "main"]).stdout.strip(),
            task_head,
        )
        self.cli("cleanup", "finish-one")

    def test_partial_start_records_recovery_and_preserves_created_root(self) -> None:
        self._write_policy(include_bad=True)
        failed = self.cli("start", "partial-one", "--repo", "bad", check=False)
        self.assertEqual(failed.returncode, 2)
        state = self.state("partial-one")
        self.assertEqual(state["status"], "recovery_required")
        workspace = Path(state["workspace"])
        self.assertTrue(workspace.exists())
        self.assertEqual(state["repositories"][1]["worktree_path"], "")
        self.cli("abort", "partial-one")
        self.cli("cleanup", "partial-one")
        self.assertFalse(workspace.exists())

    def test_launch_prints_all_runtime_commands_without_starting_clients(self) -> None:
        self.cli("start", "launch-one")
        workspace = Path(self.state("launch-one")["workspace"])
        expected = {
            "codex-app": f"codex app {workspace}",
            "codex": f"codex -C {workspace}",
            "claude": f"cd {workspace} && claude",
            "gemini": f"cd {workspace} && gemini",
            "kimi": f"cd {workspace} && kimi",
        }
        for runtime, snippet in expected.items():
            result = self.cli("launch", "launch-one", "--runtime", runtime)
            self.assertIn(snippet, result.stdout)
            self.assertIn("仅打印命令", result.stdout)
        self.cli("cleanup", "launch-one")

    def test_pull_request_policy_pushes_branch_and_records_draft_pr(self) -> None:
        self._write_policy(root_integration="pull_request")
        fake_bin = self.temp / "fake-bin"
        fake_bin.mkdir()
        fake_gh = fake_bin / "gh"
        fake_gh.write_text(
            """#!/usr/bin/env bash
if [[ "$1 $2" == "pr view" ]]; then
  exit 1
fi
if [[ "$1 $2" == "pr create" ]]; then
  echo "https://example.invalid/pull/1"
  exit 0
fi
exit 0
""",
            encoding="utf-8",
        )
        fake_gh.chmod(0o755)
        env = dict(os.environ)
        env["PATH"] = f"{fake_bin}:{env['PATH']}"

        self.cli("start", "pr-one")
        workspace = Path(self.state("pr-one")["workspace"])
        (workspace / "pr.txt").write_text("pr\n", encoding="utf-8")
        self.cli(
            "prepare",
            "pr-one",
            "--repo",
            "cockpit",
            "--path",
            "pr.txt",
            "--message",
            "新增草稿请求测试",
        )
        self.cli("finish", "pr-one", "--confirm", "完成并合并", env=env)
        state = self.state("pr-one")
        self.assertEqual(state["status"], "waiting")
        self.assertEqual(state["repositories"][0]["phase"], "waiting_review")
        self.assertEqual(
            state["repositories"][0]["pr_url"],
            "https://example.invalid/pull/1",
        )
        remote_branch = run(
            [
                "git",
                "--git-dir",
                str(self.root_remote),
                "show-ref",
                "--verify",
                "refs/heads/task/pr-one",
            ]
        )
        self.assertIn("refs/heads/task/pr-one", remote_branch.stdout)
        self.cli("cleanup", "pr-one")

    def test_finish_refreshes_policy_and_stops_at_new_manual_gate(self) -> None:
        self.cli("start", "policy-one")
        workspace = Path(self.state("policy-one")["workspace"])
        (workspace / "policy.txt").write_text("policy\n", encoding="utf-8")
        self.cli(
            "prepare",
            "policy-one",
            "--repo",
            "cockpit",
            "--path",
            "policy.txt",
            "--message",
            "新增政策刷新测试",
        )
        remote_before = run(
            ["git", "--git-dir", str(self.root_remote), "rev-parse", "main"]
        ).stdout.strip()
        self._write_policy(root_integration="manual")
        plan = self.cli("finish", "policy-one", "--dry-run")
        self.assertIn('"action": "manual"', plan.stdout)
        self.cli("finish", "policy-one", "--confirm", "完成并合并")
        state = self.state("policy-one")
        self.assertEqual(state["repositories"][0]["phase"], "manual_required")
        self.assertEqual(
            run(["git", "--git-dir", str(self.root_remote), "rev-parse", "main"]).stdout.strip(),
            remote_before,
        )
        self.cli("cleanup", "policy-one")


if __name__ == "__main__":
    unittest.main()
