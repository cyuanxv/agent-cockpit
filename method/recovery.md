---
type: method
title: Recovery
description: Public-safe recovery rules for interrupted or failed agent tasks.
---

# Recovery

Use this when a task is interrupted, confused, or repeatedly failing.

## Recovery Steps

1. Re-read the task brief and ledger.
2. Identify the last verified output.
3. Separate facts from guesses.
4. Mark unusable output as `INVALID` instead of silently overwriting it.
5. If the same failure repeats, change only one variable at a time.
6. Ask the user when the next step requires missing context or explicit authorization.

## Do Not

- Claim completion without checking the actual files or external state.
- Delete partial user work without permission.
- Retry the same failing command indefinitely.
- Hide uncertainty in a polished final answer.
