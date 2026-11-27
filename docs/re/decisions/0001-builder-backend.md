# ADR-0001: Craft Anything builder backend

Status: **provisional — pending user sign-in** (CHECKPOINT A item)
Date: 2026-11-27

## Context

Craft Anything's Build step needs a coding agent. Options per upstream docs
(`docs/copilot.md`, `docs/claude-code.md`, README §AI): Claude Code (own `claude`, own
sign-in), GitHub Copilot CLI via ACP (`copilot login`), Grok Build, Kimi Code CLI,
other ACP agents, or API-key backends for questions/analysis only.

## Decision (install-time check result)

Inside container `gateos-re`: `craft-anything-cli ai detect` finds **no agent CLI and no
API keys**. Neither `copilot` nor `claude` is installed in the container. The `copilot`
shim on the Windows host is a Windows binary and cannot serve ACP inside the Linux
container.

**Provisional choice:** GitHub Copilot CLI via ACP — matches the maintainer's installed
Copilot workflow and Craft Anything's documented, tested ACP path (CLI 1.0.105 verified
upstream with MCP-only tool allowlist).

## To activate (requires user action — authentication)

1. In `gateos-re`: install Copilot CLI (`npm i -g @github/copilot` or GitHub's installer),
   then `copilot login` (interactive — must be done by the maintainer).
2. `craft-anything-cli ai detect` → `ai add` → `ai builder`.
3. Fallback if Copilot sign-in is undesirable: Claude Code (`claude` install + login),
   or an API backend for questions only (Build remains unavailable).

## Consequences

- Study/Check/evidence tools work today without any backend (verified).
- `rebuild`, Build step, and agent-driven refinement are **blocked** until a backend is
  signed in. Part C studies (S1–S10) that only need Study/Check are not blocked.
- No API keys or credentials are committed anywhere; auth lives in the container only.
