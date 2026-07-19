---
type: method
title: Loop Ledger
description: Public-safe status model for tracking task progress.
---

# Loop Ledger

Use a ledger to make task progress recoverable outside the chat window.

## States

- `OPEN`: work remains.
- `CLOSED`: the item is complete and verified.
- `BLOCKED`: progress requires user input or an external state change.
- `OUT_OF_SCOPE`: intentionally excluded from this task.
- `REOPEN`: previously closed work needs more attention.
- `INVALID`: output was produced but should not be used.

## Recommended Sections

```markdown
## Readiness

## Work Items

## Completion Gates

## Verification

## Next Step
```

Update the ledger as work progresses. Do not wait until the end to mark everything at once.
