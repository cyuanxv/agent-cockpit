# Agent Cockpit v0.2.0: Profile-aware Foundation

Agent Cockpit v0.2.0 turns the public preview into an initializer-backed,
profile-aware methodology package.

## Highlights

- Fresh task profiles can be assembled from `user-profile.md`, selected
  Markdown sources, and the current conversation.
- A four-level policy distinguishes direct execution, stated assumptions,
  active clarification, and explicit authorization.
- Codex, Claude Code, Gemini, Kimi, and generic runtimes receive a root
  instruction entrypoint.
- `clarify-question` is installed by default and other public Skills can be
  selected explicitly.
- Initialization is dry-runnable, idempotent, and non-overwriting.
- Repository checks and CI cover local links, frontmatter, Skill metadata,
  sensitive shapes, Shell syntax, and clean initialization on macOS and Linux.

## Upgrade From v0.1

Initialize into a new directory first:

```bash
bash scripts/init-cockpit.sh --runtime codex --dry-run ~/my-agent-cockpit-v2
bash scripts/init-cockpit.sh --runtime codex ~/my-agent-cockpit-v2
```

Move private profile and project content only after reviewing the generated
configuration. Do not copy a private workspace back into this public repository.
See [the migration guide](private-workspace-migration.en.md).

## Known Boundaries

- v0.2.0 is a method, configuration, and initializer release. It is not a
  packaged Worktree CLI.
- `skills/manage-task-workspaces/` remains a frozen experimental v0.1 example.
- Generic runtimes may need to be pointed at `AGENT_INSTRUCTIONS.md` manually.
- Maintainer clean-install tests are complete; first-run feedback from outside
  users continues through the
  [first-run issue form](https://github.com/cyuanxv/agent-cockpit/issues/new?template=first-run-feedback.yml).

The installable, diagnosable Worktree CLI is planned for v0.3.0.
