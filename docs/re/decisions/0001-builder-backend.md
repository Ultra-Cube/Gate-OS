<!--
╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║   ██████╗  █████╗ ████████╗███████╗     ██████╗ ███████╗                 ║
║  ██╔════╝ ██╔══██╗╚══██╔══╝██╔════╝    ██╔═══██╗██╔════╝                 ║
║  ██║  ███╗███████║   ██║   █████╗      ██║   ██║███████╗                 ║
║  ██║   ██║██╔══██║   ██║   ██╔══╝      ██║   ██║╚════██║                 ║
║  ╚██████╔╝██║  ██║   ██║   ███████╗    ╚██████╔╝███████║                 ║
║   ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝     ╚═════╝ ╚══════╝                 ║
║                                                                          ║
║ Project   : Gate OS — Modular Operating System                           ║
║ Developer : Ultra Cube Tech — ucubetech.com                              ║
║ Team      : Ultra Zone Team — ultra-zone.ucubetech.com                   ║
║ GitHub Org: github.com/Ultra-Cube                                        ║
║ Repository: github.com/Ultra-Cube/Gate-OS                                ║
║ Copyright : (c) Ultra Cube Tech — All rights reserved                    ║
║ [UCUBETECH-COPYRIGHT]                                                    ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝
-->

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

**Status update 2026-11-27:** Node.js v22.14.0 + `@github/copilot` **1.0.116 are now
installed inside `gateos-re`** (`/usr/local/bin/copilot`), and
`craft-anything-cli ai detect` reports `GitHub Copilot | Found GitHub Copilot at
/usr/local/bin/copilot`. Only the interactive sign-in remains.

1. In `gateos-re`: run `copilot login` and complete GitHub's device-flow sign-in
   (maintainer action — prints a code + URL).
2. `craft-anything-cli ai detect` → `ai add` → `ai builder` (or it is picked
automatically once detected).
3. Fallbacks if Copilot sign-in is undesirable:
   - **Gemini (Google AI Studio)** — free key from aistudio.google.com/apikey; API
     backend, covers questions/analysis; Build support per upstream is weaker than ACP.
   - **Kimi K3.1 Pro via OpenRouter** — `sk-or-…` key.
   - **Claude Code** — install + own sign-in (not installed in container).

## Consequences

- Study/Check/evidence tools work today without any backend (verified).
- `rebuild`, Build step, and agent-driven refinement are **blocked** until a backend is
  signed in. Part C studies (S1–S10) that only need Study/Check are not blocked.
- No API keys or credentials are committed anywhere; auth lives in the container only.
