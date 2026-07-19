# From Public Template To Private Workspace

The public Agent Cockpit repository is a sanitized skeleton. It gives you methods, task profiles, safe examples, and an init script. It does not contain the private context that makes an agent effective for a real person or team.

This guide explains how to turn the public template into your own private cockpit.

## 1. Initialize A Private Workspace

Run the init script from the public repository:

```bash
bash scripts/init-cockpit.sh ~/my-agent-cockpit
```

The script copies methods, profiles, adapters, examples, and starter private files into the target directory. It does not overwrite existing files.

## 2. Write Your User Profile

Start from `user-profile.md`.

Write only durable collaboration rules:

- what kind of work you usually ask agents to do,
- how you want answers structured,
- what counts as enough verification,
- which actions require explicit permission,
- what must never enter a public repository.

Do not paste raw chat logs, credentials, private contact details, customer data, or company secrets. For a guided process, read `method/user-profile-quickstart.md`.

## 3. Fill The Project State

Edit `project-state.md` as the current map of the workspace. Keep it short and current:

- what this workspace is for,
- which components exist,
- where task folders and knowledge bases live,
- what is active, paused, or intentionally out of scope.

Use it as a map, not a diary. History belongs in task folders, journals, and decision records.

## 4. Create Real Task Folders

Use the examples in `tasks/` as patterns. A useful task folder usually has:

- `facts.md`: raw user request, confirmed facts, source notes, open questions;
- `brief.md`: goal, scope, acceptance criteria, and deliverable shape;
- `ledger.md`: OPEN / CLOSED / BLOCKED status and completion gates;
- `deliverable.md`: final output outside the chat.

Keep task folders boring and explicit. Their job is to make agent work recoverable.

## 5. Set Up Knowledge Bases

Start with one personal knowledge base:

```bash
mkdir -p kbs
cp -R method/kb-scaffold kbs/personal-kb
mv kbs/personal-kb/gitignore.template kbs/personal-kb/.gitignore
```

Then edit:

- `kbs/personal-kb/INDEX.md`
- `kbs/personal-kb/SCHEMA.md`
- `kbs/personal-kb/tags-vocabulary.md`

Only move stable reusable knowledge into the knowledge base. Keep raw process history in task folders.

## 6. Add Registries

Use `repo-config/` to track local structure:

- `kb-registry.example.md` for knowledge bases and write policies;
- `projects-registry.example.md` for projects known to the workspace.

Rename the examples when you are ready to use them for real.

## 7. Add Journals And Decision Records

Use `journal/` for lightweight daily memory and `decision-records/` for important choices. Do not overload the user profile with history.

A good rule:

- user profile stores durable preferences;
- project state stores current map;
- task folders store process;
- knowledge bases store reusable knowledge;
- decision records store why important choices were made.

## 8. Connect Agent Runtimes

Use the files in `adapters/` to connect your preferred clients, such as Codex, Claude Code, Gemini, or Kimi Code.

Keep runtime-specific private bootstrap files out of the public repository if they contain local paths, internal project names, or account details.

## 9. Add Private Tools Carefully

Private tools can make the cockpit much more powerful, but they also create risk. Keep these rules:

- credentials live in environment variables or a password manager, not in Markdown;
- external API calls require explicit user permission when they can spend money, publish data, or contact external systems;
- destructive commands should have a review gate;
- scripts should be small, documented, and easy to disable.

## 10. Keep Public And Private Layers Separate

The public repository should remain a clean template. Your private workspace may contain real context, but that context should not flow back into public files.

Before publishing changes, run a sanitization pass:

- no private user profile;
- no real task history;
- no customer or company data;
- no credentials;
- no local absolute paths;
- no private knowledge base content.

## Minimal Migration Checklist

- [ ] Run `scripts/init-cockpit.sh`.
- [ ] Edit `user-profile.md`.
- [ ] Edit `project-state.md`.
- [ ] Run one example task as a real task.
- [ ] Create one personal knowledge base.
- [ ] Add registries only after they are useful.
- [ ] Keep private data out of public commits.
