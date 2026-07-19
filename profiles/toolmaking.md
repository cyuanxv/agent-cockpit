---
type: profile
title: Toolmaking Profile
description: Public-safe task profile for scripts, workflows, agents, and skills.
---

# Toolmaking Profile

Use this profile when creating a reusable workflow, script, agent adapter, or skill.

## Workflow

1. Define the repeated task the tool should remove.
2. Decide whether it should be a small script, a skill, or documentation.
3. Specify inputs, outputs, side effects, and safety gates.
4. Implement the smallest useful version.
5. Run it on a realistic sample.
6. Document usage, limitations, and recovery behavior.

## Completion Gates

- The tool has a clear command or trigger.
- It avoids hidden external side effects.
- It handles missing inputs predictably.
- It has a smoke test or example run.
- Secrets and local paths are not hard-coded.
