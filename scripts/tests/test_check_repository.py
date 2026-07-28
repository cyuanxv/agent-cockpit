import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "check_repository.py"
SPEC = importlib.util.spec_from_file_location("check_repository", SCRIPT)
assert SPEC and SPEC.loader
CHECKS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECKS)


class CheckRepositoryTests(unittest.TestCase):
    def test_valid_method_and_link_pass(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            method = root / "method"
            method.mkdir()
            target = method / "target.md"
            target.write_text(
                "---\ntype: method\ntitle: Target\ndescription: Test\n---\n",
                encoding="utf-8",
            )
            source = method / "source.md"
            source.write_text(
                "---\ntype: method\ntitle: Source\ndescription: Test\n---\n"
                "[target](target.md)\n",
                encoding="utf-8",
            )
            self.assertEqual(CHECKS.run_checks(root, [source, target]), [])

    def test_missing_frontmatter_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            path = root / "profiles" / "research.md"
            path.parent.mkdir()
            path.write_text("# Research\n", encoding="utf-8")
            issues = CHECKS.check_frontmatter(root, [path])
            self.assertEqual(len(issues), 1)
            self.assertIn("frontmatter:", issues[0])

    def test_missing_local_link_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            path = root / "README.md"
            path.write_text("[missing](docs/missing.md)\n", encoding="utf-8")
            issues = CHECKS.check_markdown_links(root, [path])
            self.assertEqual(issues, ["link: README.md -> docs/missing.md"])

    def test_code_example_link_is_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            path = root / "README.md"
            path.write_text(
                "`[example](docs/not-real.md)`\n"
                "```\n[example](docs/also-not-real.md)\n```\n",
                encoding="utf-8",
            )
            self.assertEqual(CHECKS.check_markdown_links(root, [path]), [])

    def test_sensitive_shape_and_generated_file_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            private_path = root / "notes.md"
            private_path.write_text(
                "local path: " + "/" + "Users" + "/example/project\n",
                encoding="utf-8",
            )
            generated = root / "__pycache__" / "module.pyc"
            generated.parent.mkdir()
            generated.write_bytes(b"bytecode")
            issues = CHECKS.check_repository_hygiene(
                root, [private_path, generated]
            )
            self.assertEqual(len(issues), 2)
            self.assertTrue(any("local-user-path" in issue for issue in issues))
            self.assertTrue(any("generated-file" in issue for issue in issues))

    def test_version_mismatch_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            package = root / "src" / "agent_cockpit"
            package.mkdir(parents=True)
            (root / "VERSION").write_text("0.3.0\n", encoding="utf-8")
            (package / "__init__.py").write_text(
                '__version__ = "0.3.0"\n',
                encoding="utf-8",
            )
            (root / "pyproject.toml").write_text(
                '[project]\nname = "agent-cockpit"\nversion = "9.9.9"\n',
                encoding="utf-8",
            )
            self.assertEqual(
                CHECKS.check_version_consistency(root),
                ["version: VERSION=0.3.0 project=9.9.9"],
            )


if __name__ == "__main__":
    unittest.main()
