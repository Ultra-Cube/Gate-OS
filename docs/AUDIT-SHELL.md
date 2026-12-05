# Gate Shell v2 — Phase S0 Audit (what the ISO actually runs)

**Date:** 2026-12-04 · **Branch:** `feat/gate-shell-v2-menus` · **Status:** audit complete; rendering still UNVERIFIED on ISO

## 1. The real shell stack (verified from repo, not assumptions)

| Layer | What exists today | Evidence |
|---|---|---|
| Base / distro | Ubuntu 24.04 LTS via live-build (`iso/`), ~1.8–1.95 GiB ISO | `iso/build.sh`, CI runs in `docs/AUDIT.md` |
| Session / compositor | **KDE Plasma (SDDM autologin, `sddm-session.sh`)** — Plasma 5.27 / Qt 5.15 per AUDIT.md; package list `iso/config/package-lists/desktop.list.chroot` | `iso/config/includes.chroot/etc/sddm.conf.d/`, `docs/AUDIT.md` |
| Planned vs actual | **ADR-0002 keeps Plasma as the current shell.** `ShellAdapter` is a generic callback interface; `dde_panel.py` is a compatibility placeholder, not a DDE panel binding. `install-dde.sh` now refuses unverified package sources without changing the host. | `docs/decisions/ADR-0002-i0-base-stack.md`, `docs/ui-ux/desktop-integration.md` |
| Gate Menu shell | **Plasma plasmoid `io.gateos.menu` + Look-and-Feel `io.gateos.lookandfeel`**, packaged into ISO by `iso/stage-gate-menu.sh` + hook `0110-gate-menu.chroot` | `shell/gate-menu/` |
| Menu view logic | Plasma-free QML module `shell/gate-menu/plasmoid/io.gateos.menu/contents/ui/gatemenu/` (QtQuick/Controls only): `GateMenu.qml`, `EnvironmentSidebar.qml`, `GroupView.qml`, `MenuTile.qml`, `ConfirmSheet.qml`, `ControlApiClient.qml`, `MenuStore.qml`, `L10n.js`, `Icons.js` | `shell/gate-menu/` |
| Data model | `schemas/menu.schema.json` (`gateos.menu.v1`), `schemas/menu-overrides.schema.json`, `schemas/ui-spec.schema.json`; **7 files** `menus/{business,design,development,everyday,gaming,media,security}/menu.json` | `schemas/`, `menus/` |
| Website simulator | `web/gate-menu/` (vanilla JS: `app.js`, `index.html`, `style.css`) consuming the same menu files | `web/gate-menu/` |
| Backend | `gateos_manager` Python (FastAPI `gateos-api.service`), orchestrator `switch_environment`, manifests `examples/environments/*.yaml` with `spec.menu.ref` | `gateos_manager/` |
| Tests | 91 schema tests + 11 simulator tests pass; state of QML unit tests: none found | `tests/test_menu_schema.py`, `tests/test_web_simulator.py` |

## 2. Verified vs unverified (claims vs reality)

- **Verified in CI:** ISO builds; BIOS+UEFI unattended boot to `GATEOS-CI-OK`; scripted install to virtual disk boots.
- **UNVERIFIED:** plasmoid actually renders/loads in plasmashell — probe (`gateos-gate-menu-probe.sh`) reported empty section in run 46515608649; commit `f033c81` adds a 240 s wait, **no passing run recorded since**. Gate Menu opening via Start/Super/swipe, RTL mirroring, tile actions, environment-switch confirmation UX — all unverified on ISO.
- **Placeholder:** environment container images (10 `:latest`, 1 `:1.0.0`, no digests); manifests unsigned; `GATEOS_REQUIRE_*` relaxed on live image.
- **Missing vs spec §2:** no tablet-mode detection, gestures, on-screen keyboard, gamepad nav; no per-env live providers (tiles render placeholders only — ADR-0003 decision 4: menu data is inert); no Kodi skin/bridge; no upstream-adapter layer (§5 U1–U7 not implemented); ISO ~1.8–1.95 GiB vs ≤1.5 GiB target.

## 3. Gap list vs PROMPT-2 spec (E0–E8)

| Spec item | Status today |
|---|---|
| `EnvRail` (7 envs + bottom block User/Files/Settings/Power) | Partial — `EnvironmentSidebar.qml` exists; bottom region exists; RTL flip unverified |
| `EnterButton` state machine (7 states §4) | `ConfirmSheet.qml` exists; full state machine + `dry_run` + failed/rollback unverified |
| Views: Pinned / All-apps / Widgets | `GroupView.qml` tiles only; no squircle AppGrid, WidgetCard, HeroBanner, PosterRow, StatStrip, ControlStrip as spec'd |
| Provider interface (5 states, opt-in, no polling when closed) | Not implemented — live tiles are placeholders |
| Per-env layouts (scene/console-home/terminal-screen/exec-board…) | `theme.template` enum exists in schema; rendering fidelity unverified |
| menu.json schema v1.1 (`header`, `enter`, `controlStrip`, `providers`, `pinnedToTaskbar`, `userOverrides`) | **Schema is v1** — lacks `header`/`enter`/`controlStrip`/`providers` blocks from spec §13 |
| `menu.env_tap_behavior = browse` | `sidebar.selectionBehavior` in schema; default browse per ADR-0003 §6 |
| Squircle icon pipeline | Not implemented (icons: `gateos:`/`theme:`/`app:` refs only) |
| Upstream-untouched adapters / manifest v2 / contract tests / ownership-scan CI | Not implemented |
| Kodi skin + bridge add-on, TV mode | Not implemented |
| Tablet/10-foot/accessibility | Not implemented |
| Screenshot matrix `docs/qa/screens/` | Not started |

## 4. Technology decision status (PROMPT-1 §3)

ADR-0003 (Proposed) already chose **option B-flavoured**: Plasma plasmoid + Look-and-Feel, with view logic isolated in a Plasma-free QML module so a later move to standalone Qt6/QML layer-shell (option A) only replaces the shim. PROMPT-1's leading hypothesis (custom Qt6/QML layer-shell on KWin) is therefore **not** the incumbent decision — but ADR-0003 is still `Proposed` and PROMPT-1 requires a time-boxed PoC comparison. **PoC plan:** keep plasmoid path as baseline (already packaged); PoC option A as a thin layer-shell QML host reusing the same `gatemenu/` module — ≤2 days each, judged on: full-screen overlay fidelity, tablet gestures feasibility, plasmoid API limits vs §2 requirements.

## 5. Blocking questions

1. Plasma version on the ISO: package list says Plasma 5.27/Qt 5.15 — should Gate Shell v2 target **Plasma 6 / Qt6** (rebuild base) or stay Qt5? This gates QML features and layer-shell options.
2. Scope for this branch: implement the **data model + common frame + web simulator parity first** (testable without ISO), deferring QML-on-ISO verification — acceptable?
3. Is there a reference to the "PROMPT 1 agent team / PROMPT 4 RE unit" tooling expected in-repo (`.github/agents/`, `.github/skills/` already exist), or should new agents/skills be authored as files?
