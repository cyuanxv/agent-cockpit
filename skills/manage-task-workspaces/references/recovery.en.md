---
type: public-i18n
title: Worktree Recovery
description: English recovery guide for interrupted Agent Cockpit task lifecycles.
source: /skills/manage-task-workspaces/references/recovery.md
language: en
---

# Worktree Recovery

Start with `cockpit status <task-id>` and `cockpit repair <task-id>`. Preserve
the evidence; do not force-remove Worktrees, force-push, or rewrite shared
history.

- Missing Worktree: use `repair --restore-worktrees` while the task branch
  still exists.
- Interrupted integration: fix the cause, then use
  `repair --resume-finish --confirm <phrase>`.
- Merged PR with stale `waiting_review`: refresh the configured local base ref,
  then use `repair --reconcile-integrated`.
- Rejected cleanup: resolve dirty files, unintegrated commits, review waits,
  manual gates, or repair state first. There is no force option.
- Abandoned task: `abort` preserves files, Worktrees, branches, and audit state.
- Bad commit already on a shared branch: create a correction or use
  `git revert <bad-commit>`; do not rewrite shared history.
