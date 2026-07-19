# Why Agent Cockpit

Agent Cockpit is not an agent runtime. It does not call models, control browsers, provide cloud sandboxes, or execute tools. Those jobs belong to runtimes such as Codex, Claude Code, Gemini CLI, or Kimi Code.

Agent Cockpit solves a different problem: once you use agents heavily, the work stops being casual chat and becomes a task system that needs governance.

## The Problem Is Work Drift

Simple Q&A does not need a cockpit. But research, planning, demos, scripts, and handoff documents create recurring problems:

- The original request gets rewritten and forgotten.
- Conclusions are separated from facts, sources, assumptions, and counter-evidence.
- A task pauses halfway and the next session does not know where to resume.
- Work looks done, but there is no completion gate.
- Risky actions depend on memory instead of explicit authorization.
- Useful lessons stay buried in chat history.

Agent Cockpit makes that hidden structure explicit.

## Why facts / brief / ledger / deliverable

- `facts` preserves source material and raw user requests.
- `brief` turns intent into scope and completion criteria.
- `ledger` tracks status, blockers, gates, and next steps.
- `deliverable` stores the final result outside the chat.

These files are not paperwork. They give agent work traceability.

## Private Workspace vs Public Skeleton

A useful personal agent workspace inevitably contains preferences, project context, historical tasks, knowledge bases, local paths, account boundaries, and private tools. The more useful it becomes, the less publishable it is.

Agent Cockpit separates two layers:

- private workspace: the real production environment;
- public skeleton: the sanitized template that helps others build their own private workspace.

The public repository should not pretend to have the power of the private one. Its job is to help users create their own.

## Knowledge Base Is Not Chat Dumping

Long-term memory is not a pile of chat logs. Chat logs are noisy and hard to reuse.

Agent Cockpit separates:

- task folders for process history;
- knowledge bases for stable reusable knowledge;
- user profiles for collaboration preferences and safety boundaries.

Agents then read only the relevant subset instead of drowning in history.

## Who It Is For

Agent Cockpit is for people who already use coding or research agents frequently, especially those who need evidence, recovery, task state, safety gates, reusable knowledge, and multiple runtimes.

It is not for occasional chat, and it is not a turnkey automation platform.

## Objective Positioning

Agent Cockpit is a personal agent workspace template. Its value is not one technical trick, but the combination of task profiles, completion gates, durable memory, safety boundaries, sanitized export, and safe examples.

For one task, it may feel heavy.
Across a hundred tasks, it reduces drift, rework, and lost context.
