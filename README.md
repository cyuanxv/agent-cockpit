# agent-cockpit

> 🚧 **开源版建设中（Work in progress）。** 名字先占位，脱敏后的公开版本内容陆续放出。

## What is agent-cockpit

**agent-cockpit** is an open, model-agnostic, markdown-first **personal engineering operating system / control plane for AI agents**.

It turns research, proposals, demos, and tooling into workflows that are **verifiable, gated by completion criteria, self-evolving, and not locked to any vendor**.

Core ideas:
- **Facts vs control plane** — raw instructions are stored as facts, compiled before execution, always traceable back to the original request.
- **Completion-criteria ledger** — "looks done" isn't done; only passing pre-defined gates with logged evidence counts.
- **Three-layer memory** — Karpathy LLM Wiki (organization) + OKF (portable format) + L0/L1/L2 (loading).
- **Cross-runtime** — one canonical skill body, pointer per client; switch Claude Code / Codex / Gemini / Kimi by swapping the shell, never rewriting.
- **Self-evolving skills** — train reusable skills like models: score, blind-judge, test, keep only measurable gains (ratchet).

## Status

Design phase. Public methodology + tool scaffold will land here after desensitization.

## License

TBD (will be an OSI-approved license at open-source release).
