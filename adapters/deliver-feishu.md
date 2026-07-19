---
type: adapter
title: External Delivery Adapter
description: Public-safe delivery checklist for sending a task deliverable to an external document or messaging system.
---

# External Delivery Adapter

Use this adapter when a task deliverable needs to be copied or posted outside the local workspace.

## Preconditions

- The target destination is named in the task brief.
- The user has explicitly authorized the external delivery action.
- The deliverable has passed the task completion gates.
- No credentials, private notes, or unrelated task history are included.

## Steps

1. Re-read the final deliverable.
2. Confirm the destination and format with the user if either is ambiguous.
3. Convert the deliverable only as much as the destination requires.
4. Send or upload through the user's approved tool.
5. Record the destination link or receipt in the task ledger.

## Safety Rules

- Do not store API keys, webhook URLs, tokens, cookies, or app secrets in the repository.
- Do not send external messages without explicit user authorization.
- Do not treat a local draft as published until the destination is read back or otherwise verified.
