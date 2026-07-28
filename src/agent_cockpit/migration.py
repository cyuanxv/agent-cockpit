"""Non-destructive legacy configuration migration."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

from .config import DEFAULT_CONFIG, LEGACY_CONFIGS, validate_config


def migrated_config(legacy: dict[str, Any]) -> dict[str, Any]:
    result = {
        "version": 1,
        "branch_prefix": legacy.get("branch_prefix", "task/"),
        "finish_confirmation": legacy.get("finish_confirmation", "integrate"),
        "workspace_repo": legacy.get("workspace_repo"),
        "repositories": legacy.get("repositories"),
    }
    if legacy.get("commit_message_pattern"):
        result["commit_message_pattern"] = legacy["commit_message_pattern"]
    if legacy.get("runtime_commands"):
        result["runtime_commands"] = legacy["runtime_commands"]
    return result


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".config-", suffix=".json", dir=path.parent
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass


def migrate(root: Path, *, dry_run: bool, confirm: str | None) -> int:
    root = root.expanduser().resolve()
    sources = [root / path for path in LEGACY_CONFIGS if (root / path).is_file()]
    if len(sources) > 1:
        raise ValueError(
            "multiple legacy configurations found; move one aside before "
            "migrating: " + ", ".join(str(path) for path in sources)
        )
    source = sources[0] if sources else root / LEGACY_CONFIGS[0]
    destination = root / DEFAULT_CONFIG
    if not source.is_file():
        raise ValueError(f"legacy configuration not found: {source}")
    if destination.exists():
        raise ValueError(f"destination already exists; refusing overwrite: {destination}")
    try:
        legacy = json.loads(source.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"legacy configuration is invalid: {exc}") from exc
    if not isinstance(legacy, dict):
        raise ValueError("legacy configuration must be a JSON object")
    candidate = migrated_config(legacy)
    validate_config(root, candidate)
    print(f"source: {source}")
    print(f"destination: {destination}")
    print("preserved: task states, Worktrees, branches, and audit files")
    if dry_run:
        print("would create one configuration file; no writes performed")
        print(json.dumps(candidate, ensure_ascii=False, indent=2))
        return 0
    if confirm != "migrate":
        raise ValueError("migration write requires --confirm migrate")
    atomic_write(
        destination,
        json.dumps(candidate, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
    )
    print(f"created: {destination}")
    return 0
