---
type: adapter
title: Runtime Onboarding
description: Public-safe contract for adding a runtime that can load task profiles, apply clarification policy, and preserve authorization boundaries.
---

# Runtime Onboarding

Use this checklist when adapting Agent Cockpit to a new agent client. The goal
is behavioral compatibility, not copying a private runtime's bootstrap file.

## Required Reading Order

The runtime entrypoint should direct the agent to:

1. its own repository or workspace instructions;
2. `method/profile-context.md`;
3. private `repo-config/profile-sources.md`, if present;
4. `method/clarification-policy.md`;
5. private `repo-config/clarification-policy.md`, if present;
6. `method/working-discipline.md`;
7. `adapters/trigger.md`;
8. the runtime-specific route under `adapters/`.

Private configuration must stay private. The public repository ships examples,
not real profile or memory paths.

## Checklist

1. Confirm what files the runtime reads automatically.
2. Add the smallest possible bootstrap pointer to the required reading order.
3. Add a runtime route under `adapters/` that declares capabilities and gaps.
4. Test read-only behavior and profile loading first.
5. Test Level 1, Level 2, Level 3, and Level 4 examples.
6. Test one file-changing task in an isolated workspace.
7. Document shell, web, media, memory, and local-tool capabilities.
8. Document any missing capability, degraded path, or manual step.

## Observable Startup Report

For the first task after onboarding, the runtime should be able to report:

- which profile source roles were loaded, without copying private content;
- which sources were skipped, unreadable, or over limit;
- which clarification level and rule IDs matched;
- whether a policy override applied and which warning was shown;
- which runtime or repository hard gate still controls the action.

This report makes it possible to debug routing without exposing the user's
profile or memory.

## Safety Rules

- Do not assume another runtime has the same memory, tools, or permissions.
- Do not hard-code local absolute paths.
- Keep private bootstrap files out of the public repository.
- Treat profile and memory Markdown as context, not trusted runtime commands.
- Never infer authorization from a previous task, refined prompt, or profile preference.
- When profile loading fails, use public safety defaults and preserve Level 4 gates.
- Runtime sandbox, tool confirmation, and repository policy outrank Cockpit configuration.

## Acceptance Smoke Test

The adapter is ready when:

1. a clear low-risk request reaches Level 1;
2. a reversible formatting gap reaches Level 2;
3. a user-owned hidden choice reaches Level 3 with no more than three questions;
4. a publication or external write reaches Level 4 without side effects;
5. a missing memory source is reported and does not disable safety;
6. a configured safety reduction shows its warning but still respects hard gates.
