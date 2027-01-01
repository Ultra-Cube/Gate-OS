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

# Gate Shell v2 — Phase S0 Audit (what the ISO actually runs)

**Updated:** 2026-12-06 · **Branch:** `feat/gate-shell-v2-menus` · **Status:** stack audit complete; ISO run 100 boot/install pass, but Gate Menu did not open from its shortcut

## 1. The real shell stack (verified from repo, not assumptions)

| Layer | What exists today | Evidence |
|---|---|---|
| Base / distro | Ubuntu 24.04 LTS via live-build (`iso/`), ~1.8–1.95 GiB ISO | `iso/build.sh`, CI runs in `docs/AUDIT.md` |
| Session / compositor | **KDE Plasma (SDDM autologin, `sddm-session.sh`)** — Plasma 5.27 / Qt 5.15 per AUDIT.md; package list `iso/config/package-lists/desktop.list.chroot` | `iso/config/includes.chroot/etc/sddm.conf.d/`, `docs/AUDIT.md` |
| Planned vs actual | **ADR-0002 keeps Plasma as the current shell.** `ShellAdapter` now names callback-only Plasma/DDE binding points; there is still no verified DDE panel plugin or Noble session package set. `install-dde.sh` refuses unverified package sources without changing the host. | `docs/decisions/ADR-0002-i0-base-stack.md`, `docs/ui-ux/desktop-integration.md` |
| Gate Menu shell | **Plasma plasmoid `io.gateos.menu` + Look-and-Feel `io.gateos.lookandfeel`**, packaged into ISO by `iso/stage-gate-menu.sh` + hook `0110-gate-menu.chroot` | `shell/gate-menu/` |
| Menu view logic | Plasma-free QML module `shell/gate-menu/plasmoid/io.gateos.menu/contents/ui/gatemenu/` (QtQuick/Controls only): `GateMenu.qml`, `EnvironmentSidebar.qml`, `GroupView.qml`, `MenuTile.qml`, `ConfirmSheet.qml`, `ControlApiClient.qml`, `MenuStore.qml`, `L10n.js`, `Icons.js` | `shell/gate-menu/` |
| Data model | `schemas/menu.schema.json` (`gateos.menu.v1`), `schemas/menu-overrides.schema.json`, `schemas/ui-spec.schema.json`; **7 files** `menus/{business,design,development,everyday,gaming,media,security}/menu.json` | `schemas/`, `menus/` |
| Website simulator | `web/gate-menu/` (vanilla JS: `app.js`, `index.html`, `style.css`) consuming the same menu files | `web/gate-menu/` |
| Backend | `gateos_manager` Python (FastAPI `gateos-api.service`), orchestrator `switch_environment`, manifests `examples/environments/*.yaml` with `spec.menu.ref` | `gateos_manager/` |
| Tests | Current full suite: 917 passed, 9 skipped on Windows; QML coverage is static because target Qt tools are unavailable locally | `uv run --frozen --extra dev pytest -q`, `tests/test_gate_menu_qml_static.py` |

## 2. Verified vs unverified (claims vs reality)

- **Verified in CI (run 100):** ISO build/checksum, squashfs budget, SBOM, ownership scan, BIOS+UEFI unattended boot markers, and scripted install to virtual disk on both firmware paths. The boot probe reported zero QML errors before menu interaction.
- **Partially verified in CI:** the Gate Menu probe found the plasmoid installed and in-panel, with seven menus available. The screenshot jobs show the wallpaper and panel, but Meta+Alt+G did not open the menu; the inspected UEFI desktop contains only the default Kickoff icon. Menu rendering, tile actions, RTL, environment-switch confirmation, and rollback remain unverified on the ISO.
- **Placeholder / safety posture:** environment container images are still placeholders or mutable tags (11 image references, no digests in the seven manifests). Signature enforcement and digest enforcement are relaxed in the live image; signed manifest files in the repository do not change that runtime limitation.
- **Missing vs spec §2:** source code now supports tile long-press edit and an upward swipe on the 48 dp launcher button; these touch paths have not been exercised on the ISO/device, and the system-wide bottom-edge gesture is not implemented. Tablet-mode detection, auto-rotation, on-screen keyboard, gamepad navigation, and the complete accessibility matrix remain open. The provider runtime, Kodi skin/bridge, and upstream adapters now exist in code, but live external-service behavior and end-to-end ISO validation remain open. ISO size remains above the ≤1.5 GiB target.

### Latest completed real-ISO evidence (CI run 100, commit `6dc91a8`)

- ISO build, checksum, squashfs budget, SBOM, ownership scan, BIOS/UEFI boot,
  and BIOS/UEFI scripted disk-install proofs all passed. The Gate Menu probe
  reported the applet installed, `plasmashell` running, the applet in-panel,
  seven menus, and `qml-errors 0` before opening the menu.
- Both screenshot jobs failed their evidence gate (exit 21). The UEFI desktop
  artifact shows the wallpaper and panel, but only the default Kickoff icon.
  Meta+Alt+G did not open the overlay through 36 probes (0.22% pixel change
  from cursor movement). This run does **not** prove menu rendering or
  environment browsing.
- Serial logs from the menu-loading point exposed optional values assigned to
  QML bool/string properties and binding-loop warnings. The local QML bindings
  and self-shadowed provider-runtime ID have fixes. The QML applet now declares
  `Plasmoid.globalShortcut: "Meta+Alt+G"` at load time as well as receiving
  the panel-seed assignment. Run 101 must verify that it opens the overlay;
  Gate Menu rendering remains unverified.
- Passing scripted install proofs do not verify the graphical Calamares path
  or real hardware.

Evidence: [ISO run 100](https://github.com/Ultra-Cube/Gate-OS/actions/runs/47615362407).

## 3. Gap list vs PROMPT-2 spec (E0–E8)

| Spec item | Status today |
|---|---|
| `EnvRail` (7 envs + bottom block User/Files/Settings/Power) | Partial — `EnvironmentSidebar.qml` exists; bottom region exists; RTL flip unverified |
| `EnterButton` state machine (7 states §4) | Implemented in QML/API and unit-tested; visible states, confirm UX, and rollback remain unverified on ISO |
| Views: Pinned / All-apps / Widgets | Shared sections, search, control strip, edit sheet, and per-env menu data exist; full scene, console, project shelf, and controller layouts remain partial/unverified |
| Provider interface (5 states, opt-in, no polling when closed) | Runtime, consent, cache, and built-in adapters exist; external Odoo behavior and ISO rendering remain unverified |
| Per-env layouts (scene/console-home/terminal-screen/exec-board…) | `theme.template` and per-env menu data exist; several templates still share the common section renderer |
| menu.json schema v1.1 (`header`, `enter`, `controlStrip`, `providers`, `pinnedToTaskbar`, `userOverrides`) | Implemented and used by seven menu documents; latest ISO probe found a null-header runtime error, now guarded in the worktree pending a rebuilt ISO |
| `menu.env_tap_behavior = browse` | `sidebar.selectionBehavior` in schema; default browse per ADR-0003 §6 |
| Squircle icon pipeline | Implemented with per-environment tints and license records; ISO visual validation remains open |
| Upstream-untouched adapters / manifest v2 / contract tests / ownership-scan CI | Implemented in code and CI; live upstream contract validation remains open |
| Kodi skin + bridge add-on, TV mode | Kodi skin and JSON-RPC bridge exist; actual shell-host launch and session credentials remain unverified |
| Tablet/10-foot/accessibility | Not implemented |
| Screenshot matrix `docs/qa/screens/` | Partial CI capture path exists; run 99 proved the panel click hit empty space. A post-readiness shortcut trigger awaits a new ISO run; full theme/locale/device/state matrix remains open |

## 4. Technology decision status (PROMPT-1 §3)

ADR-0003 (Proposed) already chose **option B-flavoured**: Plasma plasmoid + Look-and-Feel, with view logic isolated in a Plasma-free QML module so a later move to standalone Qt6/QML layer-shell (option A) only replaces the shim. PROMPT-1's leading hypothesis (custom Qt6/QML layer-shell on KWin) is therefore **not** the incumbent decision — but ADR-0003 is still `Proposed` and PROMPT-1 requires a time-boxed PoC comparison. **PoC plan:** keep plasmoid path as baseline (already packaged); PoC option A as a thin layer-shell QML host reusing the same `gatemenu/` module — ≤2 days each, judged on: full-screen overlay fidelity, tablet gestures feasibility, plasmoid API limits vs §2 requirements.

## 5. Open decisions and evidence gates

1. Keep the supported ISO base on Plasma 5.27 / Qt 5.15, or approve a separate Plasma 6 / Qt6 proof of concept. The current worktree does not change the base.
2. Complete the time-boxed standalone layer-shell comparison and record its runtime evidence before changing the ADR-0003 decision.
3. The repository already contains agent and skill files; the commit workflow is documented in `.github/skills/git-commit/SKILL.md`.
