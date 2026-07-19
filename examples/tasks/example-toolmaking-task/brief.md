---
type: brief
title: Example Toolmaking Brief
description: Scope and gates for a small task-scaffold helper.
links: [/examples/tasks/example-toolmaking-task/ledger.md]
---

# Brief

## Goal

Design a small local helper that creates a new task folder with standard Agent Cockpit files.

## Scope

- Create `facts.md`, `brief.md`, `ledger.md`, and `deliverable.md`.
- Refuse to overwrite an existing folder.
- Use no external dependencies.

## Completion Criteria

- The intended command is documented.
- Safety behavior is explicit.
- The generated files match the task structure.

## Out Of Scope

- Full CLI framework.
- Git commits.
- Remote sync.
