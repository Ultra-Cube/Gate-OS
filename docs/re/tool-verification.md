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

# Known-Answer Verification — Craft Anything CLI v0.6.1

Each tool we depend on was tested against a target whose correct answer we know independently.
Run inside container `gateos-re` on 2026-11-26/27. Raw evidence JSON stays in the container
project folders (`/work/verify-*.cany`); summaries below.

## T-VERIFY-1 — Website study (Class A, clean room): `https://example.com` — PASS*

- `web-site-open https://example.com` (clean-room default, `--allow-run`):
  returned title **"Example Domain"**, url `https://example.com/`, lang `en`,
  viewport 1440×900, `links: 1`, `forms: 0`, `ready: complete`, `signed_in: false`.
  Matches the known content of example.com. Evidence `ev_1e7b9266…`, confidence `observed`.
- `web-page-screenshot-take --launch`: returned a PNG (about:blank in a fresh session —
  per-invocation sessions do not keep the opened page; use one session or CDP endpoint
  for multi-step captures).
- Setup required (all recorded in TOOLCHAIN.md): Playwright Chromium + system libs +
  `--no-sandbox` wrapper (container runs as root). Without it `web-site-open` fails with
  `engine_missing`.
- *Caveat: single-page open verified; multi-page capture/walkthrough not yet exercised.*

## T-VERIFY-2 — Native binary analysis (Class B fixture): PASS

- Fixture: `/work/fixtures/answer`, compiled from `int main(){return 42;}` (gcc, ELF x86-64).
- `core-target-open --deep`: kind `elf`, sha256 recorded, target_id issued. Correct.
- `native-functions-list --deep`: 9 functions found incl. `main`; coverage `complete (9/9)`;
  limitations honestly disclosed (indirect jumps, static-only).
- `native-function-disassemble --function main`: shows `mov eax, 0x2a` (=42) + `ret`.
  Matches source exactly. Evidence records carry confidence/coverage/limitations fields.

## T-VERIFY-3 — Squashfs fixture (Class B): EXPECTED-FAIL → tool gap recorded

- Fixture: `mksquashfs` image with `etc/motd`, `usr/bin/hello`.
- `core-packed-files-list`: `not_supported` — squashfs is not a recognized packed format.
- `core-archive-show`: treats it as opaque `binary`, 1 entry, sha256 correct; limitation
  `no_disk_images` disclosed.
- `core-target-open`: kind `unknown`.
- **Conclusion: Craft Anything does NOT read squashfs.** ISO/squashfs forensics must use
  standard tools (`unsquashfs`, `7z`, `xorriso`) — this is the documented fallback.
  Relevant to `iso-forensics` skill and S3 studies.

## Additional checks

- `doctor`: `healthy: true`; `mcp:self-test` OK (protocol 2025-06-18, 30 MCP tools listed);
  `engine:objdump` OK; `engine:chromium` OK after registration.
- `capabilities`: per-tool availability under clean-room captured to
  `docs/re/evidence/capabilities.json` — clean room disables all inside-reading tools
  (verified: `core_target_open`, archive tools, js/native deep readers all `available:false`).

## Unverified / gaps

| Area | State |
| --- | --- |
| Website multi-page capture, walkthrough, pixels-compare | not exercised yet |
| Builder backends (Claude Code / Copilot ACP / API) | **no agent CLI or API key in container** — `ai detect` finds none; Study/Check work without it, Build/rebuild does not |
| Ghidra, JADX, Apktool, adb, Frida, ILSpy, tshark, binwalk | not installed (installable via `engines-install` for ghidra/jadx/adb; others manual) |
| `rebuild` end-to-end | blocked on builder backend (above) |
| MCP server as VS Code client | template written; live wiring test pending CHECKPOINT A approval |
