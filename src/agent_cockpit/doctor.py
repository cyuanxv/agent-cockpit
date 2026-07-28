"""Read-only workspace diagnostics."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

from .config import ConfigError, load_config
from .workspace import state_schema_error


def check(
    check_id: str,
    status: str,
    message: str,
    action: str | None = None,
) -> dict[str, str]:
    result = {"id": check_id, "status": status, "message": message}
    if action:
        result["action"] = action
    return result


def doctor_report(root: Path, config_arg: str | None) -> dict[str, Any]:
    root = root.expanduser().resolve()
    checks: list[dict[str, str]] = []
    git_binary = shutil.which("git")
    checks.append(
        check(
            "git.binary",
            "ok" if git_binary else "error",
            git_binary or "git was not found",
            None if git_binary else "Install Git and rerun doctor.",
        )
    )
    inside = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--is-inside-work-tree"],
        check=False,
        capture_output=True,
        text=True,
    )
    checks.append(
        check(
            "workspace.git",
            "ok" if inside.returncode == 0 else "error",
            str(root),
            None if inside.returncode == 0 else "Run `cockpit init <path>`.",
        )
    )

    config: dict[str, Any] | None = None
    try:
        config_path, config = load_config(root, config_arg)
        checks.append(check("config", "ok", str(config_path)))
    except ConfigError as exc:
        checks.append(check("config", "error", str(exc), "Fix or migrate the configuration."))

    if config:
        needs_gh = any(
            policy.get("integration") == "pull_request"
            for policy in config["repositories"].values()
        )
        gh = shutil.which("gh")
        status = "ok" if gh or not needs_gh else "warning"
        message = gh or "gh is optional until pull_request integration is used"
        checks.append(
            check(
                "github.cli",
                status,
                message,
                None if status == "ok" else "Install gh or use manual/local_only integration.",
            )
        )

    state_root = root / ".cockpit-runs" / "task-workspaces"
    state_count = 0
    invalid_count = 0
    unsupported_count = 0
    if state_root.exists():
        for path in sorted(state_root.glob("*/state.json")):
            state_count += 1
            try:
                value = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                invalid_count += 1
                continue
            schema_error = state_schema_error(value)
            if schema_error:
                if schema_error.startswith("unsupported state version"):
                    unsupported_count += 1
                else:
                    invalid_count += 1
    state_status = "error" if invalid_count or unsupported_count else "ok"
    action = (
        "Inspect damaged states; migration never deletes state, Worktrees, or branches."
        if state_status == "error"
        else None
    )
    checks.append(
        check(
            "state",
            state_status,
            f"files={state_count} invalid={invalid_count} unsupported={unsupported_count}",
            action,
        )
    )

    summary = {
        "ok": sum(item["status"] == "ok" for item in checks),
        "warnings": sum(item["status"] == "warning" for item in checks),
        "errors": sum(item["status"] == "error" for item in checks),
    }
    return {"root": str(root), "checks": checks, "summary": summary}


def print_report(report: dict[str, Any], *, as_json: bool) -> int:
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for item in report["checks"]:
            print(f"{item['status'].upper():7} {item['id']}: {item['message']}")
            if item.get("action"):
                print(f"        next: {item['action']}")
        summary = report["summary"]
        print(
            f"doctor: ok={summary['ok']} warnings={summary['warnings']} "
            f"errors={summary['errors']}"
        )
    if report["summary"]["errors"]:
        return 2
    if report["summary"]["warnings"]:
        return 1
    return 0
