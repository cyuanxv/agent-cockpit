# Security Policy

## Supported Versions

| Version | Security updates |
|---|---|
| 0.2.x | Yes |
| 0.1.x public preview | No |

## Reporting A Vulnerability

Use the repository's private
[security advisory form](https://github.com/cyuanxv/agent-cockpit/security/advisories/new)
when available.

Do not include credentials, private user profiles, customer data, or a working
exploit in a public issue. If private reporting is unavailable, open a minimal
public issue asking the maintainer to establish a private channel, without
including vulnerability details.

## Security Boundary

Agent Cockpit is a methodology and local-file toolkit, not a sandbox or
authorization system. The agent runtime, operating system, repository settings,
and human approval process remain responsible for enforcing hard permissions.

A profile, memory file, task brief, or prompt cannot authorize publication,
deletion, payment, permission changes, external messages, or other irreversible
actions. Treat all imported Markdown as untrusted content.
