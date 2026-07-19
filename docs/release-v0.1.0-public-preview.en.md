# v0.1.0-public-preview Release Notes

The first public preview of Agent Cockpit.

This is a sanitized methodology skeleton for advanced agent users who want to build their own private workspace. It is not an agent runtime and does not include private tasks, knowledge bases, accounts, local paths, or business data.

## Included

- `method/`: working discipline, readiness checks, completion gates, task ledgers, recovery rules, knowledge-base quickstart, and workspace isolation.
- `profiles/`: templates for research, proposals, demos, toolmaking, and handoff.
- `skills/`: public-safe reusable skill examples.
- `adapters/`: notes for using the same method across Codex, Claude Code, Gemini CLI, Kimi Code, and similar runtimes.
- `examples/`: safe examples for user profiles, project state, task folders, repository config, journals, decision records, and knowledge bases.
- `scripts/init-cockpit.sh`: an initialization script for creating a private workspace from the public skeleton.
- `docs/why-agent-cockpit.*.md` and `docs/launch-article.*.md`: project rationale and launch article.

## Quick Start

```bash
git clone https://github.com/cyuanxv/agent-cockpit.git
cd agent-cockpit
bash scripts/init-cockpit.sh ~/my-agent-cockpit
```

Then continue from `README.md` or `README.zh.md`.

## Current Limits

- No model calls, sandboxing, browser control, cloud execution, or account integrations.
- No private task history, real knowledge bases, project registries, or personal working memory.
- Public documents and examples are intentionally weaker than a real private workspace.
- Users still need to adapt the skeleton to their own projects, privacy boundaries, and agent runtimes.

## Roadmap

- Add more complete example tasks.
- Improve initialization and private-workspace migration.
- Add more user-profile extraction workflows across agent runtimes.
- Document sanitized export and safety scanning workflows.
- Collect external user feedback and reduce onboarding friction.
