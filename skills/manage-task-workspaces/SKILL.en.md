---
type: public-i18n
title: Manage Task Worktrees
description: English companion for the installable Agent Cockpit Worktree lifecycle Skill.
source: /skills/manage-task-workspaces/SKILL.md
language: en
---

# Manage Task Worktrees

Use this Skill before an agent task first writes files. Read-only inspection
does not need a Worktree.

## Workflow

1. Check the workspace and configured repositories:

   ```bash
   cockpit --root <workspace-root> doctor
   cockpit --root <workspace-root> repos
   ```

2. Create the task workspace:

   ```bash
   cockpit --root <workspace-root> start <task-id> --repo <repo-key>
   ```

   The workspace repository is automatic. Each nested `mount_path` must already
   be ignored by its `.gitignore`.

3. Commit only explicit paths:

   ```bash
   cockpit --root <workspace-root> prepare <task-id> \
     --repo <repo-key> \
     --path <relative-path> \
     --message "<commit message>"
   ```

4. Preview integration before requesting authorization:

   ```bash
   cockpit --root <workspace-root> finish <task-id> --dry-run
   ```

5. Only after explicit user authorization, use the configured phrase:

   ```bash
   cockpit --root <workspace-root> finish <task-id> --confirm <phrase>
   ```

6. Preview and separately confirm cleanup:

   ```bash
   cockpit --root <workspace-root> cleanup <task-id> --dry-run
   cockpit --root <workspace-root> cleanup <task-id> --confirm cleanup
   ```

Cleanup preserves task branches and audit state, and refuses dirty,
review-pending, repair-pending, manual-gated, or unintegrated work. Read
[recovery.en.md](references/recovery.en.md) when a lifecycle is interrupted.
