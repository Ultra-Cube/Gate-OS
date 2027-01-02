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

# Menu verification checklist (Gate Shell v2)

Evidence rule: a phase is *done* only with automated tests **and** screenshots
from the real ISO in QEMU (`docs/qa/screens/`). Anything not yet run is marked
**UNVERIFIED**.

## E0 — common frame (this branch)

| Check | Status | Evidence |
|---|---|---|
| Schema v1.1 validates all 7 menu.json | code done, CI pending | `tests/test_menu_schema.py` + local ajv draft-2020-12 run: all 7 OK |
| EnterButton 7-state machine unit tests | code done, CI pending | `tests/test_menu_enter.py` |
| Provider contract (5 states, consent, cache, no-poll) | code done, CI pending | `tests/test_menu_providers.py` |
| Override overlay merge | code done, CI pending | `tests/test_menu_model.py` |
| Per-env sections/controlStrip/providers (E1–E7 data) | code done | `menus/*/menu.json` v1.1; ajv-validated |
| QML compiles on target Qt | **UNVERIFIED** (no Qt locally) | needs QEMU/CI qml lint |
| Plasmoid renders new frame in ISO | **UNVERIFIED** | `gateos-gate-menu-probe` + screenshots |
| Full-screen overlay | Host wiring added; **UNVERIFIED on ISO** | `main.qml` uses `PlasmaCore.Dialog` with `FullScreen` location; `Meta+Alt+G` is routed through the applet's expanded state; needs target Plasma/QML validation and screenshot |
| App launch | **Implemented (GM-15), not yet verified on ISO** | Tile activation calls `ControlApiClient.launchDesktop`, then `POST /menu/launch`, then `gateos_manager/menu/launch.py` (id validated, resolved from XDG application dirs, fixed argv via `kioclient5 exec`, `gio launch` or `gtk-launch`, no shell). Tests: `tests/test_menu_launch.py`. **Open risk:** the system API runs as `gateosd` without the interactive session bus, so a launch served by that instance may fail; the call must reach a per-user API instance (`session.json`). Needs a QEMU run |
| Setting `menu.env_tap_behavior` (P5-20, P6-07) | **Implemented, not yet verified on ISO** | `settings.env_tap_behavior` (`browse` default, `switch`) in `menu.json`, read from the running environment's menu; `tapEnvironment()` in `GateMenu.qml`. `switch` opens the normal confirmation sheet. No shipped menu sets it yet. Tests: `tests/test_menu_ux_settings.py` |
| Update badge in the Gate Menu (N8-05) | **Implemented, not yet verified on ISO** | `ControlApiClient.getUpdateStatus()` (`GET /update/status`) on menu open, dot and text in `BottomRegion.qml`, click emits `actionRequested("update-open", version)`. The host (`main.qml`) only logs that action today. Arabic strings are machine drafts awaiting native review. Tests: `tests/test_menu_ux_settings.py` |
| Super key opens the Gate Menu (P5-11) | **Implemented, not yet verified on ISO** | Plasmoid `X-Plasma-Provides: org.kde.plasma.launchermenu`; `etc/xdg/kwinrc` restates the `ModifierOnlyShortcuts` Meta binding; `gate-menu-seed.sh` removes the stock Kickoff widget after Gate Menu is in the panel (existing sessions that already ran the seed keep Kickoff and need it removed by hand). Tests: `tests/test_menu_ux_settings.py` |
| EnterButton states visible on ISO | **UNVERIFIED** | screenshots idle/active/failed/not_installed |
| Menu/provider/enter-state API endpoints | code done, CI pending | `tests/test_menu_api.py` (7 envs, dev→development mapping, 404s, placeholder invariants, builtin refresh) |
| Built-in provider runtime (clock/system/ports/git/containers/mpris/media-session/waydroid/kodi/security-net/lab/audit) | code done, CI pending | `tests/test_menu_providers_builtin.py`; menus flip to `builtin`/`external` only for implemented ids; binding-path resolution regression test included |
| Provider data path QML→API→tile | code done, **UNVERIFIED on ISO** | `ProviderRuntime.qml`, `fetchProvider`, MenuTile live binding + `SectionsView.sectionItems` (provider `items` override static section items); needs API token plumbing (see DECISIONS) |
| Keyboard spatial navigation | code done, **UNVERIFIED on ISO** | `KeyNavigation` in GroupView (grid wrap + shelf, RTL-aware); gamepad still UNVERIFIED |
| Static shell checks | passing locally | `node scripts/qa/menu-static-checks.mjs` — host-agnostic, qmldir, a11y names, no exec, inert menu data, provider status pairs |
| EditMode (pin/hide/reorder/collapse, live preview, save) | code done, CI pending | `EditSheet.qml`, `GateMenu` edit state, `POST /overrides/preview` + `PUT /overrides`; `tests/test_menu_api.py` preview/GET cases; **UNVERIFIED on ISO** |
| API session credential for desktop | code done, **UNVERIFIED on ISO** | `gateos-api.service` ExecStartPost chgrps token to group `gateos` (0640); `85-gateos-api-session.sh` writes `~/.config/gateos/session.json`; `ControlApiClient._loadSession` consumes it; Kodi bridge falls back to the same sources |

## S6 — upstream-untouched (this branch)

| Check | Status | Evidence |
|---|---|---|
| Manifest v2 schema + everyday/media examples | code done | `environment-manifest-v2.yaml`, `examples/upstream/*.v2.yaml` |
| Contract smoke scripts (9) | skeleton, run on ISO | `tests/contracts/*_smoke.py` (exit 2 = UNVERIFIED) |
| Ownership-scan script | code done | `scripts/check-upstream-ownership.sh` |
| Update pipeline doc | written | `docs/architecture/UPSTREAM-UPDATES.md` |
| Real upstream versions/digests pinned | **UNVERIFIED** — refs are placeholders pending channel audit | manifests marked UNVERIFIED |

## S7 — Kodi skin + bridge (this branch)

| Check | Status | Evidence |
|---|---|---|
| `skin.gateos` + `service.gateos.bridge` add-on skeletons | skeleton | `addons/kodi/` — XML metadata + bridge service stub |
| Kodi launches as Media shell-host on ISO | **UNVERIFIED** | needs QEMU run |
| Bridge lists envs / launches external app | **UNVERIFIED** | `default.py` stub, untested |

## Screenshot matrix (target, generated by script — see `scripts/`)

`scripts/qemu-menu-shots.sh` requests the live desktop, Everyday, each of the
seven environment shortcuts, a best-effort search state, and the closed-menu
frame from the ISO under both BIOS and UEFI. Its CI step now fails if a required
PNG/PPM capture is missing, empty, malformed, dimensionally inconsistent, or
effectively black (less than 1% lit pixels according to
`scripts/ci/screen_stats.py`). It checks
PNG integrity and PPM screen statistics without adding dependencies. This
workflow change remains **UNVERIFIED** until a run completes the capture step.

**What a passing gate proves:** QEMU produced a complete set of structurally
valid, non-black frames at matching resolutions. It is not a UI oracle: it does
not identify Gate Menu, confirm that the requested environment/state is
visible, or distinguish Gate Menu from another lit screen (for example Plasma
search). Review the uploaded screenshots for those claims and retain
QEMU/runtime checks such as the menu probe and visual needles. A green capture
gate alone must not be reported as proof that Gate Menu rendered.

**Observed (CI run 87):** the uploaded UEFI install-proof frame is 1280×800
with 0.00% lit pixels at the `screen_stats.py` threshold. It is not a menu
screenshot or evidence that the desktop rendered. See
[the workflow run](https://github.com/Ultra-Cube/Gate-OS/actions/runs/47478563389).

**Observed (CI run 89):** the new BIOS and UEFI screenshot jobs reached the
capture step but failed when QEMU 8 rejected the nonstandard `ctrl_l` QMP
keycode. The BIOS boot probe also recorded a Qt 5 runtime error in
`EnterButton.qml` (`Rectangle` has no `contentItem` property). Separately, the
boot probe's PPM stats reported 100% lit while its PNG artifacts measured
0.02% (desktop) and 0.00% (menu); the direct QMP PNG output was black. The
current worktree uses QEMU PPM captures, converts those pixels to PNG, rejects
trailing PPM data, and fixes the QMP keycode and QML property error. All fixes
still need a new real-ISO run. See
[the workflow run](https://github.com/Ultra-Cube/Gate-OS/actions/runs/47481200762).

**Observed (CI run 91):** ISO build, BIOS/UEFI boot proofs, and BIOS/UEFI
install proofs completed, but both menu screenshot jobs failed their black-frame
gate. The live-session probe reported `SearchBar.qml:16:12: Duplicate signal
name`, caused by explicitly declaring `queryChanged` and `scopeChanged` for
properties that already generate those change signals. The source now uses
`searchText` and `searchScope` while preserving the explicit signals' payloads;
focused static regression coverage was added. This fix still needs a new
real-ISO run. See
[the workflow run](https://github.com/Ultra-Cube/Gate-OS/actions/runs/47533586060).

**Observed (CI run 93):** the ISO built and the installed artifact check passed,
but BIOS and UEFI boot probes reported
`GateMenu.qml:1140:33: Cannot assign to non-existent property "query"`.
Both screenshot jobs then rejected effectively black frames; they do not prove
that the Gate Menu rendered. The current source binds `menu.searchQuery` to
`SearchBar.searchText`, now an alias of the input text, and adds a static
binding regression test. This fix still needs a fresh real-ISO run. The
`docs/releasing.md` code fence and cross-repository reference were corrected
after merging the latest `main`; the strict documentation build
(`uv run --frozen --extra docs mkdocs build --strict`) now passes. See
[the workflow run](https://github.com/Ultra-Cube/Gate-OS/actions/runs/47574560041).

**Observed (CI run 94, commit `5a6b52f`):** BIOS and UEFI boot probes passed,
and both reported the Gate Menu applet installed, in-panel, and exposing seven
menus. The menu screenshot step failed on both firmware paths because QML read
`menu.current.header.estimate` while `menu.current` was null. After guarding
that access and explicitly binding Repeater indices, ISO run 97 reported
`qml-errors 0` in both firmware paths. The screenshot validation still failed
on intermittent/too-dark captures; see the current harness update and
[workflow run 97](https://github.com/Ultra-Cube/Gate-OS/actions/runs/47607604373).

**Current feature-branch update (ISO run 99):** the boot probe reported zero
QML errors before menu interaction. BIOS/UEFI boot and install proofs and the
ISO build all passed. Direct artifact inspection showed a rendered wallpaper
and panel, but no visible Gate Menu launcher; the panel click changed only
0.27% of pixels (cursor movement), and the overlay did not open. Run 99
therefore does **not** verify menu rendering. The local QEMU capture now waits
for a painted desktop, sends the seeded Meta+Alt+G shortcut after session
readiness, and requires a visible frame that differs from the desktop baseline.
Runtime inspection also found optional QML values and provider/icon binding
warnings; their local fixes have static regressions. This updated capture
awaits a new ISO run.

**ISO run 100 (commit `6dc91a8`):** build, BIOS/UEFI boot markers, and both
scripted disk installs passed. The screenshot jobs failed on both firmware
paths: the desktop rendered, but Meta+Alt+G did not open Gate Menu after 36
probes. The UEFI baseline artifact shows only the default Kickoff launcher;
the seeded Gate Menu widget is not visibly rendered. Thus, widget presence in
Plasma's panel API and zero QML errors do not prove a usable launcher. The
plasmoid now declares its global shortcut through `Plasmoid.globalShortcut`
in QML at load time; run 101 must verify that the shortcut opens the actual
fullscreen menu on BIOS and UEFI before this gate can pass. See [run
100](https://github.com/Ultra-Cube/Gate-OS/actions/runs/47615362407).

Tile long-press enters EditMode and suppresses its paired click. A 48 dp
launcher button also opens the menu on an upward swipe that begins on the
button; this is not yet a system-wide bottom-edge gesture. Static regression
checks cover these paths. Real touch input behavior remains **UNVERIFIED**.

The script does **not** yet cover the full matrix below; in particular it does
not switch theme, locale, viewport, or EnterButton state.
7 environments × {dark, light} × {LTR, RTL} × {1024×600, 800×1280, 1920×1080}
× states {idle, switching, active, failed, not_installed} + Everyday EditMode.
Store reviewed screenshots under `docs/qa/screens/`. The CI artifact is raw
capture evidence and still requires human/runtime UI verification.

## Manual device checklist (real hardware — not tested)

- [ ] Touch: tap targets ≥48 dp, swipe-up opens menu, long-press edit mode
- [ ] Gamepad: D-pad nav + focus ring in Gaming/Media
- [ ] Tablet-mode auto-detect + auto-rotation
- [ ] On-screen keyboard on text focus
- [ ] Arabic RTL mirrored rail + shaping

## Known gaps carried into E1–E8

- ~~`sections`/`controlStrip` content per environment~~ done (E1–E7 data)
- ~~Provider runtime~~ mostly done: builtin providers live incl. MPRIS, Waydroid, Kodi JSON-RPC, security-net/lab, weather (Open-Meteo), media-server (Jellyfin), games-continue (local), and all six Odoo business providers (JSON-RPC, consent+config gated, model choices UNVERIFIED pending live audit); only asset-export/design-render/ultra-ai remain `placeholder` (need render/AI backends)
- ~~Squircle icon pipeline (S5/E5)~~ done: per-env tinted squircles generated under `shell/gate-menu/icons/squircle/` (open-licensed sources + license records), wired into `MenuTile`/`GroupView`/`GateMenu` via `squircleUrlFor()`; visual check still needs ISO screenshots
- ~~Upstream adapters + contract tests + ownership-scan CI~~ partially done (manifest v2 + examples + scan wired into `build-iso.yml` chroot step; contract smokes still need ISO run)
- Kodi skin + bridge (S7/E3) — bridge corrected to port 8088 / `x-token`; still needs a session-visible token source (same blocker as the plasmoid)
- Switch UX forced-failure rollback proof on ISO (S8)
- ISO size ≤1.5 GiB budget + on-demand env bundles
- ~~API token for the desktop session~~ plumbing done (group-shared token + per-user session.json + QML/Kodi consumers); still **UNVERIFIED on ISO** until a QEMU boot confirms the plasmoid reaches the API
