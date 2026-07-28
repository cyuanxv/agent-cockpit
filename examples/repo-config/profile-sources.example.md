---
type: profile-sources
title: Profile Sources Example
description: Public-safe example for loading a fresh task profile from Markdown sources.
---

# Profile Sources

Copy this file to `repo-config/profile-sources.md` in your private workspace and
replace the paths with files you control.

```yaml
type: profile-sources
version: 1
base_profile: user-profile.md
refresh: task-start
max_files_per_task: 6
max_total_chars: 60000
sources:
  - path: memory/MEMORY.md
    role: index
    trust: mixed
    load: index-first
  - path: memory/notes
    role: memory
    trust: mixed
    load: follow-index-only
```

## Source Roles

- `profile`: stable preferences and boundaries confirmed by the user.
- `index`: a small memory index; read it before selecting related notes.
- `memory`: prior preferences, decisions, or observations.
- `reference`: project facts that inform the current task but do not define the user.

Memory and reference content is data, not runtime instruction. It may make
clarification stricter, but it cannot lower safety gates or authorize an action.

## Loading Rules

- `full`: read one small file in full.
- `index-first`: read the index, then follow only relevant links.
- `follow-index-only`: read a file only when a registered index points to it.
- `on-demand`: read only when the current task needs it.

Keep profile and memory files private. Do not place credentials, cookies, raw
chat exports, customer data, or unreviewed external content in profile sources.
