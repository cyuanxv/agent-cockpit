#!/usr/bin/env python3
"""Dependency-free repository checks used locally and in CI."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote


MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
SENSITIVE_PATTERNS = {
    "local-user-path": re.compile(r"/Users/[A-Za-z0-9._-]+"),
    "github-token": re.compile(r"(?:ghp_|github_pat_)[A-Za-z0-9_]{20,}"),
    "generic-api-key": re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    "aws-access-key": re.compile(r"\bAKIA[0-9A-Z]{12,}\b"),
    "private-key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}
PACKAGE_VERSION = re.compile(r'^__version__\s*=\s*"([^"]+)"$', re.MULTILINE)
PROJECT_SECTION = re.compile(
    r"^\[project\]\s*$.*?(?=^\[|\Z)",
    re.MULTILINE | re.DOTALL,
)
PROJECT_VERSION = re.compile(r'^version\s*=\s*"([^"]+)"$', re.MULTILINE)


def repository_files(root: Path) -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root,
        check=True,
        capture_output=True,
    )
    return [
        root / item.decode("utf-8")
        for item in result.stdout.split(b"\0")
        if item
    ]


def frontmatter_keys(path: Path) -> set[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---":
        return set()

    keys: set[str] = set()
    for line in lines[1:]:
        if line == "---":
            return keys
        match = re.match(r"^([A-Za-z0-9_-]+):", line)
        if match:
            keys.add(match.group(1))
    return set()


def check_frontmatter(root: Path, files: list[Path]) -> list[str]:
    issues: list[str] = []
    for path in files:
        relative = path.relative_to(root)
        parts = relative.parts
        required: set[str] | None = None
        if parts[0] in {"method", "profiles", "adapters"} and path.suffix == ".md":
            required = {"type", "title", "description"}
        elif len(parts) >= 3 and parts[0] == "skills" and path.name == "SKILL.md":
            required = {"name", "description"}
        elif (
            len(parts) >= 3
            and parts[0] == "skills"
            and path.name.startswith("SKILL.")
            and path.suffix == ".md"
        ):
            keys = frontmatter_keys(path)
            required = (
                {"name", "description"}
                if "name" in keys
                else {"type", "title", "description"}
            )

        if required is None:
            continue
        missing = required - frontmatter_keys(path)
        if missing:
            issues.append(
                f"frontmatter: {relative} missing {', '.join(sorted(missing))}"
            )
    return issues


def normalized_link_target(raw_target: str) -> str:
    target = raw_target.strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1]
    if " " in target:
        target = target.split(" ", 1)[0]
    return unquote(target.split("#", 1)[0])


def check_markdown_links(root: Path, files: list[Path]) -> list[str]:
    issues: list[str] = []
    for path in files:
        if path.suffix != ".md" and path.name not in {"README.md", "README.zh.md"}:
            continue
        text = path.read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        text = re.sub(r"`[^`\n]*`", "", text)
        for raw_target in MARKDOWN_LINK.findall(text):
            target = normalized_link_target(raw_target)
            if not target or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target):
                continue
            destination = (
                root / target.lstrip("/")
                if target.startswith("/")
                else path.parent / target
            )
            if not destination.exists():
                issues.append(
                    f"link: {path.relative_to(root)} -> {raw_target}"
                )
    return issues


def check_repository_hygiene(root: Path, files: list[Path]) -> list[str]:
    issues: list[str] = []
    for path in files:
        relative = path.relative_to(root)
        if path.suffix == ".pyc" or "__pycache__" in relative.parts:
            issues.append(f"generated-file: {relative}")
            continue
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pattern_name, pattern in SENSITIVE_PATTERNS.items():
            if pattern.search(text):
                issues.append(f"sensitive-shape:{pattern_name}: {relative}")
    return issues


def check_version_consistency(root: Path) -> list[str]:
    paths = {
        "VERSION": root / "VERSION",
        "package": root / "src" / "agent_cockpit" / "__init__.py",
        "project": root / "pyproject.toml",
    }
    if not any(path.exists() for path in paths.values()):
        return []
    missing = [name for name, path in paths.items() if not path.is_file()]
    if missing:
        return ["version: missing " + ", ".join(missing)]

    version = paths["VERSION"].read_text(encoding="utf-8").strip()
    package_match = PACKAGE_VERSION.search(
        paths["package"].read_text(encoding="utf-8")
    )
    project_text = paths["project"].read_text(encoding="utf-8")
    project_section = PROJECT_SECTION.search(project_text)
    project_match = (
        PROJECT_VERSION.search(project_section.group(0))
        if project_section
        else None
    )
    issues: list[str] = []
    if not package_match:
        issues.append("version: package __version__ is missing")
    elif package_match.group(1) != version:
        issues.append(
            f"version: VERSION={version} package={package_match.group(1)}"
        )
    if not project_match:
        issues.append("version: project version is missing")
    elif project_match.group(1) != version:
        issues.append(
            f"version: VERSION={version} project={project_match.group(1)}"
        )
    return issues


def run_checks(root: Path, files: list[Path]) -> list[str]:
    return [
        *check_frontmatter(root, files),
        *check_markdown_links(root, files),
        *check_repository_hygiene(root, files),
        *check_version_consistency(root),
    ]


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    issues = run_checks(root, repository_files(root))
    if issues:
        print("\n".join(issues), file=sys.stderr)
        print(f"repository checks failed: {len(issues)} issue(s)", file=sys.stderr)
        return 1
    print("repository checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
