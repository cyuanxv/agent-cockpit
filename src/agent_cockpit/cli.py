"""Console entrypoint for Agent Cockpit."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__, config, doctor, inventory, migration, onboarding, workspace


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cockpit",
        description="Safe, recoverable Git Worktree lifecycle for agent tasks",
    )
    parser.add_argument("--root", help="canonical workspace Git root")
    parser.add_argument(
        "--config",
        "--registry",
        dest="registry",
        help="configuration path; legacy --registry remains supported",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    version = sub.add_parser("version", help="show CLI and state compatibility")
    version.add_argument("--json", action="store_true")

    init = sub.add_parser("init", help="create a minimal private workspace")
    init.add_argument("target", nargs="?", default=".")
    init.add_argument(
        "--runtime",
        choices=sorted(onboarding.RUNTIME_FILES),
        default="generic",
    )
    init.add_argument("--dry-run", action="store_true")

    doctor_parser = sub.add_parser("doctor", help="run read-only diagnostics")
    doctor_parser.add_argument("--json", action="store_true")

    migrate = sub.add_parser("migrate", help="migrate legacy configuration only")
    migrate.add_argument("--dry-run", action="store_true")
    migrate.add_argument("--confirm")

    repos = sub.add_parser("repos", help="list configured repositories and policies")
    repos.set_defaults(func=workspace.cmd_repos)

    start = sub.add_parser("start", help="create a task Worktree workspace")
    start.add_argument("task_id")
    start.add_argument("--repo", action="append", default=[])
    start.add_argument("--no-fetch", action="store_true")
    start.set_defaults(func=workspace.cmd_start)

    status = sub.add_parser("status", help="show recorded and current Git state")
    status.add_argument("task_id", nargs="?")
    status.add_argument("--all", action="store_true")
    status.add_argument("--json", action="store_true")
    status.set_defaults(func=workspace.cmd_status)

    snapshot = sub.add_parser("snapshot", help="create a read-only task snapshot")
    snapshot.add_argument("--json", action="store_true")
    snapshot.add_argument("--stale-days", type=int, default=14)

    audit = sub.add_parser(
        "audit-worktrees", help="classify Worktrees without modifying them"
    )
    audit.add_argument("--json", action="store_true")
    audit.add_argument("--stale-days", type=int, default=14)

    prepare = sub.add_parser(
        "prepare", help="check explicit paths and create one commit"
    )
    prepare.add_argument("task_id")
    prepare.add_argument("--repo", required=True)
    prepare.add_argument("--path", action="append", required=True)
    prepare.add_argument("--message", required=True)
    prepare.add_argument("--check-only", action="store_true")
    prepare.add_argument("--allow-sensitive", action="store_true")
    prepare.add_argument("--allow-large", action="store_true")
    prepare.add_argument("--max-bytes", type=int, default=5 * 1024 * 1024)
    prepare.set_defaults(func=workspace.cmd_prepare)

    finish = sub.add_parser("finish", help="plan or execute configured integration")
    finish.add_argument("task_id")
    finish.add_argument("--dry-run", action="store_true")
    finish.add_argument("--confirm")
    finish.set_defaults(func=workspace.cmd_finish)

    abort = sub.add_parser("abort", help="mark a task aborted and preserve evidence")
    abort.add_argument("task_id")
    abort.set_defaults(func=workspace.cmd_abort)

    repair = sub.add_parser("repair", help="inspect or resume a failed lifecycle")
    repair.add_argument("task_id")
    repair.add_argument("--restore-worktrees", action="store_true")
    repair.add_argument("--resume-finish", action="store_true")
    repair.add_argument("--reconcile-integrated", action="store_true")
    repair.add_argument("--clear-stale-errors", action="store_true")
    repair.add_argument("--confirm")
    repair.set_defaults(func=workspace.cmd_repair)

    cleanup = sub.add_parser("cleanup", help="safely remove one task's Worktrees")
    cleanup.add_argument("task_id")
    cleanup.add_argument("--dry-run", action="store_true")
    cleanup.add_argument("--confirm")
    cleanup.set_defaults(func=workspace.cmd_cleanup)

    launch = sub.add_parser("launch", help="print or run a configured runtime")
    launch.add_argument("task_id")
    launch.add_argument(
        "--runtime",
        required=True,
        help="runtime key from runtime_commands",
    )
    launch.add_argument("--execute", action="store_true")
    launch.set_defaults(func=workspace.cmd_launch)
    return parser


def selected_root(args: argparse.Namespace) -> Path:
    return Path(args.root).expanduser().resolve() if args.root else Path.cwd().resolve()


def dispatch(args: argparse.Namespace) -> int:
    if args.command == "version":
        value = {
            "cli_version": __version__,
            "supported_state_versions": [1],
            "config_version": config.CONFIG_VERSION,
        }
        if args.json:
            print(json.dumps(value, indent=2))
        else:
            print(f"cockpit {__version__}")
            print("config version: 1; supported state versions: 1")
        return 0
    if args.command == "init":
        return onboarding.init_workspace(
            Path(args.target), runtime=args.runtime, dry_run=args.dry_run
        )
    if args.command == "doctor":
        report = doctor.doctor_report(selected_root(args), args.registry)
        return doctor.print_report(report, as_json=args.json)
    if args.command == "migrate":
        return migration.migrate(
            selected_root(args), dry_run=args.dry_run, confirm=args.confirm
        )
    if args.command in {"snapshot", "audit-worktrees"}:
        root = workspace.canonical_root(args.root)
        value = inventory.build_snapshot(root, stale_days=args.stale_days)
        return inventory.print_snapshot(value, as_json=args.json)
    return int(args.func(args))


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return dispatch(args)
    except (
        workspace.WorkspaceError,
        config.ConfigError,
        RuntimeError,
        ValueError,
    ) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("interrupted; run `cockpit status` or `cockpit repair`", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
