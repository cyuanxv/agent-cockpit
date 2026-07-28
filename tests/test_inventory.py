from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from tests.helpers import cli, git


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class InventoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = Path(tempfile.mkdtemp(prefix="cockpit-inventory-"))
        self.root = self.temp / "workspace"
        cli("init", str(self.root))
        git(self.root, "config", "user.name", "Cockpit Test")
        git(self.root, "config", "user.email", "cockpit@example.invalid")

    def tearDown(self) -> None:
        shutil.rmtree(self.temp, ignore_errors=True)

    def state_path(self, task_id: str) -> Path:
        return (
            self.root
            / ".cockpit-runs"
            / "task-workspaces"
            / task_id
            / "state.json"
        )

    def test_snapshot_is_read_only_and_protects_unintegrated_commits(self) -> None:
        cli("--root", str(self.root), "start", "unintegrated", "--no-fetch")
        state = json.loads(self.state_path("unintegrated").read_text(encoding="utf-8"))
        worktree = Path(state["workspace"])
        (worktree / "change.txt").write_text("change\n", encoding="utf-8")
        git(worktree, "add", "change.txt")
        git(worktree, "commit", "-m", "Add change")

        before_hash = digest(self.state_path("unintegrated"))
        before_mtime = self.state_path("unintegrated").stat().st_mtime_ns
        snapshot = cli("--root", str(self.root), "snapshot", "--json")
        payload = json.loads(snapshot.stdout)
        task = payload["tasks"][0]
        self.assertEqual(task["category"], "protected_unintegrated")
        self.assertFalse(task["cleanup_candidate"])
        self.assertTrue(payload["read_only"])
        self.assertEqual(digest(self.state_path("unintegrated")), before_hash)
        self.assertEqual(
            self.state_path("unintegrated").stat().st_mtime_ns,
            before_mtime,
        )

        cleanup = cli(
            "--root",
            str(self.root),
            "cleanup",
            "unintegrated",
            "--confirm",
            "cleanup",
            check=False,
        )
        self.assertEqual(cleanup.returncode, 2)
        self.assertIn("unintegrated commits", cleanup.stderr)
        self.assertTrue(worktree.exists())

    def test_cleaned_task_is_not_reported_as_missing(self) -> None:
        cli("--root", str(self.root), "start", "cleaned-task", "--no-fetch")
        cli(
            "--root",
            str(self.root),
            "cleanup",
            "cleaned-task",
            "--confirm",
            "cleanup",
        )
        payload = json.loads(
            cli("--root", str(self.root), "audit-worktrees", "--json").stdout
        )
        task = payload["tasks"][0]
        self.assertEqual(task["category"], "cleanup_candidate")
        self.assertEqual(task["recorded_status"], "cleaned")

    def test_invalid_state_is_reported_and_returns_nonzero_in_text_mode(self) -> None:
        state = self.state_path("bad-state")
        state.parent.mkdir(parents=True)
        state.write_text("{bad", encoding="utf-8")
        result = cli(
            "--root",
            str(self.root),
            "audit-worktrees",
            check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("INVALID", result.stdout)


if __name__ == "__main__":
    unittest.main()
