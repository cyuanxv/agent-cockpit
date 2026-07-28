# Contributing

Contributions are welcome through GitHub pull requests.

## Before Opening A Pull Request

1. Keep the change public and generic. Do not include private profiles, task
   history, customer data, credentials, local absolute paths, or internal names.
2. Preserve authorization boundaries. Profile and memory context must never
   silently lower publication, deletion, payment, permission, or external-write
   gates.
3. Keep English and Chinese entry documents aligned when behavior changes.
4. Add focused tests for scripts or policy behavior.
5. Run:

```bash
python3 scripts/check_repository.py
python3 -m unittest \
  scripts.tests.test_check_repository \
  scripts.tests.test_init_cockpit \
  skills.manage-task-workspaces.tests.test_task_workspace
find scripts skills -type f -name '*.sh' -exec bash -n {} +
```

## Pull Request Scope

Keep pull requests small enough to review. Explain the behavior change,
verification performed, and any known boundary that remains unverified.

Do not use generated public candidates to delete repository-owned files such as
`LICENSE`, `CHANGELOG.md`, `SECURITY.md`, `CONTRIBUTING.md`, `.github/`, or
release documents.

## Language

English is the default GitHub-facing language. Add a real `.zh.md` translation
for core onboarding or safety documents when possible. Do not create duplicate
files that claim to be translations but contain unchanged text.
