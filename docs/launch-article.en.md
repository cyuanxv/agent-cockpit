# Why Agent Cockpit Exists

When people begin using coding and research agents heavily, the first instinct is often to improve prompts. Prompts matter, but repeated agent work usually fails for a different reason: the work has no durable structure.

Agent Cockpit is a lightweight, Markdown-first control plane for that structure. It is not an agent runtime and does not replace Codex, Claude Code, Gemini CLI, Kimi Code, or similar tools. Those runtimes execute. Cockpit keeps the work scoped, evidence-backed, resumable, reviewable, and reusable.

## The Problem

Simple Q&A does not need a cockpit. But research, planning, demos, scripts, and handoff documents create recurring failure modes:

- The original request drifts after several rounds.
- Conclusions become separated from facts, sources, assumptions, and counter-evidence.
- A task pauses halfway and the next session does not know where to resume.
- Work appears complete, but no completion gate exists.
- Risky actions such as publishing, deleting data, or batch commits rely on memory instead of explicit authorization.
- Useful lessons stay buried in chat history.

This is not only a model-quality problem. It is a work-governance problem.

## The Cockpit Pattern

Agent Cockpit separates agent work into stable pieces:

- `facts`: source material, raw user requests, and hard constraints.
- `brief`: scope, goal, and completion criteria.
- `ledger`: current state, closed items, blockers, and next steps.
- `deliverable`: the final output outside the chat.
- `profiles`: templates for recurring task types such as research, proposals, demos, toolmaking, and handoff.
- `skills`: reusable local procedures.
- `completion gates`: explicit checks before risky actions and task closure.

These files are not paperwork for its own sake. They give agent work traceability and recovery points.

## More Than Prompt Templates

Prompt templates help with what to ask in one turn. Agent Cockpit focuses on how a task survives multiple sessions, multiple runtimes, interruptions, reviews, and long-term accumulation.

It does not choose your model for you. It gives you a workspace where you can see:

- what the task is;
- which facts are confirmed;
- which assumptions remain;
- which actions require approval;
- what “done” means;
- what should be reused next time.

## Private Workspace, Public Skeleton

A useful personal agent workspace inevitably contains private preferences, project context, task history, knowledge bases, local paths, account boundaries, and business details. The more useful it becomes, the less publishable it is.

Agent Cockpit therefore separates two layers:

- private workspace: the real production environment;
- public skeleton: a sanitized template others can use to build their own workspace.

The public repository does not pretend to contain the full power of a private workspace. Its value is to publish the reusable method, templates, examples, and setup path.

## Who It Is For

Agent Cockpit is for advanced individual users and small teams who already use agents frequently and need evidence, task state, safety gates, reusable knowledge, and cross-runtime consistency.

It is not for occasional chat, and it is not a turnkey automation platform. It will not make a model magically smarter. It helps make the work more governable.

## Start Small

The smallest useful version is simple:

1. Fork or copy the repository into a private workspace.
2. Run:

```bash
bash scripts/init-cockpit.sh ~/my-agent-cockpit
```

3. Create a private user profile with `method/user-profile-quickstart.md`.
4. Pick one task profile, such as `profiles/research.md` or `profiles/handoff.md`.
5. Create `facts.md`, `brief.md`, `ledger.md`, and `deliverable.md` for one real task.
6. Close the task with `method/completion-gates.md`.

Run one real task first. Add knowledge bases, registries, more profiles, and custom skills later.

## Objective Positioning

Agent Cockpit's value is not one technical trick. It is the combination of task structure, completion gates, durable memory, safety boundaries, cross-runtime adapters, sanitized export, and safe examples.

For one task, it may feel heavy. Across a hundred tasks, it reduces drift, rework, lost context, and unreviewable outcomes.
