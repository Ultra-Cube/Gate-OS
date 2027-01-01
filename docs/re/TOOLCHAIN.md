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

# Craft Anything — Toolchain Record

Verified during Gate-OS RE program Part A. Source pinned at clone time; update this file if the pin changes.

## Pin

- Repo: `https://github.com/storytold/craft-anything` (NOT vendored; lives only in the isolated container volume)
- Commit: `3e59a9c368d8767810b4a4a09764c924810aa45b` (cloned `--depth 50`, 2026-11-26)
- License: MIT OR Apache-2.0 — usable as a tool/dependency; **ArtCraft branding/trademarks are not reused in Gate-OS**

## Isolated environment

- Vehicle: Docker container `gateos-re` (`ubuntu:24.04`, named volume `gateos-re-data` → `/work`)
- No mount of the Gate-OS repo, `~/.ssh`, or cloud credentials
- Toolchain inside: `build-essential`, `git`, `curl`, `pkg-config`, `libssl-dev`, `ca-certificates`, Rust via rustup
- Rust: `rustc 1.100.0 (0ef1bc386 2026-11-09)` — satisfies the ≥1.97 requirement
- CLI build: `cargo install --path apps/craft-anything-cli` → `craft-anything-cli 0.6.1`
- Browser for web toolset: Playwright Chromium 159 at `/root/.cache/ms-playwright/`,
  registered via `settings-set engines.tools.chromium` → wrapper `/usr/local/bin/chromium-ca`
  (adds `--no-sandbox --disable-dev-shm-usage`; required because the container runs as root)
- Python venv at `/opt/pw` (playwright only — not used by craft-anything itself)

## What it is (verified against repo docs)

- Pure Rust, **early alpha**. Study → Build → Check → Ready per project.
- ~320 tools (300 engine), each a CLI subcommand AND an MCP tool (`craft-anything-cli mcp`).
- Project folder: `craft.json`, `capture/`, `app/`, `checks/`, `investigation.cany/` (evidence), `inbox/` (open questions).
- Modes: **Clean room** (default; refuses tools that read inside the target) vs **Deep** (`--deep`; all tools, Ghidra if installed). Clean room is a *policy*, NOT an OS sandbox — builder agent runs with user permissions.
- Desktop GUI needs extra libs (xkbcommon, wayland, gtk3 etc.); **CLI + MCP are sufficient headless** — we use those only.

## Builder backends (from docs/copilot.md, claude-code.md)

- **Claude Code**: supported first; runs user's own `claude`, user's sign-in.
- **GitHub Copilot CLI via ACP**: `copilot login` in own terminal; MCP-only tool allowlist enforced; session-only `--additional-mcp-config`; model picker supports `cli_model`/`cli_context`/`cli_thinking`.
- **Grok Build / Kimi Code CLI**: ACP, sign in separately; less verified.
- **API providers** (Anthropic/OpenAI/OpenRouter/xAI/local OpenAI-compatible): for questions/analysis in Settings → AI.
- ACP is public preview per GitHub; authenticated builds verified by maintainer, not by us yet.

## Status snapshot (docs/STATUS.md, last updated 2026-10-23/11-21 upstream)

- Works: desktop app, CLI, MCP; Study→Build→Check→Ready for websites/apps/games with Claude Code builder; website checks at 3 widths; game rebuilds (Unity/Unreal/Godot); Deep+Ghidra; opt-in generated images/3D (fal.ai key).
- Partial: other coding-agent builders (built, not all run live); app/game behavior checks; some engine tools tested only vs stand-ins.
- Releases: public alpha installers exist; we build from pinned source instead.

## Verified vs unverified (after known-answer tests — see tool-verification.md)

| Component | State |
| --- | --- |
| `cargo install` of CLI | **verified** — v0.6.1, clean release build |
| `doctor` | **verified** — `healthy: true`, MCP self-test OK (30 tools) |
| `commands` inventory | **verified** — 330 tools / 17 toolsets (tool-inventory.md) |
| Website study (example.com, clean room) | **verified** — title/links/lang correct; needs Chromium+libs+`--no-sandbox` wrapper |
| Native ELF analysis (fixture `return 42`) | **verified** — functions + disassembly match source |
| Squashfs reading | **gap** — unsupported format; use `unsquashfs`/`7z` fallback |
| MCP server mode | **verified** via doctor self-test; VS Code wiring pending approval |
| Builder backend (Copilot ACP / Claude / API) | **gap** — no agent CLI or key in container; `rebuild` blocked until sign-in (ADR-0001) |
| Optional engines (ghidra, jadx, adb, java…) | not installed; `engines-install` covers ghidra/jadx/adb |
| `capabilities` clean-room gating | **verified** — inside-reading tools correctly disabled |

## Known limitations / plan-around items

- Alpha: some tools tested only against stand-ins → known-answer test before trusting any tool in a decision.
- Does NOT build Linux ISOs — ISO pipeline is Gate-OS's own (live-build/Calamares/QEMU).
- Dependency installs run code → `--ignore-scripts` for npm, sandboxed container, never "always allow" outside it.
- Copilot ACP and non-Claude builders are less verified upstream.
