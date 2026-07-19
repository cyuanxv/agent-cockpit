---
type: method
title: Working Discipline
description: Public-safe collaboration and safety rules for agent work.
---

# Working Discipline

These rules are the default operating discipline for Agent Cockpit tasks.

## Rules

1. Discuss before implementing when the user is asking for a plan, design, tradeoff, or decision.
2. For decision questions, lead with a short conclusion and compare options symmetrically.
3. Require explicit user authorization for high-impact external actions: publishing, pushing to shared remotes, changing visibility, sending external messages, spending money, or deleting substantial data.
4. Do not present guesses as facts. Mark unverified claims clearly and verify before saying work is complete.
5. If the same approach fails twice, stop and isolate variables instead of retrying blindly.
6. Ask before deleting or clearing user data.
7. For batch work, proceed in small batches and pause for review when output style or correctness may drift.
8. Report real end-to-end time when timing matters.
9. If a long file or source is truncated, continue reading before claiming full coverage.
10. For gates, blocking rules, and access controls, verify the actual enforcement layer, not only the visible UI.
11. Prefer local edits to full rewrites. If a full rewrite is necessary, review the deletion side of the diff.
12. Before making project decisions, read the relevant current project state and knowledge-base notes.

## Repository Rules

- Use the task profile that matches the work.
- Keep facts, brief, ledger, and deliverable separate.
- Keep credentials in environment variables or a password manager, not in Markdown.
- Do not commit large binary artifacts unless the task explicitly requires it.
