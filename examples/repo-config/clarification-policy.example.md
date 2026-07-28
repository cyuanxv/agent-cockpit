---
type: clarification-policy
title: Clarification Policy Example
description: Public-safe configuration for four-level profile-aware clarification.
---

# Clarification Policy

Copy this file to `repo-config/clarification-policy.md` in your private
workspace, then change only rules you understand.

```yaml
type: clarification-policy
version: 1
default_preset: safe
language: en
max_questions_per_round: 3
proactive_unknown_unknowns: true
rule_overrides: []
safety_overrides: []
```

Non-risk rules can be raised or lowered with an exact rule ID:

```yaml
rule_overrides:
  - rule: gap.output-shape
    level: 2
    scope: global
    reason: "Use Markdown when the output format is unspecified."
```

Rules beginning with `risk.` require a separate, explicit safety override:

```yaml
safety_overrides:
  - rule: risk.publication
    level: 2
    scope: project:example
    acknowledged: true
    reason: "Allow publication of an already reviewed build."
    expires_at: 2026-12-31
```

Lowering a safety rule must show a warning when it is applied. Multiple risks
are cumulative: every matched risk must have a valid override before the final
level can be lowered. Runtime permissions, tool confirmations, and repository
policies always remain authoritative.
