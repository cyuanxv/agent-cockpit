import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
INIT_SCRIPT = REPO_ROOT / "scripts" / "init-cockpit.sh"


def run_init(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", str(INIT_SCRIPT), *args],
        cwd=REPO_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )


class InitCockpitTests(unittest.TestCase):
    def test_runtime_entry_mapping(self) -> None:
        cases = {
            "codex": "AGENTS.md",
            "claude": "CLAUDE.md",
            "gemini": "GEMINI.md",
            "kimi": "AGENTS.md",
            "generic": "AGENT_INSTRUCTIONS.md",
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            base = Path(temp_dir)
            for runtime, entry_name in cases.items():
                with self.subTest(runtime=runtime):
                    target = base / runtime
                    result = run_init("--runtime", runtime, str(target))
                    self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
                    self.assertTrue((target / entry_name).is_file())

    def test_default_installs_clarify_and_active_config(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir) / "workspace"
            result = run_init("--runtime", "codex", str(target))
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertTrue((target / "skills/clarify-question/SKILL.md").is_file())
            self.assertTrue((target / "repo-config/profile-sources.md").is_file())
            self.assertTrue((target / "repo-config/clarification-policy.md").is_file())
            self.assertFalse((target / "repo-config/profile-sources.example.md").exists())

    def test_explicit_skill_replaces_default(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir) / "workspace"
            result = run_init("--skill", "kimi-code-video", str(target))
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertTrue((target / "skills/kimi-code-video/SKILL.md").is_file())
            self.assertFalse((target / "skills/clarify-question").exists())

    def test_no_skills(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir) / "workspace"
            result = run_init("--no-skills", str(target))
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertFalse((target / "skills").exists())

    def test_dry_run_does_not_create_target(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir) / "workspace"
            result = run_init("--runtime", "generic", "--dry-run", str(target))
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertIn("would create:", result.stdout)
            self.assertFalse(target.exists())

    def test_idempotence_and_conflict_preservation(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir) / "workspace"
            first = run_init(str(target))
            self.assertEqual(first.returncode, 0, first.stderr + first.stdout)

            second = run_init(str(target))
            self.assertEqual(second.returncode, 0, second.stderr + second.stdout)
            self.assertIn("unchanged:", second.stdout)

            profile = target / "user-profile.md"
            profile.write_text("private profile\n", encoding="utf-8")
            third = run_init(str(target))
            self.assertEqual(third.returncode, 3, third.stderr + third.stdout)
            self.assertIn("conflict:", third.stdout)
            self.assertEqual(profile.read_text(encoding="utf-8"), "private profile\n")

    def test_invalid_runtime_and_skill_fail_without_writes(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir) / "workspace"
            runtime = run_init("--runtime", "unknown", str(target))
            self.assertEqual(runtime.returncode, 2)
            self.assertFalse(target.exists())

            skill = run_init("--skill", "missing-skill", str(target))
            self.assertEqual(skill.returncode, 2)
            self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
