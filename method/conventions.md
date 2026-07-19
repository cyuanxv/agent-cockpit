---
type: method
title: Conventions
description: Public-safe naming, directory, and frontmatter conventions.
---

# Conventions

## Directory Roles

- `method/`: reusable operating rules.
- `profiles/`: task templates.
- `skills/`: reusable agent skills.
- `adapters/`: runtime and delivery adapters.
- `scripts/`: setup and helper scripts.
- `examples/`: safe starter templates.
- `tasks/`: private task folders, created in your own workspace.
- `journal/`: private daily memory.
- `decision-records/`: private decision history.
- `repo-config/`: private registries.
- `kbs/`: private knowledge bases.

## Naming

| Item | Pattern | Example |
|---|---|---|
| Task folder | `<YYYY-MM-DD>-<slug>` | `2026-01-15-example-research` |
| Facts file | `facts.md` or timestamped fact notes | `facts.md` |
| Brief | `brief.md` | `brief.md` |
| Ledger | `ledger.md` | `ledger.md` |
| Deliverable | `deliverable.md` | `deliverable.md` |
| Skill | `skills/<slug>/SKILL.md` | `skills/clarify-question/SKILL.md` |

## Frontmatter Types

Common values:

`task | brief | ledger | deliverable | journal | decision | kb-note | skill | registry | profile | method | reference | fact | note | index`

Keep unknown frontmatter fields non-fatal. Agents should ignore fields they do not understand.

## Artifacts

- Keep large generated media outside git by default.
- Add a small README or manifest when local artifacts are needed for traceability.
- Keep only final, intentionally versioned artifacts in git.
