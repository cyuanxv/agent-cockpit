---
type: method
title: Knowledge Base Protocol
description: Public-safe rules for creating, connecting, and retiring local knowledge bases.
---

# Knowledge Base Protocol

Agent Cockpit treats knowledge bases as curated long-term memory, not raw chat dumps.

## Knowledge Base Types

| Type | Use Case | Git Policy |
|---|---|---|
| Static KB | Human-curated reusable notes | Can be tracked by the private workspace |
| Live KB | Scripts or agents write to it regularly | Prefer an independent repository |
| Team KB | Shared with other people or a team remote | Keep it isolated and commit only from inside that repository |

## Before Connecting A KB

Ask:

1. Does an automated job write to this directory?
2. Does it have its own remote, audience, or publish cycle?
3. Could it contain data that should not enter the main workspace?
4. Is it shared with other people?

If any answer is yes, isolate it as a live or team KB.

## Write Rules

- Use an ingest path or documented workflow; do not casually write stable KB pages from a chat.
- Keep raw process history in task folders.
- Move only stable reusable knowledge into `wiki/`.
- Keep sources and drafts separate from stable notes.
- Store credentials outside Markdown.

## Suggested KB Layout

```text
kbs/<kb-name>/
├── INDEX.md
├── SCHEMA.md
├── tags-vocabulary.md
├── inbox/
├── sources/
├── wiki/
└── sandbox/
```

## Traceability

When a task produces reusable knowledge, record the task path in the KB note and record the KB destination in the task ledger.
