# Agent Cockpit v0.3.0: Installable Worktree CLI

Agent Cockpit v0.3.0 turns the previously repository-local Worktree workflow
into an installable, diagnosable, and recoverable `cockpit` command.

## Highlights

- Install from the fixed GitHub tag with `pipx` or `uv tool`.
- Create a minimal private workspace with `cockpit init`.
- Diagnose Git, configuration, GitHub CLI, and state files with
  `cockpit doctor`.
- Run the complete task lifecycle with `repos`, `start`, `status`, `prepare`,
  `finish`, `repair`, `abort`, `cleanup`, and `launch`.
- Inspect all tasks without side effects using `snapshot` and
  `audit-worktrees`.
- Preview legacy repository-policy migration before writing any configuration.
- Configure runtime commands, confirmation phrases, commit-message rules, and
  per-repository integration policies.

## Install

Agent Cockpit requires Python 3.10+ and Git. It supports macOS, Linux, and WSL.
The CLI is distributed from GitHub and is not published to PyPI.

```bash
pipx install git+https://github.com/cyuanxv/agent-cockpit.git@v0.3.0
# or
uv tool install git+https://github.com/cyuanxv/agent-cockpit.git@v0.3.0
```

Create and check a new private workspace:

```bash
cockpit init --runtime codex ~/my-agent-cockpit
cockpit --root ~/my-agent-cockpit doctor
```

## Safety Model

- A new workspace defaults to one local repository, manual integration, and no
  remote.
- `finish` first produces a dry-run plan and requires the configured
  confirmation phrase before integration.
- `cleanup` is a separate confirmation and refuses dirty, review-pending,
  repair-pending, manual-gated, or unintegrated tasks.
- Nested repository mounts must already be ignored by the workspace repository.
- Snapshot and audit commands do not fetch, check out branches, or modify task
  state.
- Initialization refuses conflicting files and parent-repository
  subdirectories without partial writes.

## Upgrade From v0.2

v0.2 workspaces may install the CLI without replacing their Markdown methods or
private content. Preview legacy policy migration first:

```bash
cockpit --root ~/my-agent-cockpit migrate --dry-run
```

Review the generated configuration before confirming migration. Never copy a
private workspace back into the public repository.

## Known Boundaries

- v0.3.0 supports state schema version 1.
- GitHub CLI is optional unless a repository uses pull-request integration.
- Taskboard, MCP, Plugin, Web, Node, and private Agent writes are not included.
- Maintainer clean-room verification passed on macOS; CI verifies installation
  and tests on macOS and Ubuntu with Python 3.10 and 3.12. External first-run
  feedback is still welcome through the repository issue form.
