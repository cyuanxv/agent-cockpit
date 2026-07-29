#!/usr/bin/env python3
"""Cockpit multi-repository task worktree manager.

Uses only the Python standard library and Git/GitHub CLIs. Persistent state lives
outside disposable worktrees so partial multi-repository operations can resume.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from typing import Any, Iterable, Iterator

from . import config as cockpit_config


STATE_VERSION = 1
TASK_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{1,79}$")
SENSITIVE_BASENAMES = {
    ".env",
    "credentials.json",
    "runtime-config.json",
    "id_rsa",
    "id_ed25519",
}
SENSITIVE_NAME_PARTS = ("credential", "private-key", "private_key")
SECRET_PATTERNS = [
    re.compile(rb"AKIA[0-9A-Z]{16}"),
    re.compile(rb"gh[pousr]_[A-Za-z0-9]{24,}"),
    re.compile(rb"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(
        rb"""(?ix)
        (?:api[_-]?key|access[_-]?token|client[_-]?secret|password)
        \s*[:=]\s*["'][^"' \r\n]{12,}["']
        """
    ),
]


class WorkspaceError(RuntimeError):
    """User-actionable workspace failure."""


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def run(
    args: Iterable[str],
    *,
    cwd: Path | None = None,
    check: bool = True,
    input_text: str | None = None,
) -> subprocess.CompletedProcess[str]:
    command = [str(part) for part in args]
    result = subprocess.run(
        command,
        cwd=str(cwd) if cwd else None,
        input=input_text,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if check and result.returncode:
        message = result.stderr.strip() or result.stdout.strip() or "未知错误"
        raise WorkspaceError(f"命令失败（{shlex.join(command)}）：{message}")
    return result


def git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return run(["git", "-C", str(repo), *args], check=check)


def canonical_root(explicit: str | None) -> Path:
    configured = explicit or os.environ.get("COCKPIT_ROOT")
    if configured:
        root = Path(configured).expanduser().resolve()
        result = git(
            root,
            "rev-parse",
            "--path-format=absolute",
            "--git-common-dir",
            check=False,
        )
        if result.returncode:
            raise WorkspaceError(f"not a Git workspace root: {root}")
        common = Path(result.stdout.strip()).resolve()
        if common.name != ".git" or common.parent != root:
            raise WorkspaceError(f"not the canonical Git workspace root: {root}")
        return root
    result = run(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        cwd=Path.cwd(),
        check=False,
    )
    if result.returncode:
        raise WorkspaceError("当前目录不在 Cockpit Git 仓库内；请传 --root。")
    common = Path(result.stdout.strip()).resolve()
    if common.name != ".git":
        raise WorkspaceError(f"无法从 Git common dir 识别规范仓根：{common}")
    return common.parent


def load_registry(root: Path, registry_arg: str | None) -> tuple[Path, dict[str, Any]]:
    try:
        return cockpit_config.load_config(root, registry_arg)
    except cockpit_config.ConfigError as exc:
        raise WorkspaceError(str(exc)) from exc


def validate_task_id(task_id: str) -> str:
    if not TASK_ID_RE.fullmatch(task_id):
        raise WorkspaceError(
            "task-id 只允许 2-80 位 ASCII 字母、数字、点、下划线和连字符，且首位为字母或数字。"
        )
    return task_id


def state_base(root: Path) -> Path:
    return root / ".cockpit-runs" / "task-workspaces"


def state_path(root: Path, task_id: str) -> Path:
    return state_base(root) / task_id / "state.json"


def state_schema_error(value: Any) -> str | None:
    if not isinstance(value, dict):
        return "state must be an object"
    if value.get("version") != STATE_VERSION:
        return f"unsupported state version: {value.get('version')}"
    for field in ("task_id", "status", "workspace"):
        if not isinstance(value.get(field), str) or not value[field]:
            return f"state.{field} must be a non-empty string"
    repositories = value.get("repositories")
    if not isinstance(repositories, list) or not repositories:
        return "state.repositories must be a non-empty array"
    required = {
        "key",
        "source_repo",
        "mount_path",
        "branch",
        "base_ref",
        "base_sha",
        "phase",
    }
    for index, record in enumerate(repositories):
        if not isinstance(record, dict):
            return f"state.repositories[{index}] must be an object"
        missing = sorted(
            field
            for field in required
            if not isinstance(record.get(field), str) or not record[field]
        )
        if missing:
            return (
                f"state.repositories[{index}] missing non-empty fields: "
                + ", ".join(missing)
            )
        worktree_path = record.get("worktree_path")
        if not isinstance(worktree_path, str):
            return f"state.repositories[{index}].worktree_path must be a string"
    return None


def atomic_write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=".state-", suffix=".json", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temp_name)


def load_state(root: Path, task_id: str) -> dict[str, Any]:
    path = state_path(root, validate_task_id(task_id))
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise WorkspaceError(f"任务状态不存在：{task_id}") from exc
    except json.JSONDecodeError as exc:
        raise WorkspaceError(f"任务状态损坏：{path}: {exc}") from exc
    schema_error = state_schema_error(state)
    if schema_error:
        raise WorkspaceError(f"任务状态损坏：{path}: {schema_error}")
    return state


def save_state(root: Path, state: dict[str, Any]) -> None:
    state["updated_at"] = now_utc()
    atomic_write_json(state_path(root, state["task_id"]), state)


def add_event(state: dict[str, Any], kind: str, message: str, repo: str | None = None) -> None:
    event: dict[str, Any] = {"at": now_utc(), "kind": kind, "message": message}
    if repo:
        event["repo"] = repo
    state.setdefault("events", []).append(event)


def repo_worktree_list(repo: Path) -> list[dict[str, str]]:
    text = git(repo, "worktree", "list", "--porcelain").stdout
    entries: list[dict[str, str]] = []
    current: dict[str, str] = {}
    for line in text.splitlines():
        if not line:
            if current:
                entries.append(current)
                current = {}
            continue
        key, _, value = line.partition(" ")
        current[key] = value
    if current:
        entries.append(current)
    return entries


def checked_repo_path(root: Path, policy: dict[str, Any]) -> Path:
    configured = Path(policy["path"]).expanduser()
    if policy.get("external"):
        candidate = configured.resolve()
        try:
            candidate.relative_to(root)
        except ValueError:
            pass
        else:
            raise WorkspaceError(
                f"external repository is inside the workspace root: {candidate}"
            )
    else:
        candidate = (root / configured).resolve()
        try:
            candidate.relative_to(root)
        except ValueError as exc:
            raise WorkspaceError(
                f"repository path escapes the workspace root: {configured}"
            ) from exc
    result = git(candidate, "rev-parse", "--is-inside-work-tree", check=False)
    if result.returncode or result.stdout.strip() != "true":
        raise WorkspaceError(f"不是可用的 Git 仓库：{candidate}")
    top = Path(git(candidate, "rev-parse", "--show-toplevel").stdout.strip()).resolve()
    if top != candidate:
        raise WorkspaceError(f"政策路径不是独立 Git 仓根：{candidate}（实际仓根 {top}）")
    return candidate


def dirty_counts(repo: Path) -> tuple[int, int]:
    tracked = git(repo, "status", "--porcelain=v1", "-uno").stdout.splitlines()
    untracked = git(repo, "ls-files", "--others", "--exclude-standard").stdout.splitlines()
    return len(tracked), len(untracked)


def task_branch(prefix: str, task_id: str) -> str:
    return f"{prefix}{task_id}"


def select_repo_keys(registry: dict[str, Any], requested: list[str]) -> list[str]:
    repositories = registry["repositories"]
    unknown = sorted(set(requested) - set(repositories))
    if unknown:
        raise WorkspaceError(f"未登记的仓库键：{', '.join(unknown)}")
    workspace_repo = registry["workspace_repo"]
    keys = [workspace_repo, *requested]
    unique = list(dict.fromkeys(keys))
    mounts = [registry["repositories"][key]["mount_path"] for key in unique]
    if len(mounts) != len(set(mounts)):
        raise WorkspaceError("所选仓库存在重复 mount_path，拒绝创建重叠 Worktree。")
    return sorted(
        unique,
        key=lambda key: (
            len(Path(repositories[key]["mount_path"]).parts),
            repositories[key]["mount_path"],
        ),
    )


def preflight_start(
    root: Path,
    registry: dict[str, Any],
    keys: list[str],
    task_id: str,
    *,
    no_fetch: bool,
) -> list[dict[str, Any]]:
    branch = task_branch(registry.get("branch_prefix", "task/"), task_id)
    if run(["git", "check-ref-format", f"refs/heads/{branch}"], check=False).returncode:
        raise WorkspaceError(f"任务分支名无效：{branch}")
    workspace_key = registry["workspace_repo"]
    workspace_source = checked_repo_path(
        root, registry["repositories"][workspace_key]
    )
    for key in keys:
        mount = registry["repositories"][key]["mount_path"]
        if mount == ".":
            continue
        ignored = git(
            workspace_source,
            "check-ignore",
            "--quiet",
            "--no-index",
            "--",
            f"{mount.rstrip('/')}/.cockpit-mount",
            check=False,
        )
        if ignored.returncode:
            raise WorkspaceError(
                f"mount_path must be ignored by the workspace repository: {mount}; "
                "add it to .gitignore before starting the task"
            )
    records: list[dict[str, Any]] = []
    for key in keys:
        policy = registry["repositories"][key]
        repo = checked_repo_path(root, policy)
        remote = policy.get("remote")
        if remote and not no_fetch:
            git(repo, "fetch", remote)
        base_ref = policy["base_ref"]
        base = git(repo, "rev-parse", "--verify", f"{base_ref}^{{commit}}", check=False)
        if base.returncode:
            raise WorkspaceError(f"{key} 无法解析基线 {base_ref}。")
        existing = git(repo, "show-ref", "--verify", f"refs/heads/{branch}", check=False)
        if existing.returncode == 0:
            raise WorkspaceError(f"{key} 已存在任务分支 {branch}；请改 task-id 或运行 repair。")
        tracked, untracked = dirty_counts(repo)
        records.append(
            {
                "key": key,
                "source_repo": str(repo),
                "mount_path": policy["mount_path"],
                "worktree_path": "",
                "branch": branch,
                "base_branch": policy["base_branch"],
                "base_ref": base_ref,
                "base_sha": base.stdout.strip(),
                "remote": remote,
                "integration": policy["integration"],
                "auto_merge": bool(policy.get("auto_merge")),
                "phase": "planned",
                "commits": [],
                "canonical_dirty": {
                    "tracked": tracked,
                    "untracked": untracked,
                },
            }
        )
    return records


def cmd_repos(args: argparse.Namespace) -> int:
    root = canonical_root(args.root)
    registry_path, registry = load_registry(root, args.registry)
    print(f"政策文件：{registry_path}")
    print("KEY\t集成策略\t基线\t路径\t说明")
    for key, policy in registry["repositories"].items():
        print(
            "\t".join(
                [
                    key,
                    policy["integration"],
                    policy["base_ref"],
                    policy["path"],
                    policy.get("policy_note", ""),
                ]
            )
        )
    return 0


def cmd_start(args: argparse.Namespace) -> int:
    root = canonical_root(args.root)
    registry_path, registry = load_registry(root, args.registry)
    task_id = validate_task_id(args.task_id)
    output_state = state_path(root, task_id)
    if output_state.exists():
        raise WorkspaceError(f"任务已存在：{task_id}；运行 status 或 repair。")
    keys = select_repo_keys(registry, args.repo)
    workspace = root / ".worktrees" / "tasks" / task_id / "workspace"
    if workspace.exists():
        raise WorkspaceError(f"目标工作区已存在但没有状态文件：{workspace}")
    records = preflight_start(root, registry, keys, task_id, no_fetch=args.no_fetch)
    state: dict[str, Any] = {
        "version": STATE_VERSION,
        "task_id": task_id,
        "created_at": now_utc(),
        "updated_at": now_utc(),
        "status": "starting",
        "workspace": str(workspace),
        "registry_path": str(registry_path),
        "repositories": records,
        "events": [],
    }
    add_event(state, "start", "全部仓库预检通过。")
    save_state(root, state)
    try:
        for record in records:
            mount = record["mount_path"]
            target = workspace if mount == "." else workspace / mount
            if target.exists() or target.is_symlink():
                raise WorkspaceError(f"Worktree 目标已存在：{target}")
            target.parent.mkdir(parents=True, exist_ok=True)
            git(
                Path(record["source_repo"]),
                "worktree",
                "add",
                "-b",
                record["branch"],
                str(target),
                record["base_sha"],
            )
            record["worktree_path"] = str(target)
            record["phase"] = "active"
            add_event(state, "worktree_created", str(target), record["key"])
            save_state(root, state)
    except Exception as exc:
        state["status"] = "recovery_required"
        add_event(state, "error", str(exc))
        save_state(root, state)
        raise
    state["status"] = "active"
    add_event(state, "ready", "任务工作区已创建。")
    save_state(root, state)
    print(f"任务：{task_id}")
    print(f"工作区：{workspace}")
    print(f"分支：{records[0]['branch']}")
    for record in records:
        dirty = record["canonical_dirty"]
        suffix = ""
        if dirty["tracked"] or dirty["untracked"]:
            suffix = (
                f"；原目录 dirty（tracked={dirty['tracked']}, "
                f"untracked={dirty['untracked']}），未复制进任务空间"
            )
        print(f"- {record['key']}: {record['worktree_path']}{suffix}")
    print("下一步：在上述工作区内继续任务。")
    return 0


def inspect_record(record: dict[str, Any]) -> dict[str, Any]:
    path_text = record.get("worktree_path", "")
    path = Path(path_text) if path_text else None
    info: dict[str, Any] = {
        "key": record["key"],
        "phase": record.get("phase"),
        "worktree_path": path_text,
        "exists": bool(path and path.exists()),
        "branch": None,
        "head": None,
        "dirty": None,
        "ahead": None,
    }
    if not path or not path.exists():
        return info
    branch = git(path, "branch", "--show-current", check=False)
    head = git(path, "rev-parse", "HEAD", check=False)
    status = git(path, "status", "--porcelain=v1", "-uall", check=False)
    ahead = git(path, "rev-list", "--count", f"{record['base_sha']}..HEAD", check=False)
    info.update(
        {
            "branch": branch.stdout.strip() if branch.returncode == 0 else None,
            "head": head.stdout.strip() if head.returncode == 0 else None,
            "dirty": bool(status.stdout.strip()) if status.returncode == 0 else None,
            "changes": len(status.stdout.splitlines()) if status.returncode == 0 else None,
            "ahead": int(ahead.stdout.strip()) if ahead.returncode == 0 else None,
        }
    )
    return info


def branch_is_integrated(record: dict[str, Any]) -> bool:
    source_text = record.get("source_repo")
    branch = record.get("branch")
    base_ref = record.get("base_ref")
    if not source_text or not branch or not base_ref:
        return False
    source = Path(source_text)
    if not source.exists():
        return False
    integrated = git(
        source,
        "merge-base",
        "--is-ancestor",
        branch,
        base_ref,
        check=False,
    )
    return integrated.returncode == 0


def print_state_summary(state: dict[str, Any], *, as_json: bool) -> None:
    inspected = [inspect_record(record) for record in state["repositories"]]
    if as_json:
        print(json.dumps({**state, "inspection": inspected}, ensure_ascii=False, indent=2))
        return
    print(f"任务：{state['task_id']}")
    print(f"状态：{state['status']}")
    print(f"工作区：{state['workspace']}")
    for item in inspected:
        if not item["exists"]:
            print(f"- {item['key']}: MISSING；阶段={item['phase']}")
            continue
        print(
            f"- {item['key']}: 阶段={item['phase']}；分支={item['branch']}；"
            f"ahead={item['ahead']}；dirty={item['dirty']}；改动={item.get('changes')}"
        )


def cmd_status(args: argparse.Namespace) -> int:
    root = canonical_root(args.root)
    if args.all:
        base = state_base(root)
        states = []
        if base.exists():
            for path in sorted(base.glob("*/state.json")):
                with contextlib.suppress(json.JSONDecodeError):
                    states.append(json.loads(path.read_text(encoding="utf-8")))
        if args.json:
            print(json.dumps(states, ensure_ascii=False, indent=2))
        else:
            for state in states:
                print(f"{state['task_id']}\t{state['status']}\t{state['workspace']}")
        return 0
    if not args.task_id:
        raise WorkspaceError("status 需要 task-id，或使用 --all。")
    print_state_summary(load_state(root, args.task_id), as_json=args.json)
    return 0


def get_record(state: dict[str, Any], key: str) -> dict[str, Any]:
    for record in state["repositories"]:
        if record["key"] == key:
            return record
    raise WorkspaceError(f"任务未选择仓库：{key}")


def normalize_declared_paths(paths: list[str]) -> list[str]:
    normalized: list[str] = []
    for text in paths:
        path = Path(text)
        if path.is_absolute() or ".." in path.parts or text in {"", "."}:
            raise WorkspaceError(f"--path 必须是仓库内具体相对路径：{text!r}")
        normalized.append(path.as_posix().rstrip("/"))
    return list(dict.fromkeys(normalized))


def path_is_declared(path: str, declared: list[str]) -> bool:
    return any(path == item or path.startswith(f"{item}/") for item in declared)


def staged_paths(repo: Path) -> list[str]:
    result = git(repo, "diff", "--cached", "--name-only", "-z")
    return [part for part in result.stdout.split("\0") if part]


def unstaged_sensitive_check(
    repo: Path,
    paths: list[str],
    *,
    allow_sensitive: bool,
    allow_large: bool,
    max_bytes: int,
) -> None:
    for path in paths:
        basename = Path(path).name.lower()
        if not allow_sensitive and (
            basename in SENSITIVE_BASENAMES
            or basename.startswith(".env.")
            or any(part in basename for part in SENSITIVE_NAME_PARTS)
        ):
            raise WorkspaceError(f"拒绝凭据形状文件：{path}；需要人工复核。")
        size = git(repo, "cat-file", "-s", f":{path}", check=False)
        if size.returncode:
            continue
        file_size = int(size.stdout.strip())
        if file_size > max_bytes and not allow_large:
            raise WorkspaceError(
                f"暂存文件超过 {max_bytes} bytes：{path} ({file_size})；需要 --allow-large。"
            )
        if allow_sensitive or file_size > 2 * 1024 * 1024:
            continue
        blob = subprocess.run(
            ["git", "-C", str(repo), "show", f":{path}"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
        if blob.returncode or b"\0" in blob.stdout[:8192]:
            continue
        for pattern in SECRET_PATTERNS:
            if pattern.search(blob.stdout):
                raise WorkspaceError(f"暂存内容疑似包含密钥：{path}；需要人工复核。")


def cmd_prepare(args: argparse.Namespace) -> int:
    root = canonical_root(args.root)
    _, registry = load_registry(root, args.registry)
    state = load_state(root, args.task_id)
    record = get_record(state, args.repo)
    repo = Path(record["worktree_path"])
    if not repo.exists():
        raise WorkspaceError(f"Worktree 不存在：{repo}；先运行 repair。")
    message_pattern = registry.get("commit_message_pattern")
    if message_pattern and not re.search(message_pattern, args.message):
        raise WorkspaceError(
            "commit message does not match configured commit_message_pattern"
        )
    declared = normalize_declared_paths(args.path)
    existing_staged = staged_paths(repo)
    if existing_staged:
        raise WorkspaceError(
            "仓库已有暂存内容，拒绝吸收未知范围：" + ", ".join(existing_staged[:10])
        )
    git(repo, "diff", "--check")
    git(repo, "add", "--", *declared)
    staged = staged_paths(repo)
    try:
        if not staged:
            raise WorkspaceError("显式路径没有可提交改动。")
        outside = [path for path in staged if not path_is_declared(path, declared)]
        if outside:
            raise WorkspaceError("暂存范围越界：" + ", ".join(outside))
        git(repo, "diff", "--cached", "--check")
        unstaged_sensitive_check(
            repo,
            staged,
            allow_sensitive=args.allow_sensitive,
            allow_large=args.allow_large,
            max_bytes=args.max_bytes,
        )
        if args.check_only:
            git(repo, "reset", "--quiet", "HEAD", "--", *declared, check=False)
            print("检查通过；已撤销本次暂存（--check-only）。")
            return 0
        git(repo, "commit", "-m", args.message)
    except BaseException:
        git(repo, "reset", "--quiet", "HEAD", "--", *declared, check=False)
        raise
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    record.setdefault("commits", []).append(
        {
            "sha": head,
            "message": args.message,
            "paths": staged,
            "at": now_utc(),
        }
    )
    record["phase"] = "committed"
    state["status"] = "active"
    add_event(state, "commit", f"{head[:12]} {args.message}", record["key"])
    save_state(root, state)
    print(f"{record['key']} 已提交：{head[:12]} {args.message}")
    print("下一步：继续任务；全部完成后先运行 finish --dry-run。")
    return 0


def repo_finish_plan(record: dict[str, Any]) -> dict[str, Any]:
    terminal = {
        "complete": "already_complete",
        "local_complete": "already_complete",
        "waiting_review": "waiting_review",
        "manual_required": "manual",
        "no_changes": "no_changes",
        "cleaned": "already_cleaned",
    }
    if record.get("phase") in terminal:
        return {
            "key": record["key"],
            "action": terminal[record["phase"]],
            "reason": f"phase={record['phase']}",
        }
    path = Path(record["worktree_path"])
    if not path.exists():
        return {"key": record["key"], "action": "repair", "reason": "worktree missing"}
    info = inspect_record(record)
    if info["dirty"]:
        return {"key": record["key"], "action": "blocked", "reason": "worktree dirty"}
    if not info["ahead"]:
        return {"key": record["key"], "action": "no_changes", "reason": "no commits"}
    integration = record["integration"]
    if integration == "manual":
        return {"key": record["key"], "action": "manual", "reason": "repository policy"}
    if integration == "local_only":
        return {"key": record["key"], "action": "local_fast_forward"}
    if integration == "pull_request":
        return {
            "key": record["key"],
            "action": "push_and_pull_request",
            "auto_merge": record["auto_merge"],
        }
    if integration == "direct_main":
        return {"key": record["key"], "action": "push_fast_forward_main"}
    return {"key": record["key"], "action": "blocked", "reason": f"unknown {integration}"}


def refresh_finish_policies(
    root: Path,
    state: dict[str, Any],
    registry_arg: str | None,
) -> None:
    registry_path, registry = load_registry(root, registry_arg)
    current = registry["repositories"]
    for record in state["repositories"]:
        key = record["key"]
        if key not in current:
            raise WorkspaceError(f"仓库 {key} 已从当前政策表移除，拒绝继续收尾。")
        policy = current[key]
        for stable_field in ("base_branch", "remote"):
            if policy.get(stable_field) != record.get(stable_field):
                raise WorkspaceError(
                    f"{key} 的 {stable_field} 在任务期间改变；请人工复核后重新启动任务。"
                )
        old = (record.get("integration"), record.get("auto_merge"))
        new = (policy["integration"], bool(policy.get("auto_merge")))
        record["integration"], record["auto_merge"] = new
        if old != new:
            add_event(
                state,
                "policy_refreshed",
                f"integration/auto_merge: {old} -> {new}",
                key,
            )
    state["registry_path"] = str(registry_path)


@contextlib.contextmanager
def finish_lock(root: Path, task_id: str) -> Iterator[None]:
    lock = state_base(root) / ".finish.lock"
    try:
        lock.mkdir(parents=True)
    except FileExistsError:
        owner = lock / "owner.json"
        detail: dict[str, Any] = {}
        if owner.exists():
            with contextlib.suppress(json.JSONDecodeError):
                detail = json.loads(owner.read_text(encoding="utf-8"))
        pid = detail.get("pid")
        alive = False
        if isinstance(pid, int):
            try:
                os.kill(pid, 0)
                alive = True
            except ProcessLookupError:
                alive = False
            except PermissionError:
                alive = True
        if alive:
            raise WorkspaceError(
                "另一个任务正在收尾：" + json.dumps(detail, ensure_ascii=False)
            )
        shutil.rmtree(lock, ignore_errors=True)
        try:
            lock.mkdir(parents=True)
        except FileExistsError as exc:
            raise WorkspaceError("收尾锁发生竞争，请稍后重试。") from exc
    atomic_write_json(lock / "owner.json", {"task_id": task_id, "pid": os.getpid(), "at": now_utc()})
    try:
        yield
    finally:
        shutil.rmtree(lock, ignore_errors=True)


def find_base_worktree(source_repo: Path, base_branch: str) -> Path | None:
    wanted = f"refs/heads/{base_branch}"
    for entry in repo_worktree_list(source_repo):
        if entry.get("branch") == wanted:
            return Path(entry["worktree"])
    return None


def finish_local_only(record: dict[str, Any]) -> None:
    source = Path(record["source_repo"])
    base_worktree = find_base_worktree(source, record["base_branch"])
    if not base_worktree:
        raise WorkspaceError(
            f"{record['key']} 的 {record['base_branch']} 没有已检出 Worktree，拒绝直接改 ref。"
        )
    if git(base_worktree, "status", "--porcelain=v1", "-uall").stdout.strip():
        raise WorkspaceError(f"{record['key']} 的本地基线 Worktree dirty，拒绝快进。")
    git(base_worktree, "merge", "--ff-only", record["branch"])
    record["phase"] = "local_complete"


def finish_direct_main(record: dict[str, Any]) -> None:
    remote = record.get("remote")
    if not remote:
        raise WorkspaceError(f"{record['key']} direct_main 缺少 remote。")
    repo = Path(record["worktree_path"])
    git(repo, "push", remote, f"{record['branch']}:{record['base_branch']}")
    record["phase"] = "complete"


def gh_existing_pr(repo: Path, branch: str) -> dict[str, Any] | None:
    result = run(
        ["gh", "pr", "view", branch, "--json", "url,state,isDraft,headRefOid"],
        cwd=repo,
        check=False,
    )
    if result.returncode:
        return None
    with contextlib.suppress(json.JSONDecodeError):
        return json.loads(result.stdout)
    return None


def finish_pull_request(record: dict[str, Any], task_id: str) -> None:
    repo = Path(record["worktree_path"])
    remote = record.get("remote")
    if not remote:
        raise WorkspaceError(f"{record['key']} pull_request 缺少 remote。")
    if not shutil.which("gh"):
        raise WorkspaceError("找不到 gh CLI；任务分支尚未推送。")
    git(repo, "push", "-u", remote, record["branch"])
    record["phase"] = "branch_pushed"
    existing_pr = gh_existing_pr(repo, record["branch"])
    current_head = git(repo, "rev-parse", "HEAD").stdout.strip()
    if (
        existing_pr
        and existing_pr.get("state") == "MERGED"
        and existing_pr.get("headRefOid") == current_head
    ):
        record["pr_url"] = existing_pr.get("url")
        record["phase"] = "complete"
        return
    url = (
        existing_pr.get("url")
        if existing_pr and existing_pr.get("state") == "OPEN"
        else None
    )
    if not url:
        created = run(
            [
                "gh",
                "pr",
                "create",
                "--draft",
                "--base",
                record["base_branch"],
                "--head",
                record["branch"],
                "--title",
                f"任务：{task_id}",
                "--body",
                "由 Cockpit 多会话任务工作区创建。请按仓库政策审查后合并。",
            ],
            cwd=repo,
        )
        url = created.stdout.strip().splitlines()[-1]
    record["pr_url"] = url
    if not record["auto_merge"]:
        record["phase"] = "waiting_review"
        return
    run(["gh", "pr", "ready", record["branch"]], cwd=repo, check=False)
    merged = run(
        ["gh", "pr", "merge", record["branch"], "--merge"],
        cwd=repo,
        check=False,
    )
    if merged.returncode:
        record["phase"] = "waiting_review"
        record["merge_message"] = merged.stderr.strip() or merged.stdout.strip()
    else:
        record["phase"] = "complete"


def overall_finish_status(state: dict[str, Any]) -> str:
    phases = {record.get("phase") for record in state["repositories"]}
    if "recovery_required" in phases:
        return "recovery_required"
    if phases <= {"complete", "local_complete", "no_changes", "cleaned"}:
        return "finished"
    return "waiting"


def clear_stale_error_metadata(record: dict[str, Any]) -> list[str]:
    if record.get("phase") != "complete":
        return []
    cleared = [
        field for field in ("last_error", "merge_message") if record.get(field)
    ]
    for field in cleared:
        record.pop(field, None)
    return cleared


def reconcile_integrated_record(record: dict[str, Any]) -> str | None:
    previous_phase = record.get("phase")
    if previous_phase not in {"recovery_required", "waiting_review"}:
        return None
    path_text = record.get("worktree_path", "")
    if not path_text or not Path(path_text).exists():
        return None
    info = inspect_record(record)
    if info["dirty"]:
        return None
    branch = record.get("branch")
    base_ref = record.get("base_ref")
    if not branch or not base_ref:
        return None
    if not branch_is_integrated(record):
        return None
    record["phase"] = "complete"
    clear_stale_error_metadata(record)
    return f"{branch} is contained in {base_ref} (previous={previous_phase})"


def perform_finish(root: Path, state: dict[str, Any]) -> None:
    plans = [repo_finish_plan(record) for record in state["repositories"]]
    blocked = [plan for plan in plans if plan["action"] in {"blocked", "repair"}]
    if blocked:
        raise WorkspaceError("收尾预检失败：" + json.dumps(blocked, ensure_ascii=False))
    with finish_lock(root, state["task_id"]):
        for record, plan in zip(state["repositories"], plans):
            if record.get("phase") in {"complete", "local_complete", "waiting_review", "manual_required", "no_changes"}:
                continue
            action = plan["action"]
            try:
                if action in {"already_complete", "already_cleaned", "waiting_review"}:
                    continue
                if action == "no_changes":
                    record["phase"] = "no_changes"
                elif action == "manual":
                    record["phase"] = "manual_required"
                elif action == "local_fast_forward":
                    finish_local_only(record)
                elif action == "push_fast_forward_main":
                    finish_direct_main(record)
                elif action == "push_and_pull_request":
                    finish_pull_request(record, state["task_id"])
                else:
                    raise WorkspaceError(f"不支持的收尾动作：{action}")
                clear_stale_error_metadata(record)
                add_event(state, "finish_step", f"{action} -> {record['phase']}", record["key"])
                save_state(root, state)
            except Exception as exc:
                record["phase"] = "recovery_required"
                record["last_error"] = str(exc)
                state["status"] = "recovery_required"
                add_event(state, "finish_error", str(exc), record["key"])
                save_state(root, state)
                raise
        state["status"] = overall_finish_status(state)
        add_event(state, "finish", f"收尾状态：{state['status']}")
        save_state(root, state)


def cmd_finish(args: argparse.Namespace) -> int:
    root = canonical_root(args.root)
    _, registry = load_registry(root, args.registry)
    state = load_state(root, args.task_id)
    refresh_finish_policies(root, state, args.registry)
    plans = [repo_finish_plan(record) for record in state["repositories"]]
    print(json.dumps(plans, ensure_ascii=False, indent=2))
    if args.dry_run:
        phrase = registry.get("finish_confirmation", "integrate")
        print(
            "No side effects were performed. After explicit user authorization, "
            f"rerun with `--confirm {phrase}`."
        )
        return 0
    phrase = registry.get("finish_confirmation", "integrate")
    if args.confirm != phrase:
        raise WorkspaceError(f"external integration requires --confirm {phrase}")
    perform_finish(root, state)
    print_state_summary(state, as_json=False)
    return 0


def cmd_abort(args: argparse.Namespace) -> int:
    root = canonical_root(args.root)
    state = load_state(root, args.task_id)
    state["status"] = "aborted"
    add_event(state, "abort", "任务已终止；Worktree 和分支均保留。")
    save_state(root, state)
    print("任务已标记 aborted；Worktree、分支和状态均保留。")
    print("下一步：确认文件已提交或备份后，单独运行 cleanup。")
    return 0


def restore_missing_worktrees(root: Path, state: dict[str, Any]) -> list[str]:
    messages: list[str] = []
    records = sorted(
        state["repositories"],
        key=lambda record: len(Path(record["mount_path"]).parts),
    )
    for record in records:
        path_text = record.get("worktree_path", "")
        target = (
            Path(path_text)
            if path_text
            else (
                Path(state["workspace"])
                if record["mount_path"] == "."
                else Path(state["workspace"]) / record["mount_path"]
            )
        )
        if target.exists():
            continue
        source = Path(record["source_repo"])
        branch_exists = git(
            source,
            "show-ref",
            "--verify",
            f"refs/heads/{record['branch']}",
            check=False,
        )
        if branch_exists.returncode:
            messages.append(f"{record['key']}: 分支不存在，需人工从 {record['base_sha']} 恢复")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        git(source, "worktree", "add", str(target), record["branch"])
        record["worktree_path"] = str(target)
        record["phase"] = "active"
        add_event(state, "worktree_restored", str(target), record["key"])
        save_state(root, state)
        messages.append(f"{record['key']}: 已恢复 {target}")
    return messages


def cmd_repair(args: argparse.Namespace) -> int:
    root = canonical_root(args.root)
    state = load_state(root, args.task_id)
    missing = [
        record["key"]
        for record in state["repositories"]
        if not record.get("worktree_path") or not Path(record["worktree_path"]).exists()
    ]
    if missing:
        print("缺失 Worktree：" + ", ".join(missing))
        if args.restore_worktrees:
            for message in restore_missing_worktrees(root, state):
                print(message)
        else:
            print("下一步：确认路径没有需要保留的残留后，运行 repair --restore-worktrees。")
    else:
        print("所有 Worktree 均存在。")
    if args.resume_finish:
        _, registry = load_registry(root, args.registry)
        phrase = registry.get("finish_confirmation", "integrate")
        if args.confirm != phrase:
            raise WorkspaceError(
                f"resuming external integration requires --confirm {phrase}"
            )
        refresh_finish_policies(root, state, args.registry)
        perform_finish(root, state)
    if args.reconcile_integrated:
        reconciled: list[str] = []
        for record in state["repositories"]:
            message = reconcile_integrated_record(record)
            if not message:
                continue
            reconciled.append(record["key"])
            add_event(state, "integrated_state_reconciled", message, record["key"])
        if reconciled:
            state["status"] = overall_finish_status(state)
            add_event(state, "repair", "reconciled integrated task state")
            save_state(root, state)
            print("reconciled: " + ", ".join(reconciled))
        else:
            print("no safely integrated records were eligible for reconciliation")
    if args.clear_stale_errors:
        cleared: list[str] = []
        for record in state["repositories"]:
            fields = clear_stale_error_metadata(record)
            if fields:
                cleared.append(record["key"])
                add_event(
                    state,
                    "stale_error_cleared",
                    ", ".join(fields),
                    record["key"],
                )
        if cleared:
            save_state(root, state)
            print("cleared stale error metadata: " + ", ".join(cleared))
        else:
            print("no stale error metadata to clear")
    print_state_summary(state, as_json=False)
    return 0


def cmd_cleanup(args: argparse.Namespace) -> int:
    root = canonical_root(args.root)
    state = load_state(root, args.task_id)
    existing = []
    for record in state["repositories"]:
        path_text = record.get("worktree_path", "")
        if path_text and Path(path_text).exists():
            existing.append(record)
    dirty = [record["key"] for record in existing if inspect_record(record)["dirty"]]
    if dirty:
        raise WorkspaceError("拒绝清理 dirty Worktree：" + ", ".join(dirty))
    waiting = [
        record["key"]
        for record in existing
        if record.get("phase") in {"waiting_review", "manual_required", "recovery_required"}
    ]
    if waiting:
        raise WorkspaceError(
            "refusing cleanup while review, manual integration, or repair is pending: "
            + ", ".join(waiting)
        )
    unintegrated = []
    for record in existing:
        inspection = inspect_record(record)
        if not inspection.get("ahead"):
            continue
        if not branch_is_integrated(record):
            unintegrated.append(record["key"])
    if unintegrated:
        raise WorkspaceError(
            "refusing cleanup with unintegrated commits: " + ", ".join(unintegrated)
        )
    plan = {
        "task_id": state["task_id"],
        "action": "remove_clean_worktrees",
        "worktrees": [record["worktree_path"] for record in existing],
        "branches_preserved": True,
        "state_preserved": True,
    }
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    if args.dry_run:
        print("No Worktrees were removed.")
        return 0
    if args.confirm != "cleanup":
        raise WorkspaceError("cleanup requires --confirm cleanup")
    for record in sorted(
        existing,
        key=lambda item: len(Path(item["mount_path"]).parts),
        reverse=True,
    ):
        target = Path(record["worktree_path"])
        git(Path(record["source_repo"]), "worktree", "remove", str(target))
        record["phase"] = "cleaned"
        add_event(state, "cleanup", str(target), record["key"])
        save_state(root, state)
    state["status"] = "cleaned"
    add_event(state, "cleaned", "全部干净 Worktree 已移除；任务分支和状态保留。")
    save_state(root, state)
    print("全部干净 Worktree 已移除；任务分支和审计状态保留。")
    print("任务完结了。")
    return 0


def cmd_launch(args: argparse.Namespace) -> int:
    root = canonical_root(args.root)
    _, registry = load_registry(root, args.registry)
    state = load_state(root, args.task_id)
    workspace = Path(state["workspace"])
    if not workspace.exists():
        raise WorkspaceError("任务工作区不存在；先运行 repair。")
    commands = registry.get(
        "runtime_commands", cockpit_config.DEFAULT_RUNTIME_COMMANDS
    )
    if args.runtime not in commands:
        raise WorkspaceError(f"runtime is not configured: {args.runtime}")
    command = [
        part.replace("{workspace}", str(workspace))
        for part in commands[args.runtime]
    ]
    printable = f"cd {shlex.quote(str(workspace))} && {shlex.join(command)}"
    print(printable)
    if args.execute:
        subprocess.Popen(command, cwd=str(workspace), start_new_session=True)
        print("已启动。")
    else:
        print("仅打印命令；加 --execute 才启动客户端。")
    return 0
