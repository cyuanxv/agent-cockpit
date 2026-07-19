---
type: method
title: Completion Gates
description: Public-safe checks before declaring a task complete.
---

# Completion Gates

Before closing a task, verify the result against its type.

## General Gates

- The deliverable matches the brief.
- Required files were created or updated.
- Important claims are backed by sources or marked as assumptions.
- Tests, smoke checks, or review steps were run when relevant.
- Limitations and next steps are explicit.
- No private data, credentials, or unrelated history were added.

## Research Gates

- Current facts were verified when the topic is time-sensitive.
- Source reliability is clear.
- Recommendation and evidence are separated.

## Code Or Tool Gates

- The changed files are scoped.
- The tool has a basic usage path.
- Error behavior is described.
- Tests or smoke checks passed, or the gap is stated.

## Handoff Gates

- The handoff is self-contained.
- Inputs, constraints, and acceptance criteria are clear.
- The downstream agent can act without reading private history.
