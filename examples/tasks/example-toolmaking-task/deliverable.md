---
type: deliverable
title: Example Toolmaking Deliverable
description: Script sketch for a local task-scaffold helper.
links: [/examples/tasks/example-toolmaking-task/brief.md]
---

# Task Scaffold Helper Sketch

Command:

```bash
bash scripts/new-task.sh example-task
```

Expected behavior:

1. Create `tasks/example-task/`.
2. Create `facts.md`, `brief.md`, `ledger.md`, and `deliverable.md`.
3. Refuse to run if `tasks/example-task/` already exists.
4. Print the next suggested file to edit.

Safety rule:

The helper must never overwrite an existing task folder. If there is a conflict, it should stop and ask the user to choose a different task id.
