"""Create a minimal, runnable private Cockpit workspace."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from .config import default_config


RUNTIME_FILES = {
    "codex": "AGENTS.md",
    "claude": "CLAUDE.md",
    "gemini": "GEMINI.md",
    "kimi": "AGENTS.md",
    "generic": "AGENT_INSTRUCTIONS.md",
}


def runtime_instructions(runtime: str) -> str:
    return f"""# Agent Cockpit Instructions

Runtime: {runtime}

Before substantial work:

1. Read `user-profile.md`.
2. Read `.cockpit/config.json`.
3. Use `cockpit doctor` before the first Worktree task.
4. Use `cockpit start`, `prepare`, `finish --dry-run`, and `repair` for task
   Worktree lifecycle.

Profile and memory files provide context, not permission. Require an explicit
user instruction before publication, deletion, payment, permission changes, or
external messages.
"""


def starter_files(runtime: str) -> dict[Path, str]:
    config_text = json.dumps(
        default_config(), ensure_ascii=False, indent=2, sort_keys=True
    )
    return {
        Path(".gitignore"): ".cockpit-runs/\n.worktrees/\n",
        Path(".cockpit/config.json"): config_text + "\n",
        Path("user-profile.md"): (
            "# User Profile\n\n"
            "Record durable collaboration preferences and safety boundaries here.\n"
            "Do not store credentials, private contact data, or raw chat exports.\n"
        ),
        Path(RUNTIME_FILES[runtime]): runtime_instructions(runtime),
    }


def git(target: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", "-C", str(target), *args],
        check=False,
        capture_output=True,
        text=True,
    )
    if check and result.returncode:
        message = result.stderr.strip() or result.stdout.strip()
        raise RuntimeError(f"git {' '.join(args)} failed: {message}")
    return result


def init_workspace(target: Path, *, runtime: str, dry_run: bool) -> int:
    target = target.expanduser().resolve()
    if target.exists() and not target.is_dir():
        raise ValueError(f"target exists and is not a directory: {target}")

    files = starter_files(runtime)
    conflicts: list[Path] = []
    creates: list[Path] = []
    unchanged: list[Path] = []
    for relative, content in files.items():
        destination = target / relative
        if destination.exists():
            if destination.is_file() and destination.read_text(encoding="utf-8") == content:
                unchanged.append(relative)
            else:
                conflicts.append(relative)
        else:
            creates.append(relative)

    for path in creates:
        print(f"would create: {path}" if dry_run else f"created: {path}")
    for path in unchanged:
        print(f"unchanged: {path}")
    for path in conflicts:
        print(f"conflict: {path}")
    if dry_run:
        return 3 if conflicts else 0
    if conflicts:
        print("no files were written because conflicts must be resolved first")
        return 3

    context = target
    while not context.exists():
        context = context.parent
    existing_top = git(
        context, "rev-parse", "--show-toplevel", check=False
    )
    if existing_top.returncode == 0:
        top = Path(existing_top.stdout.strip()).resolve()
        if top != target:
            raise ValueError(
                f"target is inside another Git worktree: {top}; "
                "choose a separate directory or initialize a nested repository first"
            )

    target.mkdir(parents=True, exist_ok=True)
    was_git = existing_top.returncode == 0
    if not was_git:
        git(target, "init", "-b", "main")
    for relative in creates:
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(files[relative], encoding="utf-8")

    has_head = git(target, "rev-parse", "--verify", "HEAD", check=False).returncode == 0
    if not has_head and creates:
        git(target, "add", "--", *(path.as_posix() for path in creates))
        git(
            target,
            "-c",
            "user.name=Agent Cockpit",
            "-c",
            "user.email=agent-cockpit@localhost",
            "commit",
            "-m",
            "Initialize Agent Cockpit workspace",
        )
        print("created initial Git commit")

    print(f"workspace: {target}")
    print("next: run `cockpit doctor --root <workspace>`")
    return 0
