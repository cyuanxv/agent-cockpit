---
type: adapter
title: Runtime Onboarding
description: Public-safe checklist for adding a new agent runtime to Agent Cockpit.
---

# Runtime Onboarding

Use this checklist when adapting Agent Cockpit to a new agent client.

## Checklist

1. Confirm what files the runtime reads automatically.
2. Add a small adapter note under `adapters/`.
3. Test read-only behavior first.
4. Test one simple file-changing task in an isolated workspace.
5. Check whether the runtime can run shell commands, browse the web, inspect images, or use local tools.
6. Document any missing capability or required manual step.

## Safety Rules

- Do not assume another runtime has the same memory, tools, or permissions.
- Do not hard-code local absolute paths.
- Keep private bootstrap files out of the public repository.
