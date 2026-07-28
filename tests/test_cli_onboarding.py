from __future__ import annotations

import json
from pathlib import Path
import shutil
import tempfile
import unittest

from tests.helpers import cli, git


class CliOnboardingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = Path(tempfile.mkdtemp(prefix="cockpit-cli-onboarding-"))

    def tearDown(self) -> None:
        shutil.rmtree(self.temp, ignore_errors=True)

    def test_version_reports_cli_and_state_compatibility(self) -> None:
        result = cli("version", "--json")
        payload = json.loads(result.stdout)
        self.assertEqual(payload["cli_version"], "0.3.0")
        self.assertEqual(payload["supported_state_versions"], [1])
        self.assertEqual(payload["config_version"], 1)

    def test_init_dry_run_then_init_and_doctor(self) -> None:
        target = self.temp / "workspace"
        preview = cli("init", "--runtime", "codex", "--dry-run", str(target))
        self.assertIn("would create: AGENTS.md", preview.stdout)
        self.assertFalse(target.exists())

        created = cli("init", "--runtime", "codex", str(target))
        self.assertIn("created initial Git commit", created.stdout)
        self.assertEqual(
            Path(git(target, "rev-parse", "--show-toplevel").stdout.strip()).resolve(),
            target.resolve(),
        )
        self.assertTrue((target / ".cockpit" / "config.json").is_file())
        self.assertTrue((target / "user-profile.md").is_file())

        report = cli("--root", str(target), "doctor", "--json")
        payload = json.loads(report.stdout)
        self.assertEqual(payload["summary"]["errors"], 0)
        self.assertEqual(
            {item["id"] for item in payload["checks"]},
            {"git.binary", "workspace.git", "config", "github.cli", "state"},
        )

        repeated = cli("init", "--runtime", "codex", str(target))
        self.assertIn("unchanged: AGENTS.md", repeated.stdout)
        self.assertEqual(
            git(target, "rev-list", "--count", "HEAD").stdout.strip(),
            "1",
        )

    def test_init_conflict_is_atomic(self) -> None:
        target = self.temp / "workspace"
        target.mkdir()
        profile = target / "user-profile.md"
        profile.write_text("keep me\n", encoding="utf-8")

        result = cli("init", "--runtime", "generic", str(target), check=False)
        self.assertEqual(result.returncode, 3)
        self.assertIn("no files were written", result.stdout)
        self.assertEqual(profile.read_text(encoding="utf-8"), "keep me\n")
        self.assertFalse((target / ".cockpit").exists())
        self.assertFalse((target / ".git").exists())

    def test_init_refuses_to_mutate_parent_repository(self) -> None:
        parent = self.temp / "parent"
        parent.mkdir()
        git(parent, "init", "-b", "main")
        nested = parent / "nested-workspace"

        result = cli("init", str(nested), check=False)
        self.assertEqual(result.returncode, 2)
        self.assertIn("inside another Git worktree", result.stderr)
        self.assertFalse(nested.exists())


if __name__ == "__main__":
    unittest.main()
