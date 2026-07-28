"""Read-only task snapshot and Worktree audit."""

from __future__ import annotations

import contextlib
import datetime as dt
import json
from pathlib import Path
from typing import Any

from . import workspace


def parse_time(value: Any) -> dt.datetime | None:
    if not isinstance(value, str):
        return None
    with contextlib.suppress(ValueError):
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=dt.timezone.utc)
    return None


def classify_task(
    state: dict[str, Any],
    inspections: list[dict[str, Any]],
    *,
    stale_days: int,
) -> tuple[str, str, bool]:
    phases = {record.get("phase") for record in state.get("repositories", [])}
    if state.get("status") == "cleaned" or (
        phases and phases <= {"cleaned"}
    ):
        return "cleanup_candidate", "Worktrees already cleaned; state retained", True
    if any(not item["exists"] for item in inspections):
        return "repair_required", "one or more Worktrees are missing", False
    if any(item["dirty"] for item in inspections):
        return "protected_dirty", "dirty Worktree content is protected", False

    if "waiting_review" in phases or state.get("status") == "waiting":
        return "waiting_review", "waiting for PR or human review", False
    if state.get("status") == "recovery_required" or "recovery_required" in phases:
        return "repair_required", "state and Git need reconciliation", False

    unintegrated = [
        record["key"]
        for record, inspection in zip(state.get("repositories", []), inspections)
        if inspection.get("ahead") and not workspace.branch_is_integrated(record)
    ]
    if unintegrated:
        return (
            "protected_unintegrated",
            "unintegrated commits: " + ", ".join(unintegrated),
            False,
        )

    if state.get("status") in {"finished", "cleaned"}:
        return "cleanup_candidate", "finished and integrated", True

    updated = parse_time(state.get("updated_at"))
    if updated:
        age = dt.datetime.now(dt.timezone.utc) - updated
        if age.days >= stale_days:
            return (
                "abandonment_review",
                f"active but clean and unchanged for {age.days} days",
                False,
            )
    return "active_idle", "active, clean, and retained", False


def build_snapshot(root: Path, *, stale_days: int = 14) -> dict[str, Any]:
    state_root = workspace.state_base(root)
    tasks: list[dict[str, Any]] = []
    invalid_states: list[dict[str, str]] = []
    if state_root.exists():
        for path in sorted(state_root.glob("*/state.json")):
            try:
                state = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                invalid_states.append({"path": str(path), "error": str(exc)})
                continue
            schema_error = workspace.state_schema_error(state)
            if schema_error:
                invalid_states.append(
                    {
                        "path": str(path),
                        "error": schema_error,
                    }
                )
                continue
            inspections = [
                workspace.inspect_record(record)
                for record in state.get("repositories", [])
            ]
            category, reason, cleanup_candidate = classify_task(
                state, inspections, stale_days=stale_days
            )
            tasks.append(
                {
                    "task_id": state.get("task_id"),
                    "recorded_status": state.get("status"),
                    "updated_at": state.get("updated_at"),
                    "workspace": state.get("workspace"),
                    "category": category,
                    "reason": reason,
                    "cleanup_candidate": cleanup_candidate,
                    "repositories": inspections,
                }
            )

    categories: dict[str, int] = {}
    for task in tasks:
        categories[task["category"]] = categories.get(task["category"], 0) + 1
    return {
        "schema_version": 1,
        "generated_at": workspace.now_utc(),
        "root": str(root),
        "read_only": True,
        "summary": {
            "managed_tasks": len(tasks),
            "invalid_states": len(invalid_states),
            "categories": categories,
        },
        "tasks": tasks,
        "invalid_states": invalid_states,
    }


def print_snapshot(snapshot: dict[str, Any], *, as_json: bool) -> int:
    if as_json:
        print(json.dumps(snapshot, ensure_ascii=False, indent=2))
        return 0
    summary = snapshot["summary"]
    print(
        f"managed={summary['managed_tasks']} "
        f"invalid={summary['invalid_states']} "
        f"categories={json.dumps(summary['categories'], sort_keys=True)}"
    )
    print("CATEGORY\tTASK\tCLEANUP\tREASON")
    for task in snapshot["tasks"]:
        print(
            f"{task['category']}\t{task['task_id']}\t"
            f"{str(task['cleanup_candidate']).lower()}\t{task['reason']}"
        )
    for invalid in snapshot["invalid_states"]:
        print(f"INVALID\t{invalid['path']}\tfalse\t{invalid['error']}")
    print("read-only audit: no fetch, checkout, state write, or Worktree removal")
    return 2 if snapshot["invalid_states"] else 0
