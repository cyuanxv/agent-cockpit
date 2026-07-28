"""Configuration discovery, validation, and safe defaults."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
from typing import Any


CONFIG_VERSION = 1
DEFAULT_CONFIG = Path(".cockpit/config.json")
LEGACY_CONFIG = Path("registry/git-repo-policies.json")
PUBLIC_LEGACY_CONFIG = Path("repo-config/git-repo-policies.json")
LEGACY_CONFIGS = (PUBLIC_LEGACY_CONFIG, LEGACY_CONFIG)
ALLOWED_INTEGRATIONS = {"manual", "local_only", "pull_request", "direct_main"}
DEFAULT_RUNTIME_COMMANDS = {
    "codex": ["codex", "-C", "{workspace}"],
    "claude": ["claude"],
    "gemini": ["gemini"],
    "kimi": ["kimi"],
}


class ConfigError(ValueError):
    """Actionable configuration failure."""


def config_candidates(root: Path, explicit: str | None = None) -> list[Path]:
    if explicit:
        return [Path(explicit).expanduser().resolve()]
    configured = os.environ.get("COCKPIT_CONFIG")
    if configured:
        return [Path(configured).expanduser().resolve()]
    return [root / DEFAULT_CONFIG, *(root / path for path in LEGACY_CONFIGS)]


def resolve_config_path(root: Path, explicit: str | None = None) -> Path:
    candidates = config_candidates(root, explicit)
    for path in candidates:
        if path.is_file():
            return path
    rendered = ", ".join(str(path) for path in candidates)
    raise ConfigError(f"configuration not found; checked: {rendered}")


def load_config(root: Path, explicit: str | None = None) -> tuple[Path, dict[str, Any]]:
    path = resolve_config_path(root, explicit)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"invalid configuration JSON: {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError(f"configuration must be a JSON object: {path}")
    validate_config(root, data)
    return path, data


def validate_relative_path(value: Any, *, field: str, allow_dot: bool) -> Path:
    if not isinstance(value, str):
        raise ConfigError(f"{field} must be a string")
    path = Path(value)
    if (
        not value
        or path.is_absolute()
        or ".." in path.parts
        or (not allow_dot and value == ".")
    ):
        raise ConfigError(f"{field} must be a safe relative path")
    return path


def validate_config(root: Path, data: dict[str, Any]) -> None:
    if not isinstance(data, dict):
        raise ConfigError("configuration must be an object")
    if data.get("version") != CONFIG_VERSION:
        raise ConfigError("configuration requires version=1")
    repositories = data.get("repositories")
    if not isinstance(repositories, dict) or not repositories:
        raise ConfigError("configuration requires a non-empty repositories object")
    workspace_repo = data.get("workspace_repo")
    if workspace_repo not in repositories:
        raise ConfigError("workspace_repo must name a configured repository")

    phrase = data.get("finish_confirmation", "integrate")
    if not isinstance(phrase, str) or not phrase.strip():
        raise ConfigError("finish_confirmation must be a non-empty string")
    branch_prefix = data.get("branch_prefix", "task/")
    if not isinstance(branch_prefix, str) or not branch_prefix:
        raise ConfigError("branch_prefix must be a non-empty string")
    message_pattern = data.get("commit_message_pattern")
    if message_pattern is not None and not isinstance(message_pattern, str):
        raise ConfigError("commit_message_pattern must be a string when set")
    if message_pattern is not None:
        try:
            re.compile(message_pattern)
        except re.error as exc:
            raise ConfigError(f"commit_message_pattern is invalid: {exc}") from exc
    runtime_commands = data.get("runtime_commands", DEFAULT_RUNTIME_COMMANDS)
    if not isinstance(runtime_commands, dict):
        raise ConfigError("runtime_commands must be an object")
    for name, command in runtime_commands.items():
        if (
            not isinstance(name, str)
            or not isinstance(command, list)
            or not command
            or not all(isinstance(part, str) and part for part in command)
        ):
            raise ConfigError(
                "each runtime_commands entry must be a non-empty string array"
            )

    for key, policy in repositories.items():
        if not isinstance(key, str) or not key:
            raise ConfigError("repository keys must be non-empty strings")
        if not isinstance(policy, dict):
            raise ConfigError(f"repositories.{key} must be an object")
        required = {"path", "mount_path", "base_branch", "base_ref", "integration"}
        missing = sorted(required - set(policy))
        if missing:
            raise ConfigError(
                f"repositories.{key} missing fields: {', '.join(missing)}"
            )
        mount = validate_relative_path(
            policy["mount_path"],
            field=f"repositories.{key}.mount_path",
            allow_dot=True,
        )
        if not isinstance(policy["path"], str) or not policy["path"]:
            raise ConfigError(f"repositories.{key}.path must be non-empty")
        configured_path = Path(policy["path"]).expanduser()
        if policy.get("external"):
            if key == workspace_repo:
                raise ConfigError("workspace_repo cannot be external")
            if not configured_path.is_absolute():
                raise ConfigError(
                    f"repositories.{key}.path must be absolute when external=true"
                )
        else:
            validate_relative_path(
                policy["path"],
                field=f"repositories.{key}.path",
                allow_dot=True,
            )
        if policy["integration"] not in ALLOWED_INTEGRATIONS:
            raise ConfigError(
                f"repositories.{key}.integration is unsupported: "
                f"{policy['integration']}"
            )
        for field in ("base_branch", "base_ref"):
            if not isinstance(policy[field], str) or not policy[field]:
                raise ConfigError(f"repositories.{key}.{field} must be non-empty")
        remote = policy.get("remote")
        if remote is not None and (not isinstance(remote, str) or not remote):
            raise ConfigError(f"repositories.{key}.remote must be null or non-empty")
        if policy["integration"] in {"pull_request", "direct_main"} and not remote:
            raise ConfigError(
                f"repositories.{key}.integration={policy['integration']} "
                "requires remote"
            )
        auto_merge = policy.get("auto_merge", False)
        if not isinstance(auto_merge, bool):
            raise ConfigError(f"repositories.{key}.auto_merge must be boolean")
        if key == workspace_repo and mount != Path("."):
            raise ConfigError("workspace_repo mount_path must be '.'")


def default_config() -> dict[str, Any]:
    return {
        "version": CONFIG_VERSION,
        "branch_prefix": "task/",
        "finish_confirmation": "integrate",
        "runtime_commands": DEFAULT_RUNTIME_COMMANDS,
        "workspace_repo": "workspace",
        "repositories": {
            "workspace": {
                "path": ".",
                "mount_path": ".",
                "base_branch": "main",
                "base_ref": "HEAD",
                "remote": None,
                "integration": "manual",
                "auto_merge": False,
                "policy_note": "Safe default: keep integration manual.",
            }
        },
    }
