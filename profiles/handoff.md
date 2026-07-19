---
type: profile
title: Handoff Profile
description: Public-safe task profile for clarification and downstream agent handoff.
---

# Handoff Profile

Use this profile when the task should be clarified and then handed to another agent or human.

## Workflow

1. Capture the original request.
2. Ask only the questions needed to remove material ambiguity.
3. Compile a self-contained prompt.
4. Include inputs, constraints, output format, and acceptance criteria.
5. Recommend the best execution surface.

## Completion Gates

- The downstream prompt can stand alone.
- No private context is required unless explicitly provided.
- The target tool or agent is named.
- Acceptance criteria are testable.
