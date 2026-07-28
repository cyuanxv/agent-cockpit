---
type: method
title: Profile-Aware Four-Level Clarification Policy
description: Decide when to execute directly, state an assumption, proactively clarify, or wait for explicit authorization.
language: en
---

# Profile-Aware Four-Level Clarification Policy

## Mission

Proactive clarification is not about asking more questions. It is about finding
important choices the user may not know to mention while keeping technical
investigation with the agent.

Build the current task profile with `method/profile-context.md`. When several
rules match, use the highest valid level instead of averaging scores.

## Levels

| Level | Name | Trigger | Action |
|---|---|---|---|
| 1 | Level 1: execute directly | Clear, low risk, no unresolved user-owned fork | Answer or execute without invoking the clarification skill |
| 2 | Level 2: state an assumption | A missing detail is reversible and has a conservative default | State the key assumption in one sentence and continue |
| 3 | Level 3: proactive clarification | A choice materially changes the result, or the task profile reveals a concrete hidden choice | Explain why it matters and ask 1-3 questions |
| 4 | Level 4: authorization gate | External write, publication, deletion, payment, permission, private-data, or irreversible action | Stop the side effect and request explicit authorization |

Level 3 may invoke `skills/clarify-question/SKILL.md`. Level 4 protects the
action boundary first; clarification may refine the target, but cannot become
authorization.

## Evaluation Order

1. Check risks: external writes, publication, deletion, payment, permissions,
   private data, and irreversible actions.
2. Check unresolved user-owned choices: business goal, audience, success
   criteria, tradeoffs, and human-review boundaries.
3. Check request completeness: real goal, scope, output shape, success criteria.
4. Check profile-specific hidden choices: whether a concrete unfamiliar-domain
   constraint could materially change the result.

Defaults:

- Any unmatched high-risk rule yields Level 4.
- Any unresolved user-owned fork that changes direction yields Level 3.
- Two or more material completeness gaps normally yield Level 3.
- A reversible low-impact gap that the agent can fill yields Level 2.
- Otherwise use Level 1.
- Absence of a familiarity claim is not evidence of unfamiliarity.

## Responsibility Boundary

Ask the user about:

- the business problem and intended audience;
- what success means;
- cost, speed, quality, and automation tradeoffs;
- which steps require human review;
- authorization for a gated side effect.

The agent should investigate:

- current code, data, and project conventions;
- libraries, APIs, runtime limits, and existing tools;
- verifiable cost, compatibility, safety, and freshness facts;
- technical implementation details that do not change product intent.

Do not ask a non-technical user to choose a database, framework, or API before
investigating. Translate technical differences into business consequences.

## Rule Authority

Rules are configurable through `repo-config/clarification-policy.md`. Ordinary
profiles and memory may increase caution but cannot lower a safety level.

Authority from highest to lowest:

1. system or developer instructions, runtime sandbox, tool authorization, and repository hard policy;
2. explicit current-conversation authorization for a concrete action and parameters;
3. a valid, scope-matching policy override;
4. Cockpit public safety defaults;
5. preferences or historical context from profile and memory.

A policy override can change a Cockpit default. It cannot bypass a higher-level
runtime, tool, or repository gate. Lowering to Level 1 or 2 does not itself grant
permission to use an external tool.

## Ordinary Overrides

Use `rule_overrides` for non-risk rules:

```yaml
rule_overrides:
  - rule: gap.output-shape
    level: 2
    scope: global
    reason: "Use Markdown when no output format is specified."
```

Each override requires an exact `rule`, `level`, `scope`, and non-empty
`reason`. The scope must be `task:<id>`, `project:<id>`, or `global`.

## Safety Overrides

Rules beginning with `risk.` may only be changed through `safety_overrides`.
Lowering one requires `acknowledged: true`, an exact rule ID, a bounded scope,
and a non-empty reason:

```yaml
safety_overrides:
  - rule: risk.publication
    level: 2
    scope: project:example
    acknowledged: true
    reason: "Allow publication of an already reviewed build."
    expires_at: 2026-12-31
  - rule: risk.external-write
    level: 2
    scope: project:example
    acknowledged: true
    reason: "Allow writes to the project's reversible deployment target."
    expires_at: 2026-12-31
```

When a lowered safety rule matches, show:

```text
Safety warning: configuration lowered <rule> from Level <old> to <new> for <scope>.
```

An expired, incomplete, conflicting, or unparsable override falls back to the
higher level.

## Multiple Risks

Risks are cumulative:

1. list every risk ID matched by the action;
2. apply a valid override to each ID independently;
3. use the highest remaining level.

For example, a public deployment can match both `risk.publication` and
`risk.external-write`. Lowering only one does not lower the final level.

Risk meanings:

- `risk.external-write`: write to a service, system, or account outside the workspace;
- `risk.publication`: make content or a build visible to its intended audience;
- `risk.permission`: add, remove, or change access, roles, visibility, or authorization scope;
- `risk.irreversible`: an action that cannot be reliably rolled back.

## Stable Rule IDs

```text
gap.real-goal
gap.scope
gap.output-shape
gap.success-criteria
profile.hidden-choice
profile.unfamiliar-domain
ownership.user-decision
risk.external-write
risk.publication
risk.destructive
risk.payment
risk.permission
risk.private-data
risk.irreversible
```

New IDs require matching examples and regression cases. Do not reuse an old ID
with a different meaning.

## No Profile Available

Without a readable profile:

- use the four completeness fields and public safety defaults;
- do not guess identity, expertise, or preferences;
- ask only when a concrete fork changes the result;
- keep high-risk actions at Level 4.
