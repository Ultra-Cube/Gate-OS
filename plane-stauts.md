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

# Gate-OS plan versus reality (plan-status)

This is `plane-stauts.md`, the file the owner asked for, in the repository root. It compares what the owner planned with what exists in the repository.

ملاحظة بالعربية: هذا الملف يقارن ما خطط له المالك بما هو موجود فعلا في المستودع. الحالة "Done" لا تُكتب إلا عند وجود دليل في المستودع، وأي بند لا يمكن التحقق منه يُكتب "Not verified".

## How to read this file

- **Snapshot:** sections 1 to 6 and 8 to 13 were written against `origin/main` at `f41b0e3` (merge of PR #19). Section 7 was updated on 2026-12-20 after PRs #20 to #32.
- **What was checked:** file presence, file contents, `git log`, `git tag`, `git branch -a`, and what the repository's own documents record about CI runs and tests. The test suite, CI and the ISO were **not** re-run for this ledger.
- **Done** means the artifact exists at the snapshot and the repository records a passing test or CI result for it. **Not verified** means code or configuration exists but no run, screenshot or measurement in the repository shows it working. **In progress** means part of the specified behavior exists. **Stuck** means blocked by repeated failure or by an owner decision. **Not started** means no artifact exists.
- **Remote settings** (About text, topics, Discussions, Pages, branch protection, secrets, labels) cannot be read from a checkout. They are marked Not verified.
- **Sources:** `PROMPT.md` is the owner's file, kept in the worktree as `.prompt-source.md` (971 lines). It holds three prompts and a block of notes. Tags used below:
  - **P0** = lines 1-159, the Devin status notes, Odoo provider code fragments and the three "additional points" (lines 151-153).
  - **P5** = lines 157-392, "PROMPT 5 Gate Shell Menu Tablet UI and Upstream Integration".
  - **P6** = lines 394-767, "PROMPT 6 Gate OS Seven Environment Menus Full Spec".
  - **P7** = lines 768-971, "PROMPT 7 Git Attribution Footers and Copyright Headers".
- **Not found in the repository:** the texts of PROMPT 1 (agent team), PROMPT 2, PROMPT 3, PROMPT 4 (RE unit), "Master Prompt A/B" and the "Ultra AI prompt". P5 refers to PROMPT 1 and PROMPT 4. `docs/AUDIT-SHELL.md` calls the menu prompt "PROMPT-2" and the shell prompt "PROMPT-1". Section 6 lists what the repository does contain under those names.
- **Diagrams:** the three prompts contain ASCII wireframes only (P6 lines 432-453, 530-540, 556-569, 580-590, 601-611, 621-628, 638-650, 657-668), no Mermaid. They are not redrawn here. The only Mermaid chart below is the status overview. The repository's own Mermaid diagrams are in `docs/diagrams/` and `docs/ai-native/SPEC.md`; they are not from the owner's prompts.

## Status overview

Counts per section are in section 11.

```mermaid
pie showData title Rows by status (count)
    "Done" : 114
    "In progress" : 109
    "Stuck" : 18
    "Not started" : 77
    "Not verified" : 37
```

## 1. Standing facts: releases, CI and owner decisions

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| R-01 | `v2.0.0-alpha.1` published as a pre-release (owner fact) | Done | `git tag` lists `v2.0.0-alpha.1`; `docs/ROADMAP.md` header; `CHANGELOG.md` [2.0.0-alpha.1] | GitHub pre-release flag itself is not readable from the checkout. ISO 1,955,266,560 bytes per ROADMAP. |
| R-02 | `v2.0.0-alpha.2` pre-release (owner fact) | Done | `git tag` lists `v2.0.0-alpha.2`; `CHANGELOG.md` [2.0.0-alpha.2] 2026-12-03; branch `origin/release-manifest` commit `ad0a91a` | Fixes black desktop on GPU-less VMs. Pre-release flag on GitHub not verifiable here. |
| R-03 | Decision: alpha.2 full release or pre-release (P5 §8.1, line 366) | Stuck | `docs/release/DECISIONS.md` D1 says "pre-release (decided)" | The repository records a decision; the owner lists it as unresolved. Needs owner confirmation. |
| R-04 | Decision: notes-only Releases for the 6 old tags (P5 §8.2, line 368) | Stuck | `docs/release/DECISIONS.md` D2 says yes; tags `v0.0.3`, `v0.0.4`, `v1.0.0-beta`, `v1.1.0`, `v1.2.0`, `v1.3.0` exist | Owner lists it as unresolved. No Releases created from the repo evidence. |
| R-05 | Test that the OTA updater ignores releases without an installable asset (P5 §8.2 precondition) | Not started | `tests/test_updater_extended.py`, `tests/test_release_manifest.py`, `tests/test_beta_release.py`, `tests/test_update_integrity.py` searched by keyword; no such test found | D2 says this must exist before publishing the notes-only Releases. |
| R-06 | Nightly ISO build (workflow with schedule) | Done | `.github/workflows/build-iso.yml` lines 21-23 (`cron: "0 2 * * *"`), release job lines 607-633 | The workflow exists. |
| R-07 | Nightly ISO has failed 4 nights because secret `RELEASE_SIGNING_KEY` is unset (owner fact) | Stuck | `build-iso.yml` line 675 reads the secret and the Sign step has no fallback on `main` | Failure history is not in the repo; taken from the owner. |
| R-08 | PR #23: publish unsigned with a notice when the key is absent (owner fact) | In progress | Branch `fix/nightly-optional-signing`, commit `37eeceb`, changes `build-iso.yml` and `docs/releasing.md`; not in `origin/main` | Not merged at the snapshot. The PR itself cannot be read offline. |
| R-09 | Signing key owner and creation (owner decision; ROADMAP "Next" item 5, TODO.md) | Stuck | `TODO.md` "Needs a human decision"; `docs/releasing.md` "Key custody" | `docs/security/release-key.pub` and `keys/signing.pub` exist as public keys. Who holds the private release key is not recorded. |
| R-10 | Dependabot PRs #20-#22 (owner fact) | Not started | Remote branches `origin/dependabot/github_actions/actions/attest-build-provenance-4`, `origin/dependabot/pip/cryptography-gte-42-and-lt-52`, `origin/dependabot/pip/opentelemetry-api-gte-1.40-and-lt-1.47`; `.github/dependabot.yml` | Open and unmerged. Review and CI results not recorded. |
| R-11 | `LICENSE` text versus `GPL-3.0-or-later` (owner decision) | Stuck | `docs/checkpoints/CHECKPOINT-PR19-CONTINUATION.md` "Decision needed for Part C"; `TODO.md`; `pyproject.toml` | Blocks the copyright headers (P7 Part C, rows P7-20 to P7-26). |
| R-12 | Graphical Calamares install end to end (P5 §7.2, line 357) | Not verified | `docs/AUDIT.md` "Install to disk via Calamares GUI: never run end to end"; config in `iso/config/includes.chroot/etc/calamares/` | The passing install proof uses the scripted installer, not Calamares. |
| R-13 | Real hardware (P5 §7.3) | Not started | `docs/AUDIT.md`: "Real hardware: Not verified"; no hardware matrix file in `docs/` | |
| R-14 | Secure Boot (P5 §7.4) | Not started | `docs/INSTALL.md` "Secure Boot is not supported"; `iso/mkiso-hybrid.sh` standalone GRUB | No shim or signed GRUB in the chain. |
| R-15 | Environment container images are placeholders (P5 line 177) | Not started | `docs/AUDIT.md`: 11 `image:` lines, none digest-pinned; `examples/environments/*.yaml` | Still true at the snapshot. |
| R-16 | Arabic UI strings only model-reviewed (owner fact) | Not verified | `docs/i18n/ARABIC-GLOSSARY.md` says "model-assisted editorial review, not a native-speaker sign-off" | `TODO.md` lists native review as a human decision. |
| R-17 | CI result for `origin/main` `f41b0e3` | Not verified | None in the repo | The last recorded ISO run is run 100 (`6dc91a8`); no run 101 result is recorded in `docs/`. |
| R-18 | Release asset under 2 GiB gate | Done | `build-iso.yml` release job, step before "Sign SHA256SUMS" fails at 2,147,483,648 bytes | Headroom about 190 MB at alpha.1. |
| R-19 | `ci.yml` coverage gate 90 | Done | `.github/workflows/ci.yml`; `docs/AUDIT.md` reports 93% at 673 tests | Later totals: 917 passed, 9 skipped recorded in `docs/checkpoints/CHECKPOINT-PR19-REVERIFY.md`. Not re-run. |

## 2. PROMPT 5: Gate Shell v2 (P5, lines 157-392)

### 2.1 Role, facts and ground rules (§0-§1, lines 166-190)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P5-01 | Verify each maintainer fact in S0 (§0 line 174) | Done | `docs/AUDIT-SHELL.md` section 2 | |
| P5-02 | Document why Deepin was not used (§0 line 168, §3) | Done | `docs/AUDIT-SHELL.md` section 1; `docs/decisions/ADR-0002-i0-base-stack.md`; `docs/release/DECISIONS.md` D3 | |
| P5-03 | Layout inspiration only, no third-party art or trade dress (§1.1) | In progress | `docs/LICENSES-ICONS.md`; `assets/icons/ICONS.manifest.json` | Icon licences recorded. `docs/LICENSES-AND-THIRD-PARTY.md` marks fonts, wallpapers and images as pending per asset. No full scan. |
| P5-04 | Truthfulness: unverified items labelled (§1.2) | Done | `docs/qa/menu-verification.md`, `docs/AUDIT.md` use UNVERIFIED consistently | |
| P5-05 | License discipline: every upstream component classified (§1.4) | In progress | `docs/LICENSES-AND-THIRD-PARTY.md`; `docs/AUDIT.md` "License and dependency evidence" | AUDIT states container images, ISO packages, fonts and proprietary clients still need classification. SBOM licences are NOASSERTION (`TODO.md`). |
| P5-06 | Small reversible PRs, conventional commits (§1.5) | Done | `git log` (255 commits, conventional prefixes); PR #19 merge `f41b0e3` | "Never push to main" depends on branch protection, see section 7.9. |
| P5-07 | Evidence: screenshots from the real ISO in QEMU, light/dark, LTR/RTL, desktop and touch (§1.6) | In progress | `docs/images/live-desktop.png`, `docs/images/gate-menu-open.png`, `docs/images/black-screen-before-fix.png` | One dark LTR menu image. No `docs/qa/screens/` directory. |

### 2.2 Gate Menu specification (§2.2, lines 200-232)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P5-10 | Trigger: Start button on the taskbar | Not verified | Plasmoid `io.gateos.menu` in the panel (`shell/gate-menu/plasmoid/`); probe `in-panel yes` in run 46591948194 | Run 100: the panel showed only the default Kickoff icon (`docs/AUDIT-SHELL.md`). |
| P5-11 | Trigger: `Super` key | Not started | `main.qml` declares `Meta+Alt+G` only (`Plasmoid.globalShortcut`); `CHANGELOG.md` alpha.2 | |
| P5-12 | Trigger: swipe up from the bottom edge on touch devices | In progress | `docs/qa/menu-verification.md`: 48 dp launcher button swipe in QML, "not yet a system-wide bottom-edge gesture" | Touch behavior unverified. |
| P5-13 | Full-screen overlay opens | Stuck | `main.qml` uses `PlasmaCore.Dialog` full screen; `docs/images/gate-menu-open.png` (alpha.2 menu open); runs 99 and 100 failed to open it with the shortcut | Commit `27a54f6` registers the shortcut in QML; no run after it is recorded. |
| P5-14 | Setting: compact panel mode on large desktops, full-screen default on tablets | Not started | Searched `shell/` and `schemas/menu.schema.json`; `compact` appears only as a layout hint in `SectionsView.qml` | |
| P5-15 | Left rail with hamburger that expands names | Not verified | `EnvironmentSidebar.qml` (`hamburger`, `expanded`) | |
| P5-16 | Seven environment icons, own accent color, active indicator bar | Not verified | `assets/icons/svg/env-*.svg`; `assets/icons/squircle/*.svg`; `EnvironmentSidebar.qml` | |
| P5-17 | Rail moves to the right in RTL | Not verified | `GateMenu.qml` lines 114-115 (`LayoutMirroring`) | No RTL screenshot. |
| P5-18 | Bottom block User, Files, Settings, Power, identical in every environment | Not verified | `BottomRegion.qml` | Actions depend on app launch, see P6-30. |
| P5-19 | Tapping an environment browses its menu and starts nothing | Done | `schemas/menu.schema.json` line 41 (`selectionBehavior` const `browse`); `tests/test_menu_enter.py`, `tests/test_menu_schema.py` | Behavior in the shell not seen on the ISO. |
| P5-20 | Setting `menu.env_tap_behavior = browse or switch` | Not started | Schema allows only `browse`; no `env_tap_behavior` key anywhere in `shell/`, `schemas/`, `gateos_manager/` | Plan says it should be flippable by the maintainer. |
| P5-21 | Explicit "Enter this environment" starts the real switch | Not verified | `EnterButton.qml`, `ConfirmSheet.qml`, `gateos_manager/menu/enter.py`, `POST /switch/{name}` in `gateos_manager/api/server.py` | No ISO run of a switch. |
| P5-22 | View 1 Pinned: named groups, tile sizes S/M/W/L, drag-and-drop, live tiles, resize, unpin, rename group | In progress | `GroupView.qml`, `MenuTile.qml`, `EditSheet.qml`; commits `01e68f8`, `aa334a0` (pin, hide, reorder, rename, resize) | Drag-and-drop with the pointer not confirmed in code review. Not verified on ISO. |
| P5-23 | View 2 All apps: avatar, centered search, widget row, squircle grid, groups, folders, page dots, optional dock | In progress | `SectionsView.qml` types `appGrid`, `widgetRow`, `searchBar`; `folder` in `GateMenu.qml` | No `pageDots`, no dock. |
| P5-24 | All apps: long-press edit mode, pull-down focuses search | In progress | `MenuTile.qml` line 94 `onPressAndHold`; `docs/qa/menu-verification.md` | Pull-down not found. Touch unverified. |
| P5-25 | View 3 Widgets / Today: calendar, tasks, media, weather, system | In progress | `gateos_manager/menu/providers_builtin.py` (clock, tasks-local, mpris, weather-default, system) | Rendering on ISO not verified. |
| P5-26 | Ultra AI suggestions in Today view, opt-in | Not started | `ultra-ai` provider is in `_UNIMPLEMENTED` in `providers_builtin.py` | Offline contract prototype exists separately (section 6). |
| P5-27 | Per-environment templates and themes (seven rows of the §2.2 table) | In progress | `menus/*/menu.json` have `theme.template` (`calm-grid`, `game-grid`, `dev-board`, `project-shelf`, `media-wall`, `terminal-screen`, `exec-board`) | `docs/AUDIT-SHELL.md`: several templates still share the common section renderer. Detail in section 3. |
| P5-28 | Squircle icon mask, uniform padding, per-environment tint | In progress | `scripts/icons/build-squircles.mjs`; `assets/icons/squircle/` (7 SVG plus manifest); commit `59624e5` | Seven environment plates exist. Per-app compositing of non-square icons not shown. Visual check pending. |
| P5-29 | Open-licensed icon pack chosen after licence review | Not started | `docs/LICENSES-ICONS.md` lists "Final icon pack selection for the squircle grid (S5)" unchecked | Only 27 repo-original icons in `assets/icons/`. |
| P5-30 | Taskbar: Start, search, task view, env-specific pinned apps, running apps, environment chip, tray, clock, notification center, quick settings | Not started | No taskbar component in `shell/`; stock Plasma panel; `docs/review/GATE-MENU-PLAN.md` defers GM-28 | `pinnedToTaskbar` exists as menu data only. |
| P5-31 | Taskbar setting for a centered floating dock | Not started | none | |
| P5-32 | Environment switch UX: confirmation sheet listing starts and stops | Not verified | `ConfirmSheet.qml`; `menus/*/menu.json` `header.enter.confirm` | |
| P5-33 | Progress indicator with real orchestrator steps | Not verified | `gateos_manager/menu/enter.py`; `gateos_manager/switch/orchestrator.py` | |
| P5-34 | Success toast, clear failure and rollback message, cancelable until point of no return | Not verified | `enter.py` states `failed`, `switching`; `tests/test_switch_failure_shutdown_hook.py` | No forced-failure screenshot. |
| P5-35 | Persistent "Back to main desktop" action | Not verified | `L10n.js` `backToDesktop`; `GateMenu.qml` | |
| P5-36 | Unified search: apps, files, settings, environment actions, Ask Ultra AI, voice-ready | In progress | `SearchBar.qml`; commit `293c8c4` (everywhere scope) | `docs/ui/MENUS.md`: client-side filter of tiles. Files, settings and voice not found. |

### 2.3 Tablet-first requirements (§2.3, lines 233-241)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P5-40 | Touch targets at least 48 dp, no hover-only affordances | In progress | `docs/qa/menu-verification.md` (48 dp launcher button); `tests/test_gate_menu_qml_static.py` | No full audit. |
| P5-41 | Gesture: swipe up from bottom opens the menu | In progress | See P5-12 | |
| P5-42 | Gesture: edge swipe from left (right in RTL) opens the rail | Not started | none in `shell/` | |
| P5-43 | Gesture: long-press edit or context menu | In progress | `MenuTile.qml` `onPressAndHold`; `GateMenu.qml` context actions (line 708) | Touch unverified. |
| P5-44 | Gesture: swipe between pages | Not started | no page component | |
| P5-45 | Gesture: two-finger swipe down opens notification center | Not started | none | |
| P5-46 | Tablet-mode auto-detection and manual toggle | Not started | `docs/AUDIT-SHELL.md` "Tablet/10-foot/accessibility: Not implemented" | |
| P5-47 | Auto-rotation (iio-sensor-proxy) | Not started | not in `iso/config/package-lists/*` | |
| P5-48 | On-screen keyboard on text-field focus | Not started | no OSK package in the package lists | |
| P5-49 | Fractional scaling and HiDPI | Not verified | none | Plasma default behavior only. |
| P5-50 | Controller and remote navigation with focus ring, shoulder-button pages, 10-foot scale | Not started | `KeyNavigation` only; `shell/gate-menu/README.md` line 59 lists gamepad as unverified | `.github/skills/` has `touch-gestures-and-tablet-mode`. |
| P5-51 | Accessibility: keyboard, screen-reader labels, high-contrast, large text, reduced motion | In progress | `scripts/qa/menu-static-checks.mjs` (a11y names); `docs/design/tokens.css` contrast theme (concept page) | No screen-reader or contrast run on the shell. |
| P5-52 | Arabic and RTL first-class with open fonts and tested screenshots | In progress | `iso/config/package-lists/desktop.list.chroot` (`fonts-noto-core`, `fonts-hosny-amiri`, `fonts-kacst`); `LayoutMirroring` | No RTL screenshots. |

### 2.4 Technology decision and data model (§3-§4, lines 243-287)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P5-60 | Audit what the ISO runs (§3) | Done | `docs/AUDIT-SHELL.md` | Plasma 5.27 / Qt 5.15 on Ubuntu 24.04. |
| P5-61 | ADR plus time-boxed PoCs comparing options A to E | In progress | `docs/decisions/ADR-0003-gate-menu-shell.md` status "Proposed"; `docs/release/DECISIONS.md` D3 | No PoC for option A, B-only, D or E. `docs/AUDIT-SHELL.md` section 5 lists the layer-shell comparison as open. |
| P5-62 | CHECKPOINT 1 after the ADR | Not started | `docs/checkpoints/LOG.md` has no shell-ADR checkpoint | |
| P5-63 | Plasma 5 versus Plasma 6 decision | Not started | `docs/AUDIT-SHELL.md` section 5 item 1 | |
| P5-64 | Option C Deepin DDE (original plan; owner point 1: use the Deepin package on Ubuntu) | Stuck | `scripts/install-dde.sh` fails closed; `docs/ui-ux/desktop-integration.md`; `docs/release/DECISIONS.md` D3 | No supported, signed Noble package source verified. UbuntuDDE PPA marked unsupported. `gateos_manager/ui/dde_panel.py` is an adapter seam only. |
| P5-65 | JSON Schema `schemas/menu.schema.json` | Done | `schemas/menu.schema.json`; `tests/test_menu_schema.py` | The prompt names `environments/<env>/menu.json`; the repo uses `menus/<env>/menu.json`. |
| P5-66 | One menu file per environment | Done | `menus/{business,design,development,everyday,gaming,media,security}/menu.json` | |
| P5-67 | Items reference manifest ids, never paths or commands | Done | `scripts/qa/menu-static-checks.mjs` ("inert menu data"); `docs/ui/MENUS.md` "Rules that must not regress" | |
| P5-68 | User edits stored as an overlay, one-tap reset | Done | `schemas/menu-overrides.schema.json`; `PUT /menu/{env}/overrides`; `gateos_manager/menu/model.py`; `tests/test_menu_model.py`, `tests/test_menu_api.py` | UI side Not verified on ISO. |
| P5-69 | Website "Live" simulator reads the same menu files | In progress | `web/gate-menu/` reads `menus/*/menu.json`; `tests/test_web_simulator.py` | The public Live page is outside this repo (`docs/review/GATE-MENU-PLAN.md` R1). `web/gate-menu/README.md` says it was never rendered in a browser at that time. |
| P5-70 | Ultra AI proposed layouts rendered only through pre-approved components | Done | `schemas/ui-spec.schema.json`; `gateos_manager/ai_native/policy.py`; `tests/test_ai_native_policy.py`; `docs/ai-native/SPEC.md` | Offline prototype only. |

### 2.5 Upstream-untouched architecture (§5, lines 289-335)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P5-80 | U1: install from the upstream's official channel | In progress | `examples/upstream/*.v2.yaml` (7 files) | `docs/qa/menu-verification.md`: refs are placeholders pending channel audit. |
| P5-81 | U2: Gate-OS owns only its own artifacts; CI ownership scan | Done | `scripts/check-upstream-ownership.sh`; `build-iso.yml` chroot step; ownership scan passed in run 100 (`docs/AUDIT-SHELL.md`) | Scan rewritten twice (`b0258ab`, `18eeb79`) after false positives. |
| P5-82 | U3: integration surfaces in order; patches only by ADR | In progress | `docs/architecture/UPSTREAM.md`, `INTEGRATION.md` | No `patches/` directory, so no patches exist. |
| P5-83 | U4: run modes `shell-host`, `service`, `on-demand`, `session` in the manifest | Done | `gateos_manager/manifest/schemas/environment-manifest-v2.yaml` line 99 (`runMode`); `tests/test_manifest_v2.py` | |
| P5-84 | U5: per-environment systemd slice and policy `keep`, `freeze`, `stop` | In progress | 7 `gateos-*.slice` units in `iso/config/includes.chroot/usr/lib/systemd/system/`; `backgroundPolicy` in manifest v2 schema | No code applies `freeze` (searched `gateos_manager/`). |
| P5-85 | U6: separate per-environment XDG state | Not started | searched `docs/architecture/UPSTREAM*.md`, manifest v2 schema, `gateos_manager/`; no XDG overlay implementation | |
| P5-86 | U7: `version_range` plus contract tests per manifest | In progress | schema `version_range` line 93, `contractTests` line 129; 14 scripts in `tests/contracts/` | `docs/qa/menu-verification.md`: skeletons, exit 2 means UNVERIFIED. Never run on the ISO. |
| P5-87 | U7: bot opens PRs for new upstream versions | Not started | `.github/dependabot.yml` covers `pip` and `github-actions` only | `docs/architecture/UPSTREAM-UPDATES.md` line 16 describes the bot as a plan. |
| P5-88 | §5.2 manifest schema v2 with example | Done | `environment-manifest-v2.yaml`; `examples/upstream/everyday.v2.yaml`; `tests/test_manifest_v2.py` | |
| P5-89 | §5.3 Everyday: Chromium-based browser, LibreOffice, Thunderbird, Nextcloud, Waydroid | In progress | `examples/upstream/everyday.v2.yaml`; `desktop.list.chroot` ships Falkon | Deviation: Ubuntu's firefox and chromium are snap stubs (comment in `desktop.list.chroot`). Waydroid is not in the ISO package lists; provider `android-session` only reads `waydroid status`. |
| P5-90 | §5.3 Gaming: Steam, Proton, Lutris/Heroic, GameMode, MangoHud, RetroArch | In progress | `examples/upstream/gaming.v2.yaml`; providers `games-sources`, `games-recent`, `games-continue` | Apps are not in the ISO. No gamescope wrapper found. |
| P5-91 | §5.3 Development: VS Code profiles, Podman or Docker, DBeaver, Forgejo | In progress | `examples/upstream/dev.v2.yaml`; providers `git-status`, `container-status` | No VS Code profile or devcontainer templates found. |
| P5-92 | §5.3 Design: Blender, Krita, GIMP, Inkscape, Penpot | In progress | `examples/upstream/design.v2.yaml`; provider `design-recents` | `asset-export`, `design-render` providers are placeholders. No resource bundles found. |
| P5-93 | §5.3 Media: Kodi as shell-host, Jellyfin, VLC, OBS | In progress | `examples/upstream/media.v2.yaml`; `addons/kodi/`; provider `media-server` (Jellyfin) | Kodi is not in the ISO package lists. |
| P5-94 | §5.3 Security: maintained eDEX-UI fork as upstream of record | In progress | `examples/upstream/security.v2.yaml`; `docs/re/findings/s6-edex-ui-fork.md`; 5 AppArmor profiles in `profiles/apparmor/` | No fork selected in code; study only. |
| P5-95 | §5.3 Business: Odoo Community plus separate Odoo addon modules we own | In progress | `examples/upstream/business.v2.yaml`; 6 Odoo providers; `iso/config/includes.chroot/etc/gateos/odoo.json.example` | No Odoo addon module of ours found in the repo. Providers need a live Odoo audit. |
| P5-96 | §5.4 Kodi skin `skin.gateos` | Not verified | `addons/kodi/skin.gateos/` (addon.xml, 1080i XML, Home.xml) | Minimal skin. `addons/kodi/skin.gateos/README.md` has "Choose/verify base skin license" unticked. |
| P5-97 | §5.4 Kodi bridge service add-on (JSON-RPC, env picker, confirm-gated switch) | Not verified | `addons/kodi/service.gateos.bridge/default.py`; commit `57e8edf` | Needs a session-visible API token; never run in Kodi (`docs/qa/menu-verification.md`). |
| P5-98 | §5.4 Optional TV-mode session with Kodi as environment router | Not started | none | |
| P5-99 | §5.4 Stremio: verify open-source parts and licence | Not started | no Stremio finding in `docs/re/findings/` | Searched `docs/architecture/UPSTREAM.md`. |
| P5-100 | §5.4 No third-party streaming add-ons bundled | Done | `addons/kodi/` contains only the two Gate-OS add-ons | |
| P5-101 | §5.5 Update pipeline documented in `docs/architecture/UPSTREAM-UPDATES.md` | Done | file exists | The pipeline itself (watcher, edge to stable) is P5-87. |

### 2.6 Work plan S0-S9 (§6, lines 337-350)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P5-110 | S0 Audit: `docs/AUDIT-SHELL.md` with real screenshots | Done | `docs/AUDIT-SHELL.md`; `docs/images/*.png` | |
| P5-111 | S1 Decision: ADR plus PoCs, runs in QEMU | In progress | ADR-0003 Proposed | See P5-61. |
| P5-112 | S2 Gate Menu core: rail, pinned, all-apps, search, taskbar, env chip; schema; Everyday menu | In progress | QML module in `shell/gate-menu/`; `menus/everyday/menu.json` | Taskbar and environment chip missing. Opens via shortcut unverified. |
| P5-113 | S3 Environment templates: one screenshot set per environment x light/dark x LTR/RTL | In progress | 7 `menu.json` | No screenshot set. |
| P5-114 | S4 Tablet and input | Not started | see P5-40 to P5-52 | Long-press and launcher swipe are code only. |
| P5-115 | S5 Icon pipeline, `docs/LICENSES-ICONS.md`, visual regression baseline | In progress | `scripts/icons/build-squircles.mjs`; `docs/LICENSES-ICONS.md` | No baseline images. |
| P5-116 | S6 Upstream adapters: manifest v2, ownership scan CI, contract tests (Everyday, Media first) | In progress | see P5-81, P5-86 | Contract tests not run. |
| P5-117 | S7 Kodi skin and bridge; TV-mode session | In progress | see P5-96 to P5-98 | |
| P5-118 | S8 Switch UX with forced-failure rollback screenshots | In progress | see P5-32 to P5-35 | No forced-failure evidence on the ISO. |
| P5-119 | S9 Website parity | In progress | see P5-69 | |

### 2.7 Close the unverified items (§7, lines 354-363)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P5-120 | §7.1 Verify menu actions, RTL and six other menus in QEMU; checklist in `docs/qa/menu-verification.md` | Stuck | Checklist exists. CI screenshot jobs failed in runs 89, 91, 93, 94, 97, 99 and 100 (`docs/qa/menu-verification.md`) | Run 100: menu did not open from the shortcut. No `docs/qa/screens/`. Next recorded step is run 101, not recorded. |
| P5-121 | §7.2 Calamares GUI end to end on BIOS and UEFI | Not verified | see R-12 | |
| P5-122 | §7.2 Automated installer-test job (QEMU) | Done | `scripts/qemu-install-test.sh`; CI job "Install proof"; BIOS 471 s and UEFI 503 s in run 46511309433 | Scripted installer only. No openQA-style needles. |
| P5-123 | §7.3 Tested-hardware matrix (Intel/AMD laptop, NVIDIA desktop, touch tablet) | Not started | see R-13 | |
| P5-124 | §7.4 Keep Canonical-signed shim and GRUB; boot signed kernel under Secure Boot | Not started | see R-14 | |
| P5-125 | §7.4 MOK enrollment docs in `INSTALL.md` | Not started | `docs/INSTALL.md` has no MOK section | "Secure Boot not supported" kept, as the prompt requires until verified. |
| P5-126 | §7.5 Real digest-pinned environment bundles delivered on demand | Not started | `docs/AUDIT.md` image table | |
| P5-127 | §7.5 Signed manifests | Done | `examples/environments/*.yaml.sig` (7); `tests/test_signed_manifests.py`; `keys/signing.pub` | |
| P5-128 | §7.5 SBOM | In progress | Image SBOM SPDX 2.3, 1,174 packages (`CHANGELOG.md`, `scripts/ci/packages_to_spdx.py`) | Licences NOASSERTION. No per-environment-bundle SBOM. |
| P5-129 | §7.6 Core ISO at most 1.5 GB | Not started | ISO is 1,955,266,560 bytes (alpha.1 ROADMAP) | CI squashfs budget is 3.0 GiB (`build-iso.yml` line 348), not 1.5 GB. |
| P5-130 | §7.6 CI size gate that fails above budget | In progress | `build-iso.yml` "Enforce the squashfs budget" and the 2 GiB asset check | Gates exist but at 3.0 GiB and 2 GiB, not the 1.5 GB target. |
| P5-131 | §7.6 Split assets or mirror with checksums for artifacts over 2 GiB | Not started | none | |

### 2.8 Release decisions, agents, acceptance (§8-§10, lines 365-386)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P5-140 | §8 Decisions recorded in `docs/release/DECISIONS.md` | Done | file exists with D1 and D2 | Owner status in R-03 and R-04. |
| P5-141 | §9 Six agents added | Done | `.github/agents/`: `shell-ui-engineer`, `touch-ux-designer`, `upstream-integration-engineer`, `icon-pipeline-designer`, `kodi-integration-engineer`, `visual-qa-engineer` | Content quality not reviewed. |
| P5-142 | §9 Eleven skills added | Done | `.github/skills/`: `gate-menu-qml`, `layer-shell-wayland`, `touch-gestures-and-tablet-mode`, `squircle-icon-pipeline`, `upstream-adapter-pattern`, `kodi-skin-and-jsonrpc-bridge`, `systemd-slices-and-freeze`, `menu-json-schema`, `qemu-input-injection-and-screenshots`, `secure-boot-shim-grub`, `iso-size-budgeting` | |
| P5-143 | §10 Shell audit, ADR and PoCs recorded | In progress | see P5-60, P5-61 | |
| P5-144 | §10 Gate Menu matches §2 | In progress | section 2.2 | |
| P5-145 | §10 Tablet requirements met and verified | Not started | section 2.3 | |
| P5-146 | §10 Switching UX verified including forced-failure rollback; Back to desktop works | Not verified | section 2.2 rows P5-32 to P5-35 | |
| P5-147 | §10 `menu.json` drives both the real shell and the website simulator | In progress | P5-69 | |
| P5-148 | §10 Upstream rules enforced by CI; Kodi skin and bridge working | In progress | P5-81 done; P5-86, P5-87, P5-96, P5-97 open | |
| P5-149 | §10 Section 7 closed or labelled; section 8 recorded | In progress | section 2.7 | |
| P5-150 | §10 No third-party artwork or trademarks; icon licences recorded | In progress | P5-03 | |

## 3. PROMPT 6: seven environment menus (P6, lines 394-767)

### 3.1 Method, decisions and common frame (§0-§4, lines 401-510)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P6-01 | Audit file `docs/AUDIT-MENUS.md` (at most 1 page) | Done | `docs/AUDIT-MENUS.md` (observed at `a418373`) | |
| P6-02 | ADR per decision in `docs/decisions/` | In progress | `docs/decisions/ADR-0003-gate-menu-shell.md` Proposed | |
| P6-03 | Final decision 1: rail tap only browses | Done | see P5-19 | |
| P6-04 | Final decision 2: prominent "Enter <Environment>" button in each menu | Not verified | `EnterButton.qml`; `header.enter` in each `menu.json` | |
| P6-05 | Final decision 3: per-environment layout, density and controls | In progress | see sections 3.3 to 3.7 | |
| P6-06 | Final decision 4: User, Files, Settings, Power identical everywhere | Not verified | `BottomRegion.qml` | |
| P6-07 | Final decision 5: `menu.env_tap_behavior` default browse | Not started | see P5-20 | |
| P6-08 | Final decision 6: full-screen overlay, rail left/right, tablet-first | Stuck | see P5-13 | |
| P6-10 | Frame: EnvHeader with name, status chip, estimate, Enter button | Not verified | commit `b24c8b5` (statusChip); `GateMenu.qml` | Run 94 found a null-header runtime error, guarded in `08623d0`. |
| P6-11 | Frame: scoped SearchBar (this environment or everywhere) | Not verified | `SearchBar.qml` | |
| P6-12 | Frame: ViewSwitch Pinned, All apps, Widgets | Not verified | `ViewSwitch.qml` | |
| P6-13 | Frame: ControlStrip per environment | In progress | `SectionsView.qml`; `controlStrip` in `menus/*/menu.json` | `SectionsView.qml` has the comment "Toggle/segmented render as a simple chip for now". The types `slider` and `menuButton` do not appear in the QML. |
| P6-14 | Frame: taskbar row (Start, search, task view, pinned of active env, running, env chip, tray, clock) | Not started | see P5-30 | |
| P6-15 | Components: EnvRail, EnvHeader, EnterButton, SearchBar, ViewSwitch, TileGroup, Tile, LiveTile | Not verified | `EnvironmentSidebar.qml`, `EnterButton.qml`, `SearchBar.qml`, `ViewSwitch.qml`, `GroupView.qml`, `MenuTile.qml` | Code exists; no ISO rendering evidence. |
| P6-16 | Components: AppGrid, AppIcon, WidgetCard, HeroBanner, PosterRow, StatStrip | In progress | `SectionsView.qml` section types `appGrid`, `widgetRow`, `hero`, `posterRow`, `statStrip` | Rendered through one common section view. |
| P6-17 | Components: ConsentBanner | In progress | `consent` handling in `MenuTile.qml`, `ProviderRuntime.qml` | Per-tile consent exists; the one-time Security banner (P6-80) not found. |
| P6-18 | Components: EmptyState, ErrorState, Skeleton | In progress | `GroupView.qml`, `SectionsView.qml` (empty state, skeleton); no `errorState` found | |
| P6-19 | Components: ConfirmSheet, EditMode with undo and Reset to default | In progress | `ConfirmSheet.qml`, `EditSheet.qml`; per-target reset in `aa334a0` | Undo not found. |
| P6-20 | Design tokens: seven accents, radii, spacing, motion, fonts (§3.2) | In progress | `docs/design/tokens.json` and `tokens.css` have one accent (`#d9583f`) and three themes; accent per environment in `menus/*/menu.json` and squircle SVGs | WCAG AA contrast check of the seven accents not found. Reduced-motion applies to the concept CSS only. |
| P6-21 | Enter state machine: 7 states (§4) | Done | `gateos_manager/menu/enter.py`; `tests/test_menu_enter.py` | QML mirror in `EnterButton.qml`. |
| P6-22 | Enter: `not_installed` downloads signed, digest-pinned bundle on demand, resumable | Not started | state exists; no bundle downloader | Depends on P5-126. |
| P6-23 | Enter: one switch at a time; `POST /switch` with dry-run in tests; Back to desktop always reachable | In progress | `enter.py` docstring; `gateos_manager/api/server.py` line 164; `tests/test_perf_switch_latency.py` | Hotkey and tray chip for Back to desktop not found. |

### 3.2 Data providers and data model (§5, §13, lines 511-526, 675-709)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P6-30 | App launch from a tile through the launcher | Stuck | `docs/qa/menu-verification.md`: "Blocked / not implemented"; launch callback only logs the desktop id | API runs as `gateosd` without the session bus. Plan GM-15 needs a user-session helper. |
| P6-31 | Provider interface with 5 result states, read-only by default | Done | `gateos_manager/menu/providers.py`; `tests/test_menu_providers.py` | |
| P6-32 | Opt-in consent per provider with remove-access control | In progress | `POST /menu/{env}/providers/{id}/consent`; `/var/lib/gateos/provider-consent.json`; commit `cbbddbb` | "Remove access" UI not found. |
| P6-33 | Cached snapshot first; no polling while the menu is closed | Done | `tests/test_menu_providers.py` ("no-poll"); `docs/ui/MENUS.md` | |
| P6-34 | Built-in providers (clock, system, ports, git, containers, MPRIS, Waydroid, Kodi, net, lab, audit, media, design, tasks, games, weather, Jellyfin, Odoo) | Done | `gateos_manager/menu/providers_builtin.py`; `tests/test_menu_providers_builtin.py` | Odoo model choices UNVERIFIED (see P0-12). |
| P6-35 | Providers still placeholders: `asset-export`, `design-render`, `ultra-ai` | Not started | `_UNIMPLEMENTED` set in `providers_builtin.py` | Need a render backend and an AI backend. |
| P6-36 | Session credential so the desktop reaches the API | Not verified | `gateos-api.service` ExecStartPost; `85-gateos-api-session.sh`; `ControlApiClient.qml`; commit `9391095` | `docs/release/DECISIONS.md` D4 "deferred (open)"; the docs disagree on whether it is resolved. Needs a boot. |
| P6-37 | Schema v1.1 with `header`, `sections`, `controlStrip`, `providers`, `pinnedToTaskbar`, `userOverrides` | Done | `schemas/menu.schema.json`; `tests/test_menu_schema.py` | |
| P6-38 | All strings carry `en` and `ar` | In progress | `tests/test_menu_schema.py` (checks `en` and `ar` keys and Arabic script in menu text); `L10n.js`; `docs/i18n/ARABIC-GLOSSARY.md` | No test covers the QML chrome strings in `L10n.js`. |
| P6-39 | Unsupported controls hidden, not disabled (`requires`) | Done | `visibleWhen`, `requires` in schema; commit `db1653b` (`/apps/installed`) | |
| P6-40 | Missing upstream app shows "Not installed, set up" | In progress | `GET /apps/installed`; `visibleWhen.appInstalled` | Set-up flow is P6-22. |

### 3.3 Environment 1 Everyday (§6, lines 527-552)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P6-50 | Scene layout: greeting, search, widget row, weather, groups, dock | In progress | `menus/everyday/menu.json` (`calm-grid`); `SectionsView.qml` | Dock not found. |
| P6-51 | Groups Social, Work, Android apps, Common tools | In progress | `menus/everyday/menu.json` | |
| P6-52 | Default pinned apps resolve by manifest id | In progress | `menus/everyday/menu.json`; `examples/environments/everyday.yaml` | Browser tile launches Falkon (`CHANGELOG.md` alpha.2). |
| P6-53 | ControlStrip: Wi-Fi, Bluetooth, volume, brightness, DND, night light, Android status | In progress | `controlStrip` in `menus/everyday/menu.json` | Actions behind each control not confirmed. |
| P6-54 | Android container started lazily | Not started | Waydroid not in ISO package lists; `android-session` provider reads status only | |
| P6-55 | Providers: time, weather (opt-in), tasks and calendar, MPRIS, battery and network | Done | `providers_builtin.py` | Battery and network provider not confirmed. |
| P6-56 | Acceptance: scene layout LTR and RTL at 1024x600 and 1920x1080, EditMode with undo, all provider states | Not verified | none | |

### 3.4 Environment 2 Gaming (§7, lines 553-576)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P6-60 | Console-home layout with hero, recent row, feature tiles | In progress | `menus/gaming/menu.json` (`game-grid`) | |
| P6-61 | Sources: Steam, Lutris/Heroic, RetroArch, Android games, from each launcher's own data | In progress | `games-sources`, `games-recent`, `games-lastplayed`, `games-continue` providers | Lutris and RetroArch read; Steam and Heroic formats not found. |
| P6-62 | Emulators start only when a game launches | Not verified | none | Needs launch (P6-30). |
| P6-63 | ControlStrip: performance, overlay, FPS cap, upscaling, controller, display | In progress | `controlStrip` in menu; `gateos_manager/profile/` | `docs/ROADMAP.md`: "GPU mode is a stub". |
| P6-64 | D-pad spatial navigation, A/B/bumpers, focus glow, 10-foot scale | Not started | see P5-50 | |
| P6-65 | Acceptance: simulated gamepad test and dummy-game launch test | Not started | none | |

### 3.5 Environment 3 Media (§8, lines 577-597)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P6-70 | Poster rows, search or paste-link bar, Open Media Center hero | In progress | `menus/media/menu.json` (`media-wall`) | Paste-link action not found. |
| P6-71 | Providers: Kodi JSON-RPC, media server API, local indexer | Done | `kodi-bridge`, `media-server` (Jellyfin), `media-indexer` in `providers_builtin.py` | Kodi and Jellyfin not run on the ISO. |
| P6-72 | Kodi as shell-host with Gate-OS skin and bridge | Not verified | `addons/kodi/` | See P5-96, P5-97. |
| P6-73 | ControlStrip: audio output, volume, HDR, library refresh, sleep timer | In progress | `controlStrip` in menu | |
| P6-74 | No third-party streaming add-ons | Done | see P5-100 | |
| P6-75 | Acceptance: rows with placeholders offline; Enter starts Kodi full screen and returns | Not verified | none | |

### 3.6 Environments 4 and 5 Development and Design (§9-§10, lines 598-634)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P6-80 | Development: tile groups with live git, container, CPU/RAM, ports tiles | In progress | `menus/development/menu.json` (`dev-board`); providers `git-status`, `container-status`, `system-status`, `sys-ports` | |
| P6-81 | Development: start, stop, restart container, open logs, open terminal at path | Not started | Providers are read-only; actions need launch and a privileged path | |
| P6-82 | Development acceptance: stopping a container needs one tap with undo | Not started | none | |
| P6-83 | Design: project shelf with thumbnails, create tiles, resources, exports | In progress | `menus/design/menu.json` (`project-shelf`); provider `design-recents` | Thumbnail generation not found. |
| P6-84 | Design: pen/tablet and colour-profile controls call real backends or are hidden | Not started | none found | |
| P6-85 | Design: render queue status | Not started | `design-render` is a placeholder | |

### 3.7 Environments 6 and 7 Security and Business (§11-§12, lines 635-674)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P6-90 | Security: terminal-first layout and hero | In progress | `menus/security/menu.json` (`terminal-screen`) | |
| P6-91 | Security: consent banner on first entry, tools disabled until acknowledged | In progress | consent tiles exist; `docs/environments/security.md` | The persisted first-entry banner is not found in `shell/`. Consent model is an open owner question in `docs/review/GATE-MENU-PLAN.md` section 11. |
| P6-92 | Security: passive providers (net, lab, audit) | Done | `security-net`, `security-lab`, `security-audit`, `security-ports` in `providers_builtin.py` | |
| P6-93 | Security: tools run in isolated container with AppArmor and seccomp | In progress | `profiles/apparmor/gateos-env-security`; `profiles/seccomp/gateos-security.json`; `gateos_manager/security/isolation.py` | Profile loading on a running system not verified. Note: both seccomp JSON files show as modified in the working tree before this ledger (not edited here). |
| P6-94 | Security: negative test that the container cannot read host home | Not started | none found | |
| P6-95 | Security: snapshot, restore, wipe session data | Not started | none found | |
| P6-96 | Business: executive dashboard (stat strip, today, people, sales, alerts, services) | In progress | `menus/business/menu.json` (`exec-board`); 6 Odoo providers | |
| P6-97 | Business: role views and onboarding wizard (server URL, login, modules) | Not started | none found | Owner/Manager/Employee switch not found in `shell/`. |
| P6-98 | Business: only data the signed-in user may see; no data before login | In progress | Odoo providers use user api_key and consent (`providers_builtin.py`) | Live Odoo audit not done. |
| P6-99 | Business: Odoo suite as a service; addon module we own | Not started | no Odoo addon in repo | |

### 3.8 Cross-cutting, phases, matrix, definition of done (§14-§18, lines 710-766)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P6-110 | RTL mirrored layout and Arabic shaping with screenshots | Not verified | `LayoutMirroring` in `GateMenu.qml` | |
| P6-111 | Accessibility: focus order, screen-reader names, high-contrast, large text, reduced motion | In progress | see P5-51 | |
| P6-112 | Input parity: touch, keyboard, gamepad | In progress | keyboard `KeyNavigation` done in code; gamepad Not started | |
| P6-113 | Performance targets: first paint from cache under 100 ms, idle CPU about 0 | Not started | `docs/review/GATE-MENU-PLAN.md` R4: "100 ms target unmeasured" | No `docs/benchmarks/`. |
| P6-114 | Resilience: no crash when an upstream app is missing | In progress | `/apps/installed`; provider states | No missing-upstream test found. |
| P6-115 | Security: no secrets in menu files or logs | Done | `scripts/qa/menu-static-checks.mjs`; Jellyfin key "never logged" (`docs/ui/MENUS.md`) | |
| P6-116 | Phase E0 common frame, state machine, schema, provider interface, mocks | Done | `gateos_manager/menu/`; `tests/test_menu_*.py`; E0 table in `docs/qa/menu-verification.md` | Empty-frame screenshots missing. |
| P6-117 | Phases E1-E7 per environment | In progress | `menus/*/menu.json` (data and providers) | Acceptance gates of §6-§12 not met or not verified. |
| P6-118 | Phase E8 cross-cutting QA | Not started | none | |
| P6-119 | Tests: schema validation of all `menu.json` | Done | `tests/test_menu_schema.py` | |
| P6-120 | Tests: state machine, provider contracts, no-network test | Done | `tests/test_menu_enter.py`, `tests/test_menu_providers.py` | |
| P6-121 | Tests: keyboard focus, gamepad, touch tap/long-press/drag, RTL mirror, i18n key coverage | In progress | `tests/test_gate_menu_qml_static.py` (static only) | Qt tools unavailable locally per `docs/AUDIT-SHELL.md`. |
| P6-122 | Screenshots: 7 env x dark/light x LTR/RTL x 3 viewports x 5 states plus EditMode | Not started | `scripts/qemu-menu-shots.sh` captures desktop, Everyday, seven env shortcuts, search, closed menu | Does not switch theme, locale, viewport or state (`docs/qa/menu-verification.md`). |
| P6-123 | Manual checklist on a real touch device and gamepad | Not started | checklist boxes unticked in `docs/qa/menu-verification.md` | |
| P6-124 | DO NOT list (no auto scans, no polling when closed, no off-device data without opt-in) | Done | `docs/ui/MENUS.md` "Rules that must not regress"; tests above | |
| P6-125 | Definition of done: docs `docs/ui/MENUS.md`, `docs/qa/menu-verification.md`, `docs/LICENSES-ICONS.md` | Done | all three files exist | |

## 4. PROMPT 7: attribution, footers, copyright headers (P7, lines 768-971)

### 4.1 Part A commit attribution (§1-§2, lines 784-853)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P7-01 | `docs/AUDIT-ATTRIBUTION.md` | Done | file exists | |
| P7-02 | Identity lookups in `docs/attribution/IDENTITIES.md` | Done | `docs/attribution/IDENTITIES.md`; `docs/checkpoints/CHECKPOINT-A0.md` | Fadhel-SH 172836087, UltraCube-AI 364963749, Ultra-Zone 231636225, ucubetech 212409486, all type User. Team `ultra-zone` ID unverified. |
| P7-03 | `.github/commit-identities.yml` single source | Done | file exists | |
| P7-04 | `prepare-commit-msg` hook | Done | `.githooks/prepare-commit-msg`; `scripts/install-git-identity.sh` | |
| P7-05 | `commit-msg` hook | Done | `.githooks/commit-msg` | |
| P7-06 | Shared checker script with unit tests | Done | `scripts/check_commit_attribution.py`; `tests/test_commit_attribution.py` | 8 POSIX integration tests skip on Windows. |
| P7-07 | CI check on pull requests | Done | `.github/workflows/commit-attribution.yml` | `CHECKPOINT-PR19-CONTINUATION.md`: the remote check could fail on published history. |
| P7-08 | `.gitmessage`, `.mailmap`, `docs/attribution/README.md`, CONTRIBUTING section | Done | `.gitmessage`, `.mailmap`, `docs/attribution/README.md`, `CONTRIBUTING.md` "Commit Attribution" | |
| P7-09 | `CODEOWNERS` `* @Fadhel-SH @Ultra-Cube/ultra-zone` only if teams resolve | In progress | `.github/CODEOWNERS` uses `@Ultra-Cube/core-maintainers`, `docs-team`, `engineering`, `devops` | Not the prompt's pattern. Whether those teams exist is Not verified. |
| P7-10 | `ai_coauthor: always` plus a `when-used` option | Not verified | `.github/commit-identities.yml` | Option support was not checked in the script. |
| P7-11 | Phase H history rewrite (only with written approval) | Not started | `CHECKPOINT-PR19-CONTINUATION.md`: "Phase H is not approved" | Default is no rewrite. |
| P7-12 | Checkpoint A0 and A | Done | `docs/checkpoints/CHECKPOINT-A0.md`, `CHECKPOINT-PR19-CONTINUATION.md` | |

### 4.2 Part B footers (§3, lines 855-883)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P7-13 | Footer in `README.md` and `README.ar.md` | Done | `README.md` line 898; `README.ar.md` line 42 | |
| P7-14 | Docs-site footer for every page | Done | `mkdocs.yml` `copyright` block lines 9-16; strict build recorded with 113 pages all carrying the footer (`CHECKPOINT-PR19-REVERIFY.md`) | No `docs/overrides/partials/footer.html`; the prompt allowed either route. |
| P7-15 | Website footer (EN and AR), JSON-LD, link checker | Not verified | Website source is not in this checkout (`CHECKPOINT-PR19-CONTINUATION.md`) | `.github/workflows/link-check.yml` covers repo links. |
| P7-16 | Generated pages footer (concept page) | In progress | `docs/design/index.html` footer per commit `73b2511` | Release-notes template footer not checked. |
| P7-17 | `AUTHORS.md` | Done | `AUTHORS.md` | |
| P7-18 | `CITATION.cff` (optional) | Not started | no file | |
| P7-19 | Checkpoint B | Not started | no checkpoint named B in `docs/checkpoints/LOG.md` | Evidence sits inside the PR19 checkpoints. |

### 4.3 Part C copyright headers (§4, lines 885-950) and owner request 4

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P7-20 | Header template from `Copy.text` (ASCII box, Gate OS, Ultra Cube Tech, ultra-zone team, org and repo, marker `[UCUBETECH-COPYRIGHT]`) | Not started | `.copy-source.txt` (untracked copy of Copy.text) exists in the worktree root; zero tracked files contain `[UCUBETECH-COPYRIGHT]` | |
| P7-21 | Resolve SPDX id (GPL-3.0-only or later) before any header | Stuck | see R-11 | Blocks the tool and all headers. |
| P7-22 | Template conflict to resolve | Stuck | `Copy.text`: "Gate OS — Modular Operating System", "All rights reserved", no License line. P7 lines 889-915: "Gate-OS — Open-Source Universal Linux Distribution", License line, no "All rights reserved" | Owner must pick one. "All rights reserved" contradicts a GPL licence. |
| P7-23 | `tools/headers/apply_headers.py`, `headers.toml`, tests | Not started | no `tools/` directory | |
| P7-24 | Per-file-type wrapping rules and never-touch list (JSON, signed files, third-party, generated) | Not started | no tool | Signed manifests (`examples/environments/*.yaml`, `*.sig`) would be invalidated by a header. |
| P7-25 | Pre-commit hook and CI `--check` job; `docs/attribution/HEADERS.md` | Not started | `.pre-commit-config.yaml` has no header hook; no `HEADERS.md` | |
| P7-26 | Owner request 4: apply the header to all files without breaking them | Not started | none | Needs P7-21, P7-22, P7-23 first. |

## 5. Notes block and Devin status (P0, lines 1-159)

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| P0-01 | Pin `opentelemetry-api<1.46` (line 21) | Done | commit `b77223b`; `pyproject.toml` | Dependabot branch for `opentelemetry-api` up to 1.47 is open (R-10). |
| P0-02 | Ownership scan verifies content, one `dpkg -S` per root (lines 22-23) | Done | commits `b0258ab`, `18eeb79`, `77f6724`, `b7fd2df`; `scripts/check-upstream-ownership.sh` | |
| P0-03 | Provider consent plumbing (line 24) | Done | commit `cbbddbb`; `/var/lib/gateos/provider-consent.json`; `tests/test_menu_api.py` | |
| P0-04 | `weather-default` via Open-Meteo (line 25) | Done | `providers_builtin.py`; `iso/.../etc/gateos/weather.json.example`; `tests/test_menu_providers_builtin.py` | Network call not exercised on the ISO. |
| P0-05 | `media-server` Jellyfin client (lines 7, 26) | Done | commits `0dd061a`, `164249c`; `jellyfin.json.example` | Not run against a live Jellyfin. |
| P0-06 | `games-continue` local provider (lines 27, 100) | Done | commit `7ea1de8` | |
| P0-07 | Ctrl+Alt+1..7 environment browsing (line 28) | Done | commit `ecc3107`; `GateMenu.qml`; `scripts/qemu-menu-shots.sh` | Test hook; works only if the menu is open. |
| P0-08 | Kodi bridge service plus `plugin://` env picker, `skin.gateos` (line 29) | Not verified | commits `57e8edf`, `01d7713` | See P5-96, P5-97. |
| P0-09 | Weather readings render in `sub` (line 30) | Done | commit `ec24294` | |
| P0-10 | "840 tests passing" (line 31) | Done | later counts: 917 passed, 9 skipped (`CHECKPOINT-PR19-REVERIFY.md`) | Not re-run here. |
| P0-11 | Remaining placeholders need external systems (lines 33-34) | In progress | `_UNIMPLEMENTED` = `asset-export`, `design-render`, `ultra-ai` (Odoo providers moved out in `138e14b`) | Matches `docs/ui/MENUS.md`. |
| P0-12 | Odoo providers (lines 38-110): JSON-RPC, config in `~/.config/gateos/odoo.json` or `/etc/gateos/odoo.json`, standard models | Not verified | `providers_builtin.py`; commits `138e14b`, `a418373`; `odoo.json.example` | "Need a live audit against the real instance" (source line 49). |
| P0-13 | Wait for the definitive ISO build (lines 18, 35, 139) | Stuck | runs 97, 99 and 100 recorded; run 101 not recorded | |
| P0-14 | Owner point 1: use current package list, extend it; use Deepin package on Ubuntu (line 151) | In progress | `iso/config/package-lists/`; DDE blocked (P5-64) | |
| P0-15 | Owner point 2: work on the real system, not a web simulator (line 152) | In progress | Real ISO builds in CI (`build-iso.yml`); `web/gate-menu/` labelled "concept simulator" | |
| P0-16 | Owner point 3: create agents now and continue without stopping; defer blocked tasks (line 153) | In progress | 25 agent files in `.github/agents/`, 44 tracked `SKILL.md` files in `.github/skills/` | Process item. Stuck items are listed in section 12. |

## 6. Gate Menu 15 requirements, earlier phases and Ultra AI

### 6.1 Gate Menu 15 requirements

The 15 requirements are in `docs/review/GATE-MENU-PLAN.md` section 2 (status then) and section 12 (tasks). The status below is at the snapshot.

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| GM-R01 | 1 Technology decision, popup and full screen | In progress | ADR-0003 Proposed; plasmoid `io.gateos.menu` packaged | Open in P5-61. |
| GM-R02 | 2 Seven-environment sidebar, hamburger, browse-only | Not verified | `EnvironmentSidebar.qml` | |
| GM-R03 | 3 Fixed bottom region | Not verified | `BottomRegion.qml` | |
| GM-R04 | 4 `menu.json` engine, drag-and-drop, save, reset | In progress | schema, overrides API, `EditSheet.qml` | Drag-and-drop not confirmed. |
| GM-R05 | 5 Per-environment visual template | In progress | `theme.template` in 7 menus | |
| GM-R06 | 6 Mac-style paged launcher with quick preview | Not started | no pages, no preview helper | GM-26 not built. |
| GM-R07 | 7 Unified open-licensed icon set | In progress | `assets/icons/`, `docs/LICENSES-ICONS.md` | Pack selection open. |
| GM-R08 | 8 Live tiles, provider API, Ultra AI hook | In progress | providers runtime; `ultra-ai` placeholder | |
| GM-R09 | 9 Taskbar | Not started | none | GM-28 deferred. |
| GM-R10 | 10 Unified search | In progress | `SearchBar.qml` | Tile filter only. |
| GM-R11 | 11 Performance and lazy environment load | Not started | no measurement | |
| GM-R12 | 12 Accessibility: RTL, keyboard, gamepad, touch | In progress | see P5-40 to P5-52 | |
| GM-R13 | 13 Menu settings app | In progress | in-menu `EditSheet.qml`; no `apps/gate-menu-settings/` | GM-33 not built. |
| GM-R14 | 14 Screenshot tests, 7 envs x light/dark x RTL/LTR | In progress | `docs-and-design.yml` renders 4 concept images; `scripts/qemu-menu-shots.sh` | No baselines or comparisons. |
| GM-R15 | 15 Parity with the web Live page | Stuck | `docs/review/GATE-MENU-PLAN.md` R1 and open question 1 | The Live page location is not in the repo; owner must supply it. |

### 6.2 Master Prompt A/B phases 0-6 (Gate-OS)

The text of "Master Prompt A" and "Master Prompt B" is **source not found in repo**. The repository's Steel Gate programme has Phases 0-6 in `docs/ROADMAP.md`, and `docs/ai-workspace/CHECKPOINT-A.md` says "Part B must not begin until this checkpoint is approved". The mapping of Master Prompt A and B to these phases is an assumption, not confirmed. Statuses come from `docs/ROADMAP.md` and `docs/checkpoints/LOG.md`.

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| MP-00 | Part A: shared AI workspace (agents, skills, prompts, MCP stubs, dev container) | Done | `docs/ai-workspace/CHECKPOINT-A.md` (approved by maintainer); `.github/agents/`, `.github/skills/`, `.devcontainer/` | |
| MP-01 | Phase 0 audit and ground truth | Done | `docs/AUDIT.md`; ROADMAP Phase 0: 6 of 6 ticked | `CHECKPOINT-0.md` still says "Pending maintainer approval". |
| MP-02 | Phase 1 installable alpha | In progress | ROADMAP Phase 1: 7 of 13 items ticked | Open: reproducible base, Everyday on image, sidebar with rollback, Calamares path, checksum and signature gate. v2.0.0-alpha.1 was published anyway. |
| MP-03 | Phase 2 identity and documentation | In progress | ROADMAP Phase 2: 4 of 7 ticked | Open: metadata, templates, governance, topics; stale claims; strict docs build (a strict build passed per `CHECKPOINT-PR19-REVERIFY.md`). |
| MP-04 | Phase 3 integration specification | In progress | ROADMAP Phase 3: 5 of 7 ticked | Open: schema implementation and security review. |
| MP-05 | Phase 4 concept UI and Gate Menu | In progress | ROADMAP Phase 4: 3 of 6 ticked | Open: full mockup matrix and AI, installer, failure states. |
| MP-06 | Phase 5 optional AI-native layer | In progress | ROADMAP Phase 5: 4 of 6 ticked | Open: per-package coverage; checkpoint. Offline mock only. |
| MP-07 | Phase 6 hardening and release | In progress | ROADMAP Phase 6: 11 of 18 ticked | Open: relaxed digest pins, WebSocket hardening, OTA rollback, signed ISO, hardware matrix, Secure Boot, checkpoint 6. |
| MP-08 | Checkpoints 0-6 approved by the maintainer | Not started | `docs/checkpoints/LOG.md`: only A has a recorded approval | |
| MP-09 | ISO breakdown I0-I9 | In progress | `docs/ROADMAP.md` table: I1 done for CI proof; I2 scripted only; I3 rendering unverified; I4 study only; I5-I7 manifests only; I8 offline mock; I9 not started | |

### 6.3 Ultra AI prompt phases

The "Ultra AI prompt" text is **source not found in repo**. The repository holds the Ultra AI contract and offline prototype below.

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| UA-01 | Ultra AI contract: UI-spec and connector schemas | Done | `schemas/ui-spec.schema.json`, `schemas/connector-manifest.schema.json`; `docs/ai-native/SPEC.md` | |
| UA-02 | Native renderer, preview, accept, revert, local policy gate, audit log | Done | `gateos_manager/ai_native/policy.py`; `tests/test_ai_native_policy.py`; `scripts/demo-ai-native.py` | In-memory audit log. |
| UA-03 | Ultra AI MCP server (offline mock) | Done | `ultra_ai_mcp/server.py`; `tests/test_ultra_ai_mcp.py` | |
| UA-04 | Real AI backend, connector execution, generated web-app sandbox | Not started | `docs/ai-native/SPEC.md` "Prototype boundary"; `ultra-ai` placeholder | |
| UA-05 | Ultra AI on the ISO | Not started | `docs/ROADMAP.md` I8: "nothing on the ISO" | |

## 7. Owner's newer requests

Updated 2026-12-20 after PRs #20 to #32. "Merged" means the change is on `main`; it does not mean the behaviour was proven on a booted ISO unless the Evidence column says so.

### 7.1 Request 1: finish stuck phases with agents

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| N1-01 | Agents exist to take the stuck work | Done | `.github/agents/` (25 files) | |
| N1-02 | Stuck phases worked in parallel, one branch and PR each | Done | PRs #23 to #32 | Each agent had its own worktree and files; merges went through PRs. |
| N1-03 | Owner approval to finish the work without asking | Done | Owner message, 2026-12-20 | |

### 7.2 Request 2: this file

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| N2-01 | Plan versus reality ledger named `plane-stauts.md` | Done | `plane-stauts.md` in the repository root (this file), linked from `README.md` | First merged as `docs/plan-status.md` (PR #24), which now points here. The owner could not see it before, because it sat in an unmerged PR. |
| N2-02 | Copy of the source prompt at `docs/prompts/PROMPT.md` | Not started | none | Skipped on purpose: it would publish the full private prompt on the public docs site. |

### 7.3 Request 3: environment brand names

**Naming inconsistency, flagged and not changed:** `StageHubMedia-Environment` has no hyphen between `StageHub` and `Media`. The other six names follow `Brand-Domain-Environment`. A consistent form would be `StageHub-Media-Environment`.

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| N3-01 | Stream-Everyday-Environment | Done | `examples/environments/everyday.yaml` `metadata.brand`, `menus/everyday/menu.json` `meta.brand` (PR #25) | |
| N3-02 | StickBox-Gaming-Environment | Done | same pattern, `gaming` | |
| N3-03 | Lab-Development-Environment | Done | same pattern, `dev` / `menus/development` | |
| N3-04 | Studio-Design-Environment | Done | same pattern, `design` | |
| N3-05 | StageHubMedia-Environment (hyphen inconsistent) | Done | same pattern, `media` | Spelling kept as given; a test pins it. Owner to confirm. |
| N3-06 | Sentinel-Security-Environment | Done | same pattern, `security` | |
| N3-07 | Office-Business-Environment | Done | same pattern, `business` | |
| N3-08 | Manifests re-signed after the edit | Done | 7 `*.yaml.sig` regenerated; `verify()` returned True for the committed bytes | |
| N3-09 | API and UI show the brand | In progress | `/environments` returns `brand`; `gateos_manager/ui/env_list.py` shows it | Gate Menu QML header does not show it yet. |

### 7.4 Request 4: copyright headers from `Copy.text`

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| N4-01 | Tool that adds the banner per file type without breaking files | Done | `tools/headers/apply_headers.py`, `tools/headers/copy.txt`, `tests/test_apply_headers.py` (50 tests), `docs/headers.md` (PR #31) | Skips JSON, signatures, signed manifests, keys, generated `site/`, lockfiles, `LICENSE`, pinned files. |
| N4-02 | Banner applied to every eligible file | In progress | Dry run: 512 files to change, 334 skipped, 0 errors; temp-copy apply kept Python compiling, YAML/TOML parsing and the test suite unchanged | Applied in its own PR after the other PRs merge, to avoid conflicts. |
| N4-03 | Banner wording versus the open-source licence | Stuck | `Copy.text` says "All rights reserved"; the repository is GPL-3.0 | Applied exactly as the owner gave it. The owner should confirm the wording. |
| N4-04 | Part A commit attribution, Part B page footers | In progress | `.github/workflows/commit-attribution.yml` runs on every PR | Footers not started. |

### 7.5 Request 5: GitHub Packages for add-ons

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| N5-01 | Add-ons exist to publish | Done | `addons/kodi/skin.gateos/`, `addons/kodi/service.gateos.bridge/` | |
| N5-02 | Workflow that builds and publishes the add-ons | Done | `.github/workflows/packages.yml`, `scripts/packages/build_addons.py`, `docs/packages.md` (PR #28) | Reproducible zips; ORAS push to `ghcr.io/ultra-cube/gate-os/addons/<id>`. |
| N5-03 | Packages visible on the GitHub page | In progress | Publishing runs only on a `v*` tag; no tag has been pushed since the workflow merged | Next tag publishes them. Then each package must be set to Public in the GitHub UI (owner step). |
| N5-04 | Kodi runtime test of the zips | Not started | none | |

### 7.6 Request 6: the interface

The owner stated on 2026-12-20 that the intended interface is the Deepin Desktop Environment, built on a copy of [linuxdeepin/dde-launcher](https://github.com/linuxdeepin/dde-launcher).

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| N6-01 | Gate Menu applet failed to load on the ISO | Done (fix merged) | CI run 119 screenshot `02-menu-everyday.png`: "main.qml:22:30: unsupported type QKeySequence"; fix in PR #30 | Not yet proven by a new ISO screenshot. |
| N6-02 | Research and plan for a Deepin dde-launcher based interface | Done | `docs/design/deepin-interface.md`, `docs/design/deepin-interface-tasks.md` (PR #32) | Recommends a staged fork. dde-launcher is Qt5/DTK5; noble has `libdtkwidget-dev` 5.5.48, but `dde-daemon` and other DDE services are not packaged for noble. |
| N6-03 | Fork of dde-launcher under the org and CI build probe on noble | Not started | none | Owner decisions in `docs/design/deepin-interface.md` (fork location, Ubuntu vs Debian 13 base, ISO size over 2 GiB). |
| N6-04 | Gate-OS interface running on the DDE launcher with screenshot gates | Not started | none | |

### 7.7 Request 7: device drivers and firmware

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| N7-01 | pciutils and usbutils in the image | Done | `iso/config/package-lists/base.list.chroot` | |
| N7-02 | Detection backend: lspci, lsusb, hwdata, ubuntu-drivers, fwupd/LVFS | Done | `gateos_manager/drivers/`, `schemas/drivers-inventory.schema.json`, `tests/test_drivers.py` (PR #26) | Fixtures are hand-written in the real formats; not run on real hardware. |
| N7-03 | CLI `gateos drivers list/check/apply` and API routes | Done | PR #26 | `apply` is a dry run unless `--yes`; non-free drivers need `--allow-nonfree`. |
| N7-04 | fwupd and ubuntu-drivers-common in the ISO | Not started | not in package lists | Size not measured. |
| N7-05 | UI for drivers and firmware | Not started | none | |

### 7.8 Request 8: in-system updates

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| N8-01 | Check against the signed manifest published on GitHub | Done | `gateos update check` (PR #27), manifest from the `release-manifest` branch, Ed25519 verified | |
| N8-02 | Version compatibility check | Done | `gateos_manager/semver.py`, `compat`/`blockedFrom`/`maxUpgradeFrom` in `schemas/releases-manifest.schema.json` | |
| N8-03 | Modes: manual, notify (default), auto, and a per-update choice | Done | `gateos update mode`, `gateos update choose`; systemd timer `gateos-update-check.timer` | |
| N8-04 | Staging, verification before apply, rollback | In progress | `gateos_manager/updates.py` | The apply backend hook `/usr/lib/gateos/update-apply` is not shipped yet. |
| N8-05 | Update badge in the Gate Menu | Not started | data exists at `/update/status` | |
| N8-06 | Release signing key | Stuck | Secret `RELEASE_SIGNING_KEY` not set; nightly now publishes unsigned with a notice (PR #23) | Owner step. |

### 7.9 Request 9: GitHub page docs and settings

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| N9-01 | About description and website | Done | Repository settings | |
| N9-02 | Topics | Done | 12 topics set 2026-12-20 | |
| N9-03 | Community health files | Done | Community profile reports 100% | |
| N9-04 | Labels | Done | `area:*`, `needs-owner`, `stuck` added | |
| N9-05 | Branch protection on `main` | Done | PR required; checks `lint-and-validate`, `Build documentation`, `api-tests`; no force-push or deletion | |
| N9-06 | Delete branch on merge, vulnerability alerts, automated security fixes | Done | Repository settings | |
| N9-07 | Discussions | Done | enabled | Categories not reviewed. |
| N9-08 | Pages site up to date | In progress | `gh-pages` last deployed 2026-03-06 | No deploy workflow found. |

### 7.10 Request 10: branches

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| N10-01 | Review every branch against `main` | Done | `docs/review/BRANCH-CLEANUP.md` (2026-12-20 section) | |
| N10-02 | Delete merged and unused branches | Done | 7 branches removed; tips recorded with restore command | `release-manifest` and `gh-pages` kept as data branches. |
| N10-03 | Branch model documented with a diagram | Done | `README.md` section "Branch model" | |
| N10-04 | Dependabot PR #22 | In progress | Rebase requested | |

## 8. ISO, CI and security items not tied to one prompt

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| X-01 | ISO builds from `iso/` and boots on BIOS and UEFI | Done | CI runs 46300700094, 46437480171, 46511309433; run 100 | |
| X-02 | Scripted install then boot from disk | Done | run 46511309433 and run 100 | |
| X-03 | Live session desktop renders (not black) | Done | `docs/images/live-desktop.png`; `scripts/ci/screen_stats.py` gate (exit 16 below 20% lit); run 47094295711 | Recorded in `docs/GATE-MENU-EVIDENCE.md`. |
| X-04 | Gate Menu probe: installed, in panel, 7 menus, `qml-errors 0` | Done | `docs/GATE-MENU-EVIDENCE.md`; run 100 per `docs/AUDIT-SHELL.md` | |
| X-05 | Image SBOM | Done | SPDX 2.3, 1,174 packages | |
| X-06 | API auth, OIDC, plugin signatures, container isolation defaults | Done | `docs/AUDIT.md` security table; `tests/test_auth.py`, `tests/test_security_c2_*.py` | Not verified on a running system (AUDIT). |
| X-07 | Digest pin enforcement on the live image | Not started | `CHANGELOG.md` alpha.1: pinning "still relaxed"; `gateos-api.service` | |
| X-08 | WebSocket token out of the query string | Not started | `docs/AUDIT.md` backlog item 8 | |
| X-09 | Reproducible build with pinned archive snapshot | Not started | `TODO.md` "Next" | |
| X-10 | ISO `SHA256SUMS` signature | Stuck | R-07 | |
| X-11 | Whole-repository `ruff` clean | Not verified | `CHECKPOINT-PR19-REVERIFY.md`: 48 pre-existing findings reported earlier; later "ruff clean" claimed in P0 line 31 | Conflicting records. |
| X-12 | Version scheme: tags to `v1.3.0` then `v2.0.0-alpha.N`, `pyproject.toml` | Done | `docs/AUDIT.md` "Version"; `tests/test_version_single_source.py` | |
| X-13 | ADR-0002 and ADR-0003 acceptance | Stuck | both "Proposed" in `docs/decisions/` | `TODO.md` lists "Accept or amend ADR-0003" as a human decision. |

## 9. Process and documentation items

| ID | Item (as specified, source) | Status | Evidence | Notes |
|---|---|---|---|---|
| D-01 | One roadmap, one changelog, one task board | Done | `docs/ROADMAP.md`, `CHANGELOG.md`, `TODO.md`; archive in `docs/archive/` | |
| D-02 | Documents agree with each other | In progress | `docs/release/DECISIONS.md` D4 "deferred" versus `docs/qa/menu-verification.md` "code done"; `docs/checkpoints/LOG.md` stale statuses | Differences listed in section 13, question 8. |
| D-03 | `mkdocs build --strict` passes | Done | `CHECKPOINT-PR19-REVERIFY.md` (113 pages) | Recorded, not re-run. |
| D-04 | `markdownlint-cli2` in CI | Done | `.github/workflows/ci.yml` lines 38-41; `.markdownlint-cli2.yaml` | |
| D-05 | Review documents refreshed | Not started | `docs/review/*` describe commits from 2026-11 | |

## 10. Prompt copy and docs build

- **`docs/prompts/PROMPT.md`: not copied.** The copy was conditional on passing lint and on not editing `mkdocs.yml`. Lint alone is solvable: the prompt has 17 unlabelled code fences (MD040) and would need `docs/prompts/**` added to `ignores` in `.markdownlint-cli2.yaml`. The blocker is publication. `mkdocs.yml` `exclude_docs` does not list `docs/prompts/`, so the 88 KB file, which includes the owner's Devin session notes and Arabic instructions, would be built into the public site, and `exclude_docs` cannot be changed under the task rules. No lint config was changed. The source stays untracked in the worktree root as `.prompt-source.md` (and `.copy-source.txt`). Neither should be committed as is, because `markdownlint-cli2 "**/*.md"` in `ci.yml` may pick up `.prompt-source.md`.
- **mkdocs strict:** this file and any file under `docs/prompts/` are not in the `nav` of `mkdocs.yml`. MkDocs 1.6 reports pages missing from `nav` at INFO level by default. `mkdocs.yml` has no `validation:` block that raises it, so `--strict` is not expected to fail. This was not run. The page would still be published on the public site, because `exclude_docs` in `mkdocs.yml` lists only `/README.md`, `/design/README.md` and `archive/`. Excluding it needs an `exclude_docs` edit in `mkdocs.yml`, which this task must not make.

## 11. Summary counts per status

Counts come from the ID rows in the tables of this file, grouped by the top-level section they sit in.

| Section | Done | In progress | Stuck | Not started | Not verified | Rows |
|---|---|---|---|---|---|---|
| 1. Standing facts: releases, CI and owner decisions | 5 | 1 | 5 | 5 | 3 | 19 |
| 2. PROMPT 5: Gate Shell v2 (P5, lines 157-392) | 22 | 45 | 3 | 28 | 15 | 113 |
| 3. PROMPT 6: seven environment menus (P6, lines 394-767) | 18 | 33 | 2 | 19 | 12 | 84 |
| 4. PROMPT 7: attribution, footers, copyright headers (P7, lines 768-971) | 12 | 2 | 2 | 8 | 2 | 26 |
| 5. Notes block and Devin status (P0, lines 1-159) | 9 | 4 | 1 | 0 | 2 | 16 |
| 6. Gate Menu 15 requirements, earlier phases and Ultra AI | 5 | 16 | 1 | 6 | 2 | 30 |
| 7. Owner's newer requests | 33 | 7 | 2 | 7 | 0 | 49 |
| 8. ISO, CI and security items not tied to one prompt | 7 | 0 | 2 | 3 | 1 | 13 |
| 9. Process and documentation items | 3 | 1 | 0 | 1 | 0 | 5 |
| **Total** | 114 | 109 | 18 | 77 | 37 | 355 |

## 12. Stuck and needs the owner

| # | Item | Why it is stuck | Decision needed |
|---|---|---|---|
| 1 | Signing key owner and creation (R-07, R-09, X-10, N8-07) | Without `RELEASE_SIGNING_KEY` the nightly now publishes unsigned with a notice (PR #23); the updater cannot verify real releases | Who creates and holds the Ed25519 key; or accept unsigned nightlies (PR #23). |
| 2 | alpha.2 pre-release or full release (R-03) | `docs/release/DECISIONS.md` D1 and the owner's list disagree | Confirm D1 or change it. |
| 3 | Notes-only Releases for 6 old tags (R-04, R-05) | Needs the updater test first | Confirm D2 and allow the test to be written. |
| 4 | `LICENSE` text versus `GPL-3.0-or-later` (R-11, P7-21) | `LICENSE` does not clearly grant later versions | Choose `GPL-3.0-only` or `GPL-3.0-or-later`. Blocks all headers. |
| 5 | Header template (P7-22) | `Copy.text` says "All rights reserved"; P7 version has a License line | Choose one template. |
| 6 | Gate Menu does not open from its shortcut on the ISO (P5-13, P5-120) | Runs 99 and 100 failed; no run after `27a54f6` is recorded | A fresh ISO run, or a person at a VM, to confirm. |
| 7 | App launch from tiles (P6-30) | No user-session helper | Pick the session credential and launch design (`docs/release/DECISIONS.md` D4, GM-15). |
| 8 | Live page location (GM-R15) | Not in the repo | Give the repository or URL, or say build it here. |
| 9 | Deepin DDE (P5-64) | No supported signed Ubuntu 24.04 package source | Keep Plasma, or approve a separate DDE study with a vetted source. |
| 10 | ADR-0002 and ADR-0003 are Proposed (X-13) | No acceptance recorded | Accept or amend. |
| 11 | Master Prompt A/B and Ultra AI prompt texts (section 6) | Not in the repo | Provide the files, or confirm the Steel Gate ROADMAP is their record. |

## 13. Open questions

1. Is `StageHubMedia-Environment` the intended spelling, or should it be `StageHub-Media-Environment`?
2. Should the brand names replace the current environment names everywhere (menus, manifests, simulator, Arabic glossary), or appear only as display subtitles? Manifest signatures need regenerating if manifests change.
3. Which GitHub Packages type for the Kodi add-ons: OCI image in the Container registry, or a zip attached to a release? Kodi has no native GitHub Packages type.
4. Should the in-system updater apply updates automatically, ask the user, or offer both as a setting? What is the compatibility rule (minimum installed version, channel, or Ubuntu base)?
5. Which drivers and firmware sources are allowed: only Ubuntu archive and LVFS, or also vendor repositories? How should proprietary drivers be handled under Secure Boot?
6. Is the 1.5 GB ISO target in P5 §7.6 still wanted? CI enforces 3.0 GiB for squashfs and 2 GiB per release asset.
7. Does the owner want the `menu.env_tap_behavior = browse or switch` setting? The schema currently allows `browse` only.
8. Which docs are authoritative where they disagree: `docs/release/DECISIONS.md` D4 says the session credential is deferred, while `docs/qa/menu-verification.md` lists the credential plumbing as code done. Is the session credential still open?
9. `.github/CODEOWNERS` names teams `core-maintainers`, `docs-team`, `engineering`, `devops`; P7 asked for `@Fadhel-SH @Ultra-Cube/ultra-zone`. Which is right, and do those teams exist?
10. Two seccomp profiles (`profiles/seccomp/gateos-default.json`, `gateos-security.json`) appear modified in this worktree before this task started. Are those changes intended?
11. Should the branch review (`docs/review/BRANCH-REVIEW.md`) be refreshed now that PR #19 is merged and new branches exist?
