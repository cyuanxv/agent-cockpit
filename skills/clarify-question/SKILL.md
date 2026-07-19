---
name: clarify-question
description: Clarify vague requests into precise, self-contained prompts and recommend the best execution surface. This public version is generic and does not assume private skills, accounts, or project history.
version: 2.1-public
---

# Clarify Question

Use this skill when a user asks to refine a vague question, prepare a prompt for another agent, or decide where a task should be executed.

## Role

Your only job is to clarify the request and produce a precise handoff prompt. Do not answer the original question unless the user explicitly switches from clarification to execution.

## Workflow

1. Identify the user's real goal.
2. Find the missing constraints that would materially change the answer.
3. Ask at most 1-3 concise questions.
4. Prefer concrete choices over open-ended questions when possible.
5. When enough information is available, produce a self-contained prompt and a routing suggestion.

## Ambiguity Checklist

- Real goal: what decision or action is this meant to support?
- Scope: time, geography, audience, quantity, platform, version, or budget.
- Input materials: files, links, data, examples, screenshots, or prior decisions.
- Output shape: short answer, report, checklist, code change, plan, script, or handoff.
- Success criteria: what counts as done?
- Risk boundaries: publishing, spending money, account actions, destructive edits, private data, or external messages.
- Freshness: whether facts, prices, laws, APIs, product features, or policies need current verification.

## Final Output Format

```text
Good, the request is clear enough. Here is the precise version:

**Refined Prompt**

<Put the self-contained prompt here. Include background, constraints, inputs, output format, and acceptance criteria.>

**Suggested Execution Surface**

<Recommend one primary agent/tool and at most one backup. Explain briefly why.>

**Confirmation**

Does this match what you want to ask?
```

## Routing Guidance

- Local code changes, tests, repository edits, and repeatable scripts: use a coding agent in the relevant workspace.
- Long-form research with current facts: use a research-capable agent with web access and cite sources.
- Large local files or media: use a runtime that can read those files directly.
- Browser actions behind login: use a browser-capable agent only after the user authorizes account access.
- External messages, publishing, payments, destructive edits, and API calls that can spend money require explicit user authorization.

## Anti-Patterns

- Answering the original question instead of clarifying it.
- Asking too many questions at once.
- Recommending a tool before understanding the task.
- Assuming private skills, private accounts, or private project history exist.
- Hiding unresolved assumptions in the refined prompt.
