---
type: profile
title: Claude Code Routing
description: Public, generic routing notes for using Agent Cockpit with Claude Code.
---

# Claude Code Routing

Use this file as a starting point for connecting Agent Cockpit to Claude Code. Replace paths and startup instructions with your own local setup.

## Basic Route

1. Open Claude Code in your private Agent Cockpit workspace.
2. Read your private user profile and the relevant `profiles/` task template.
3. For write tasks, create or switch to an isolated task branch or worktree before editing files.
4. Keep task files explicit: facts first, then brief, ledger, deliverable, and final verification.
5. Do not publish, push, delete large amounts of data, or send external messages without explicit user authorization.

## Skill Strategy

- Keep private or machine-specific skills outside the public repository.
- Publish only generic skills that do not contain local paths, private project names, credentials, or real task history.
- When a skill should work across runtimes, put it under `skills/<skill-name>/` with a self-contained `SKILL.md`.
- If a skill depends on a local binary or account, document the environment variable or installation step instead of hard-coding a local path.

## Suggested Local Setup

Create your own private bootstrap file for Claude Code that points to:

- your user profile,
- `adapters/trigger.md`,
- `method/working-discipline.md`,
- the relevant `profiles/` template,
- and any private skills you choose to enable.

Do not commit that private bootstrap file to a public repository if it includes personal paths or internal project names.
