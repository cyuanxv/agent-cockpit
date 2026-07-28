# Changelog

All notable changes to Agent Cockpit are documented here.

## [Unreleased]

## [0.2.0] - 2026-07-28

### Added

- MIT license and an explicit public/private repository boundary.
- Dynamic task-profile loading from a base profile and selected Markdown sources.
- Four-level clarification policy with separate authorization gates.
- Public `clarify-question` 2.2 Skill and runtime routing for Codex, Claude Code,
  Gemini, Kimi, and generic runtimes.
- Non-overwriting initializer with active configuration, optional Skill
  installation, conflict reporting, and dry-run support.
- Dependency-free repository checks and Ubuntu/macOS CI.
- Security, contribution, migration, release, and first-run feedback documents.

### Changed

- Public export now uses an explicit source manifest and produces deterministic
  file hashes plus hard and soft sensitive-content results.
- The repository-local Worktree script is explicitly frozen as an experimental
  v0.1 example. An installable CLI is planned for v0.3.0.

### Security

- Profiles and memories cannot grant authorization for publication, deletion,
  payment, permission changes, or external messages.
- Existing files are never overwritten by the initializer.

## [0.1.0-public-preview] - 2026-07-01

- Initial sanitized public methodology preview.

[Unreleased]: https://github.com/cyuanxv/agent-cockpit/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/cyuanxv/agent-cockpit/compare/v0.1.0-public-preview...v0.2.0
[0.1.0-public-preview]: https://github.com/cyuanxv/agent-cockpit/releases/tag/v0.1.0-public-preview
