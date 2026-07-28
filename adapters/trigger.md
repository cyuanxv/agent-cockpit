---
type: adapter
title: Trigger Router
description: Load a fresh task profile, choose a clarification level, then route substantial work to the right Agent Cockpit profile.
---

# Trigger Router

Use this router for every input. Keep the first pass lightweight so a one-off
answer or casual conversation does not become unnecessary process.

## Step 0: Profile And Clarification

1. Load the task profile using `method/profile-context.md`.
2. Evaluate risk, user-owned choices, request completeness, and concrete hidden
   choices under `method/clarification-policy.md`.
3. Apply the highest matching level:
   - Level 1: execute directly.
   - Level 2: state the key reversible assumption, then execute.
   - Level 3: explain the material fork and use
     `skills/clarify-question/SKILL.md` to ask 1-3 questions.
   - Level 4: stop the side effect and request explicit authorization.
4. Only after this judgment, choose a task profile.

Loading a profile does not authorize an action. A preference from memory cannot
override runtime permissions, tool confirmations, or repository policy.

## Task Routes

- One-off answer or casual chat: answer normally.
- Research: use `profiles/research.md`.
- Proposal or design: use `profiles/proposal.md`.
- Demo or prototype: use `profiles/demo.md`.
- Workflow, script, agent, or skill: use `profiles/toolmaking.md`.
- Vague question that should become a handoff: use `profiles/handoff.md` and `skills/clarify-question/SKILL.md`.

The route describes how to organize the work; it does not decide whether an
external action is allowed. A Level 4 gate applies to every route, including a
one-off answer.

## Lightweight Completeness Check

Check the real goal, scope, output shape, and success criteria. Do not count
missing fields mechanically:

- If the gap is reversible and low impact, use Level 2.
- If the gap creates a user-owned fork that changes the result, use Level 3.
- If the request is clear enough and low risk, use Level 1.

## Substantial Work

For a routed task:

1. Preserve source facts before interpretation.
2. Compile a brief and acceptance criteria.
3. Use an isolated workspace before changing files.
4. Track OPEN / CLOSED / BLOCKED work.
5. Verify against completion gates before closing.

## Privacy

Keep real profiles, memory, task history, and private data in the private
workspace. Public examples should contain only generic paths and synthetic data.
