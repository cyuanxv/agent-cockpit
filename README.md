# Agent Cockpit

[![CI](https://github.com/cyuanxv/agent-cockpit/actions/workflows/ci.yml/badge.svg)](https://github.com/cyuanxv/agent-cockpit/actions/workflows/ci.yml)

Agent Cockpit is a model-agnostic, Markdown-first control plane for working with coding and research agents. It is not an agent runtime and does not replace tools like Codex, Claude Code, or Gemini CLI. It is a lightweight methodology layer for turning repeated AI work into scoped tasks, explicit facts, completion gates, handoff documents, and reusable skills.

In short: your runtime makes the model use tools; Agent Cockpit makes the work bounded, evidence-backed, reviewable, and recoverable.

## Good Fit

- You often ask coding agents or research agents to do research, planning, demos, scripts, or handoff documents.
- You want each task to have facts, a brief, a ledger, and a deliverable.
- You want explicit gates for risky actions such as publishing, deleting data, external messages, and batch commits.
- You want each task to use the latest profile and Markdown memory to decide whether to execute, state an assumption, clarify, or wait for authorization.
- You want repeated work to become profiles, skills, and reusable methods.

## Not A Good Fit

- You want a complete agent runtime out of the box.
- You want built-in model calls, sandboxing, browser control, or cloud execution.
- You want to reuse someone else's private tasks, knowledge base, or working memory.

## What Is Included

- `method/`: dynamic task profiles, four-level clarification policy, working rules, readiness checks, completion gates, task ledgers, recovery, and workspace isolation.
- `profiles/`: task templates for research, proposals, demos, toolmaking, and handoff.
- `skills/`: reusable local skills that are generic enough to publish.
- `adapters/`: runtime routing notes for using the same method across agent clients.
- `scripts/`: setup scripts for copying the public template into a private workspace.
- `examples/`: safe templates for building your own private profile, state file, task folders, registries, journal, decisions, and knowledge base.

## Languages

- `README.md` is English by default for GitHub.
- Chinese readers can start from `README.zh.md`.
- Documents that have been genuinely translated use `.en.md` / `.zh.md` suffixes. Do not duplicate the same text as a fake translation; historical documents that still need translation keep their original filenames.

## 10-Minute Start

1. Fork or copy this repository as a private workspace template.
2. Run the initializer for your agent runtime; it creates a root entrypoint, active configuration, and the default `clarify-question` Skill.
3. Edit the generated `user-profile.md`.
4. Pick one profile to try first, such as `profiles/research.md` or `profiles/handoff.md`.
5. Create a task folder with at least `facts.md`, `brief.md`, and `ledger.md`.
6. Fill `method/readiness.md` before execution.
7. Track OPEN / CLOSED / BLOCKED work in `method/loop-ledger.md` format.
8. Close the task against `method/completion-gates.md`.

## Private Directories

This public repository does not include real private `user-profile`, `project-state`, `tasks/`, `repo-config/`, `journal/`, `decision-records/`, or `kbs/` data. Build your private workspace from the templates in `examples/`.

See `docs/private-workspace-migration.en.md` for the full migration path. Chinese version: `docs/private-workspace-migration.zh.md`.

## User Profile

If you do not know how to write a user profile, start with `method/user-profile-quickstart.md`. The recommended workflow is to ask several agents you already use to summarize your collaboration style, then manually remove private details, merge duplicates, and keep only stable preferences and safety boundaries.

## Profile-Aware Clarification

`method/profile-context.md` tells an agent how to build a temporary task profile from the current base profile, user-selected Markdown files or directories, and the current conversation. `method/clarification-policy.md` then makes one of four decisions:

1. Execute directly when the request is clear and low risk.
2. State a reversible assumption and continue.
3. Ask 1-3 questions when a hidden choice would materially change the result.
4. Stop for explicit authorization before external writes, publication, deletion, payment, permission changes, private-data handling, or irreversible actions.

After initialization, customize the generated `repo-config/profile-sources.md` and `repo-config/clarification-policy.md`. Every Cockpit policy is configurable, but lowering a safety level requires a specific acknowledgement and visible warning, and can never override runtime or repository hard gates.

## Init Script

Choose a runtime with `--runtime`. The initializer creates the root file that
runtime reads, writes active profile and clarification configuration, and
installs `clarify-question` by default:

```bash
bash scripts/init-cockpit.sh --runtime codex ~/my-agent-cockpit
```

Supported runtimes are `codex`, `claude`, `gemini`, `kimi`, and `generic`.
Choose another public Skill explicitly, disable Skill installation, or preview
the operation without writing:

```bash
bash scripts/init-cockpit.sh --runtime claude --skill kimi-code-video ~/my-agent-cockpit
bash scripts/init-cockpit.sh --runtime generic --no-skills ~/my-agent-cockpit
bash scripts/init-cockpit.sh --runtime codex --dry-run ~/my-agent-cockpit
```

The script never overwrites an existing file. Identical files are unchanged;
different files are reported as conflicts and return exit code 3.
`--dry-run` does not create the target directory.

## Experimental Worktree Script

`skills/manage-task-workspaces/` is an experimental/frozen v0.1 example, not
the installable v0.2 CLI. Do not build long-lived automation around its
repository-local path. Installation, configuration, migration, and diagnostics
are planned for v0.3.0.

## Why Agent Cockpit

Read `docs/why-agent-cockpit.en.md` for the project rationale. Chinese version: `docs/why-agent-cockpit.zh.md`.

For a publication-ready overview, read `docs/launch-article.en.md`. Chinese version: `docs/launch-article.zh.md`.

## Release Notes

The v0.2.0 release notes are in `docs/release-v0.2.0-profile-aware-foundation.en.md`. Chinese version: `docs/release-v0.2.0-profile-aware-foundation.zh.md`.

Historical public-preview notes remain in `docs/release-v0.1.0-public-preview.en.md`.

## Maintenance And Contributions

- Changes: [`CHANGELOG.md`](CHANGELOG.md)
- Security reports: [`SECURITY.md`](SECURITY.md)
- Contributions: [`CONTRIBUTING.md`](CONTRIBUTING.md)

## Privacy Boundary

This repository is a sanitized methodology skeleton. Replace example paths, registries, project names, and workspace conventions with your own private versions before use. Real user data, business data, account credentials, and internal company information should stay in your private workspace and should not enter a public repository.

## License

Agent Cockpit is released under the [MIT License](LICENSE).
