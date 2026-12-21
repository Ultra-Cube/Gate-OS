---
name: craft-anything-orchestration
description: Install, doctor, tool allowlists, MCP use, project-folder layout, modes, flags, and how to read evidence records for Craft Anything.
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

# craft-anything-orchestration

## When to use

Any Study/Check/rebuild job against a registered target.

## Setup

- Isolated env only (container/VM). Never on the maintainer's home or repo tree.
- `craft-anything-cli doctor` must be clean before first run; record output in `docs/re/TOOLCHAIN.md`.
- `craft-anything-cli commands` → save inventory to `docs/re/tool-inventory.md`. Do not guess tool names.

## Project layout

`craft.json`, `capture/`, `app/`, `checks/`, `investigation.cany/` (evidence), `inbox/` (open questions).

## Modes & flags

- `--clean-room` (default for Class C), `--deep` (Class A/B only — record per run in TARGET-REGISTER).
- `--rounds N` (default 5), `--continue-in <folder>`, `--project-folder <folder>`, `--existing edit`.
- Builder: Copilot CLI via ACP (`copilot login`), Claude Code, or ACP agents. Record choice in ADR.
- Page large results with `core_evidence_browse`; never dump unbounded output.

## Pitfalls

Alpha software: verify each tool you depend on with a known-answer test first. Keep fallbacks (`unsquashfs`, `7z`, `qemu`, `openQA`, Playwright, image-diff).
