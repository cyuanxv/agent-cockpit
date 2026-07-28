from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest

from agent_cockpit import config
from tests.helpers import cli, git


class ConfigAndMigrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = Path(tempfile.mkdtemp(prefix="cockpit-config-migration-"))
        self.root = self.temp / "workspace"
        self.root.mkdir()
        git(self.root, "init", "-b", "main")
        git(self.root, "config", "user.name", "Cockpit Test")
        git(self.root, "config", "user.email", "cockpit@example.invalid")
        (self.root / "README.md").write_text("# Test\n", encoding="utf-8")
        git(self.root, "add", "README.md")
        git(self.root, "commit", "-m", "Initial commit")

    def tearDown(self) -> None:
        shutil.rmtree(self.temp, ignore_errors=True)

    def write_legacy(self) -> Path:
        path = self.root / "registry" / "git-repo-policies.json"
        path.parent.mkdir()
        payload = config.default_config()
        payload["runtime_commands"] = {"custom": ["custom-agent", "{workspace}"]}
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def test_config_precedence_is_explicit_env_new_then_legacy(self) -> None:
        legacy = self.write_legacy()
        new = self.root / ".cockpit" / "config.json"
        new.parent.mkdir()
        new.write_text(json.dumps(config.default_config()), encoding="utf-8")
        env_config = self.temp / "env.json"
        env_config.write_text(json.dumps(config.default_config()), encoding="utf-8")
        explicit = self.temp / "explicit.json"
        explicit.write_text(json.dumps(config.default_config()), encoding="utf-8")

        previous = os.environ.get("COCKPIT_CONFIG")
        os.environ["COCKPIT_CONFIG"] = str(env_config)
        try:
            self.assertEqual(
                config.resolve_config_path(self.root),
                env_config.resolve(),
            )
            self.assertEqual(
                config.resolve_config_path(self.root, str(explicit)),
                explicit.resolve(),
            )
        finally:
            if previous is None:
                os.environ.pop("COCKPIT_CONFIG", None)
            else:
                os.environ["COCKPIT_CONFIG"] = previous

        env_config.unlink()
        self.assertEqual(config.resolve_config_path(self.root).resolve(), new.resolve())
        new.unlink()
        self.assertEqual(
            config.resolve_config_path(self.root).resolve(),
            legacy.resolve(),
        )

    def test_migration_is_previewable_confirmed_and_non_overwriting(self) -> None:
        self.write_legacy()
        destination = self.root / ".cockpit" / "config.json"
        state = self.root / ".cockpit-runs" / "task-workspaces" / "kept" / "state.json"
        state.parent.mkdir(parents=True)
        state.write_text('{"version":1}\n', encoding="utf-8")

        preview = cli("--root", str(self.root), "migrate", "--dry-run")
        self.assertIn("no writes performed", preview.stdout)
        self.assertFalse(destination.exists())
        self.assertTrue(state.exists())

        denied = cli("--root", str(self.root), "migrate", check=False)
        self.assertEqual(denied.returncode, 2)
        self.assertFalse(destination.exists())

        cli("--root", str(self.root), "migrate", "--confirm", "migrate")
        migrated = json.loads(destination.read_text(encoding="utf-8"))
        self.assertEqual(
            migrated["runtime_commands"],
            {"custom": ["custom-agent", "{workspace}"]},
        )
        self.assertTrue(state.exists())

        before = destination.read_bytes()
        refused = cli(
            "--root",
            str(self.root),
            "migrate",
            "--confirm",
            "migrate",
            check=False,
        )
        self.assertEqual(refused.returncode, 2)
        self.assertEqual(destination.read_bytes(), before)

    def test_migration_supports_public_legacy_path_and_refuses_ambiguity(self) -> None:
        public_legacy = self.root / "repo-config" / "git-repo-policies.json"
        public_legacy.parent.mkdir()
        public_legacy.write_text(
            json.dumps(config.default_config()),
            encoding="utf-8",
        )
        preview = cli("--root", str(self.root), "migrate", "--dry-run")
        self.assertIn(str(public_legacy.resolve()), preview.stdout)

        self.write_legacy()
        ambiguous = cli(
            "--root",
            str(self.root),
            "migrate",
            "--dry-run",
            check=False,
        )
        self.assertEqual(ambiguous.returncode, 2)
        self.assertIn("multiple legacy configurations", ambiguous.stderr)

    def test_doctor_reports_damaged_state_without_modifying_it(self) -> None:
        config_path = self.root / ".cockpit" / "config.json"
        config_path.parent.mkdir()
        config_path.write_text(json.dumps(config.default_config()), encoding="utf-8")
        state = self.root / ".cockpit-runs" / "task-workspaces" / "broken" / "state.json"
        state.parent.mkdir(parents=True)
        state.write_text("{broken", encoding="utf-8")
        before = state.read_bytes()

        result = cli("--root", str(self.root), "doctor", "--json", check=False)
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)
        state_check = next(item for item in report["checks"] if item["id"] == "state")
        self.assertEqual(state_check["status"], "error")
        self.assertIn("invalid=1", state_check["message"])
        self.assertEqual(state.read_bytes(), before)

        state.write_text('{"version":1}\n', encoding="utf-8")
        incomplete_before = state.read_bytes()
        incomplete = cli(
            "--root",
            str(self.root),
            "doctor",
            "--json",
            check=False,
        )
        self.assertEqual(incomplete.returncode, 2)
        incomplete_report = json.loads(incomplete.stdout)
        incomplete_check = next(
            item for item in incomplete_report["checks"] if item["id"] == "state"
        )
        self.assertIn("invalid=1", incomplete_check["message"])
        self.assertEqual(state.read_bytes(), incomplete_before)

    def test_invalid_regex_and_remote_policy_are_rejected(self) -> None:
        payload = config.default_config()
        payload["commit_message_pattern"] = "["
        with self.assertRaises(config.ConfigError):
            config.validate_config(self.root, payload)

        payload = config.default_config()
        payload["repositories"]["workspace"]["integration"] = "pull_request"
        with self.assertRaises(config.ConfigError):
            config.validate_config(self.root, payload)


if __name__ == "__main__":
    unittest.main()
