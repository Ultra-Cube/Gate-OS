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

# Gate Menu / Shell-UI Implementation Plan

- **Document type:** implementation plan (planning artifact, not a status report)
- **Date:** 2026-11-28
- **Author role:** gate-menu / shell-ui planner
- **Scope:** the Gate Menu component (full-screen + popup launcher, environment sidebar, taskbar,
  tiles, search, icon set, tests) and everything required to make `menu.json` the single source of
  truth for both the shipped shell and the web "Live" simulator.
- **Reading rule:** every section is tagged **VERIFIED** (read from this repository, with paths) or
  **PROPOSED** (design produced by this plan, not yet in the repo). Nothing in the PROPOSED half is
  implemented. No existing file was modified to produce this document.

## 1. Method and evidence base

Files read for the inventory (all paths relative to the repository root):

| Area | Files read |
| --- | --- |
| Design concept | `docs/design/index.html`, `mockup.css`, `tokens.css`, `tokens.json`, `README.md` |
| UI/UX prose | `docs/ui-ux/gate-menu.md`, `docs/ui-ux/branding.md`, `docs/ui-ux/desktop-integration.md` |
| Decisions | `docs/decisions/ADR-0002-i0-base-stack.md`, `ADR-0001-ubuntu-wayland-installer.md` (title only) |
| RE findings | `docs/re/findings/s1-web-os-simulators.md`, `s2-closed-web-os-sims.md`, `s10-shell-customization.md`, `s9-gateos-v1-builder.md` |
| Architecture | `docs/architecture/INTEGRATION.md`, `architecture/environments.md`, `architecture/schemas/environment-manifest.schema.yaml` |
| Environments | `docs/environments/manifest-authoring.md`, `docs/environments/security.md`, `examples/environments/*.yaml` |
| Schemas | `schemas/ui-spec.schema.json`, `schemas/connector-manifest.schema.json`, `gateos_manager/manifest/schemas/environment-manifest-v{0.2.0,1.0}.yaml` |
| UI code | `gateos_manager/ui/{__init__,api_client,app,env_list,status_bar,switch_button,tray,dde_panel,shell_adapter}.py` |
| Assets | `assets/` (one file: `logo.svg`) |
| Build / CI | `iso/config/package-lists/*.list.chroot`, `.github/workflows/{ci,docs-and-design,build-iso}.yml`, `scripts/validate-manifests.sh` |
| AI contract | `docs/ai-native/SPEC.md`, `gateos_manager/ai_native/policy.py` (header) |
| Licensing | `docs/LICENSES-AND-THIRD-PARTY.md` |
| Process | `docs/ROADMAP.md`, `.markdownlint.yaml`, `mkdocs.yml` |

External license checks performed for section 8 (fetched from upstream, see that section for results).

## 2. VERIFIED — requirement-by-requirement inventory

Legend: **ARTIFACT** = a machine-readable or executable artifact exists; **PARTIAL** = an artifact
exists but covers only part of the requirement; **PROSE** = written specification only; **NONE** =
nothing in the repository.

| # | Requirement | Status | Evidence |
| --- | --- | --- | --- |
| 1 | Component technology decision | PROSE | `ADR-0002` L38–L45 picks Plasma Look-and-Feel + plasmoid(s), status "Proposed — pending CHECKPOINT"; `gate-menu.md` L21 still lists the ADR as missing; `ROADMAP.md` L50 "Shell technology ADR and two proof-of-concepts" unchecked; zero `.qml` files and zero plasmoid `metadata.json` in the tree |
| 2 | Seven-environment sidebar, hamburger, browse-only | PARTIAL | `docs/design/index.html` L11–L24: static `<aside class="sidebar">` with the seven environments (Everyday, Gaming, Development, Design, Media, Security, Business), status dots, always-visible labels. No hamburger collapse, no content swap, no RTL flip logic. Behaviour specified in prose at `gate-menu.md` L22 |
| 3 | Fixed bottom region (user/files/settings/power) | PROSE | `gate-menu.md` L23 and L58 (`bottomZone`). The concept page has only one bottom control, `<button class="back">← Back to main desktop</button>` (`index.html` L23) |
| 4 | `menu.json` menu engine | PROSE + illustrative snippet | `gate-menu.md` L36–L59 contains a ~20-line `jsonc` sketch and L61–L63 names `~/.config/gateos/menu-overrides.json`. `ADR-0002` L41 declares `menu.json` the single source of truth. **No `menu.json` file and no menu schema exist anywhere in the tree** (searched `menu*.json`: no results) |
| 5 | Per-environment visual template | PARTIAL | `docs/design/tokens.json` + `tokens.css` give one accent (`#d9583f`) and three themes (`:root`, `[data-theme="dark"]`, `[data-theme="contrast"]`). There is no per-environment accent, no tile style, no per-environment layout. Template names listed in prose (`gate-menu.md` L25) |
| 6 | Mac-style paged launcher with quick preview | PROSE | `gate-menu.md` L26 only |
| 7 | Unified openly licensed icon set | NONE | `assets/` contains exactly one file, `assets/logo.svg`. `docs/LICENSES-AND-THIRD-PARTY.md` L31 records "Fonts/icons/wallpapers — Branding/UI — Pending per asset". No icon manifest, no license gate in `.github/workflows/ci.yml` |
| 8 | Live tiles + data provider API + Ultra AI hook | PARTIAL | `schemas/ui-spec.schema.json` (`gateos.ui.v1`) already defines tiles with `component` (text/metric/list/calendar/status), `dataBinding` and `actions`, max 24 tiles; `schemas/connector-manifest.schema.json` (`gateos.connector.v1`) defines provider/scopes/privacyClass/Ed25519 signature; `docs/ai-native/SPEC.md` defines the preview → accept → audit policy gate. **Missing:** any provider runtime, polling, caching, offline behaviour, or tile broker |
| 9 | Taskbar (search, task view, pinned, env indicator, clock) | NONE | No taskbar artifact. `docs/design/index.html` L26 has a `topbar` with an eyebrow label and one button. Prose at `gate-menu.md` L29 |
| 10 | Unified search (apps/files/settings/Ultra AI) | PROSE | `gate-menu.md` L30; `s2-closed-web-os-sims.md` recommends a `Ctrl+K` command palette as the primary launcher pattern; `s1-web-os-simulators.md` records the same (Spotlight) |
| 11 | Performance (lazy env load, <100 ms open) | PROSE + reusable harness | Target stated in `gate-menu.md` L31 and L80. `tests/test_perf_switch_latency.py` is an existing wall-clock benchmark harness (dry-run `perform_switch`, target <3 s) that the menu-open benchmark can copy. No `docs/benchmarks/` directory exists |
| 12 | Accessibility (RTL flip, keyboard, gamepad, touch) | PARTIAL | `docs/design/mockup.css` L9 uses `border-inline-end` (logical properties, RTL-safe) and L40 has a `prefers-reduced-motion` block; `tokens.css` L40–L53 provide a high-contrast theme; `.github/workflows/docs-and-design.yml` renders one `mobile-rtl` variant. Nothing for gamepad; nothing for keyboard focus order beyond native HTML |
| 13 | Menu settings app (customize/reorder/reset) | PARTIAL, different product | `gateos_manager/ui/app.py` is a GTK4/Adwaita `Adw.ApplicationWindow` (480×640) containing `EnvListPanel` + `SwitchButton` + `StatusBar` + optional `AppIndicatorTray`. It switches environments; it cannot customize, reorder or reset a menu layout |
| 14 | Screenshot tests: 7 envs × light/dark × RTL/LTR | PARTIAL | `.github/workflows/docs-and-design.yml` job `design-screenshots` runs Playwright 1.49.1 + Chromium over `docs/design` and captures four images (`light`, `dark`, `contrast`, `mobile-rtl`), uploaded as artifacts. There is **no baseline set and no image comparison** — these are evidence screenshots, not regression tests. 4 of the required 28 combinations, and only of the concept desktop page |
| 15 | Parity with the web "Live" page | NONE (blocked) | `s9-gateos-v1-builder.md` L37 (gap G8) and L52–L58: "Live page web simulator: not in this repo"; the addendum states `docs/design/` is "a concept page, not the interactive Live simulator" and asks the maintainer for a pointer. `site/` is only MkDocs build output |

### 2.1 Additional verified facts that constrain the plan

- **Plasma is already in the image.** `iso/config/package-lists/desktop.list.chroot` installs
  `plasma-desktop`, `plasma-workspace`, `plasma-workspace-wayland`, `kwin-wayland`, `kwin-x11`,
  `sddm`, `kde-style-breeze`, `breeze`, `breeze-cursor-theme`, `kde-cli-tools`, `kio-extras`.
  Comment at the top of the file sets a "<= ~3 GiB squashfs" budget.
- **GTK4 is also already in the image.** `iso/config/package-lists/gateos.list.chroot` installs
  `python3-gi`, `gir1.2-gtk-4.0`, `gir1.2-adw-1`, `gir1.2-ayatanaappindicator3-0.1` for the manager.
  No Qt/QML runtime packages are listed yet (no `qml6-module-*`, no `plasma-sdk`) — the Plasma
  packages pull Qt transitively, but the explicit QML modules a plasmoid needs are not declared.
- **Only four of seven environment manifests exist.** `examples/environments/` contains
  `design.yaml`, `dev.yaml`, `gaming.yaml`, `security.yaml`. `everyday`, `media` and `business`
  are missing even though the design concept and the seven-sidebar requirement name them.
- **The manifest category enum cannot express all seven environments.**
  `docs/architecture/schemas/environment-manifest.schema.yaml` restricts
  `spec.profile.category` to `[gaming, dev, design, media, security, custom]` — `everyday` and
  `business` would have to be `custom`. The packaged schema
  `gateos_manager/manifest/schemas/environment-manifest-v1.0.yaml` is a much smaller draft-07
  document that only requires `kind` and `metadata.name`.
- **Manifest validation already runs in CI.** `scripts/validate-manifests.sh` validates
  `examples/environments/*.yaml` against `docs/architecture/schemas/environment-manifest.schema.yaml`
  via `python -m gateos_manager.cli validate`, called from `.github/workflows/ci.yml`. A `menu.json`
  validation step can be added the same way.
- **CI gates that a new component must pass:** `ruff check gateos_manager`, `validate-manifests.sh`,
  `markdownlint-cli2 "**/*.md"`, `yamllint .`, `pytest --cov-fail-under=70`, `pip-audit --strict`,
  Syft SBOM + Grype `--fail-on Critical`. There is no asset/icon license job and no visual-diff job.
- **A toolkit-agnostic shell contract already exists.** `gateos_manager/ui/shell_adapter.py` defines
  the abstract `ShellAdapter` with `on_switch`, `on_switch_start`, `on_env_list_changed`, plus
  `NullShellAdapter` and `CallbackShellAdapter`. `gateos_manager/ui/api_client.py` defines
  `GateOSAPI` with `list_environments()`, `switch_environment(name)`, `health()` against
  `GATEOS_API_URL` with a bearer token. Neither imports GTK.
- **The switch pipeline and its failure contract exist in prose and code.**
  `docs/architecture/INTEGRATION.md` documents the switch sequence, the rollback stage and the
  per-stage targets (auth <250 ms, stop <2 s, profile <500 ms, UI status propagation <250 ms);
  `gateos_manager/switch/orchestrator.py` provides `perform_switch`, and
  `tests/test_switch_failure_shutdown_hook.py` plus `tests/test_switch_orchestrator_enhanced.py`
  already exercise failure paths. The Gate Menu does not need to invent switching, only to drive it.
- **AI output is already classified as untrusted data.** `docs/ai-native/SPEC.md`: "AI proposals are
  untrusted data; Gate-OS renders only approved native components"; the prototype "does not execute
  model code, connector calls, shell commands, filesystem operations, or external network requests".
  The live-tile design in section 7 must not weaken this.

### 2.2 Verdict on the existing GTK4 UI code

**It should be retired as a shell candidate and kept as an administrative tool.** Evidence:

- What it is: `gateos_manager/ui/app.py` builds a 480×640 `Adw.ApplicationWindow` with a header bar,
  a scrolled `Adw.PreferencesGroup` list of environments (`env_list.py`, `Adw.ActionRow` per
  environment with a symbolic icon from a five-entry `_CATEGORY_ICONS` map), a `SwitchButton`
  compound widget, and a `Gtk.ActionBar` status bar polling every 5 s (`status_bar.py` L23).
- What it is not: there is no tile model, no grid, no group concept, no drag-and-drop, no
  full-screen mode, no popup/layer-shell mode, no taskbar, no search, no gamepad input, no RTL
  handling beyond GTK defaults, and no consumption of any menu definition file. It is a
  settings-style list, i.e. roughly 5% of the Gate Menu surface area.
- It targets the wrong shell generation: `dde_panel.py` is a Deepin panel plugin stub and
  `docs/ui-ux/desktop-integration.md` proposes DDE as an "interim shell" — a direction that
  `ADR-0002` superseded with Plasma. `tray.py` depends on `AyatanaAppIndicator3`, a legacy tray
  protocol, and already degrades to disabled when absent.
- Mixing toolkits in one shell surface is a real cost: a GTK4 full-screen launcher on a Plasma
  Wayland session needs `gtk4-layer-shell` for layer-surface placement, loses Plasma's
  `KWindowSystem`/`PlasmaCore` integration, double-themes (Breeze via `kde-gtk-config` is a
  best-effort bridge per `s10-shell-customization.md`), and doubles the icon-theme and font plumbing.

**Reusable parts (keep, do not rewrite):** `api_client.py` (the Control API contract),
`shell_adapter.py` (the switch-event callback protocol — the QML shell should consume the same
events over D-Bus/WebSocket), and the headless test technique in `tests/test_ui_components.py`
(mocking `gi` so UI logic is testable without a display).

**Parts to freeze:** `app.py`, `env_list.py`, `switch_button.py`, `status_bar.py`, `tray.py`,
`dde_panel.py`. Proposal: keep them installed and working as `gateos-ui`, a diagnostic/admin window
(it is the only UI today and the ISO already carries GTK4), mark them "not the Gate Menu" in their
docstrings when they are next touched, and do not grow them. Formally retire `dde_panel.py` and
`docs/ui-ux/desktop-integration.md` in the technology ADR (section 3), because they contradict
`ADR-0002`.

## 3. PROPOSED — technology decision

### 3.1 Options compared

Judged against the eight criteria the task names. Scores: ++ strong, + adequate, − weak, −− blocker.

| Criterion | (a) Plasma plasmoid (QML) | (b) Standalone Qt6/QML + layer-shell | (c) GTK4/libadwaita |
| --- | --- | --- | --- |
| Full-screen mode on Wayland | ++ `FullRepresentation` in a `PlasmaWindow`, or `plasmashell` dashboard containment; the compositor hosting it is KWin, which we ship | + needs `qt-wayland` + `layer-shell-qt` and explicit `LayerShellQt::Window` setup | + needs `gtk4-layer-shell`, a third-party library not in the package list |
| Popup mode | ++ `CompactRepresentation` + `Plasmoid.expanded` is exactly the popup model; panel anchoring handled by Plasma | + must implement anchoring, focus-follow and dismiss-on-focus-loss by hand | − same hand-rolled work, plus GTK popovers are not layer surfaces |
| RTL | ++ `LayoutMirroring.enabled: Qt.application.layoutDirection == Qt.RightToLeft` mirrors a whole item tree, one property; Qt loads translations with direction metadata | ++ identical Qt capability | + GTK mirrors automatically but per-widget overrides are fiddlier and Adwaita list rows are less layout-flexible for tile grids |
| Gamepad input | + no built-in gamepad API in Qt 6 (QtGamepad was dropped); needs a small `evdev`/SDL2 bridge exposing a QML focus-driver. QML's `Keys`/`FocusScope` + `GridView` make the navigation model trivial once events arrive | + same bridge, same QML benefit | − same bridge needed, and GTK focus-chain navigation of a tile grid is more code |
| Screenshot testability in CI | + `qmltestrunner`/`QQuickWindow::grabWindow` renders offscreen; a plasmoid can be hosted headlessly by `plasmoidviewer` (`plasma-sdk`) or by a tiny QML harness that loads the same components | ++ plain `QQuickView` + `grabWindow` under `QT_QPA_PLATFORM=offscreen` is the simplest possible harness | + GTK4 offscreen rendering works but Adwaita needs a full session bus for some widgets |
| Packaging into the live ISO | ++ one `kpackage` directory installed to `/usr/share/plasma/plasmoids/` plus a Look-and-Feel package to `/usr/share/plasma/look-and-feel/`; no new runtime dependency beyond QML modules | + an extra binary/service, extra systemd unit, extra autostart ordering, plus `layer-shell-qt` | − extra library (`gtk4-layer-shell`) and a second toolkit's full theming stack kept in sync |
| Parity with a web simulator | = neutral | = neutral | = neutral — parity is achieved by the shared `menu.json`, not by the toolkit. The only toolkit-visible cost is how faithfully the web CSS can mirror the chosen visual primitives |
| Risk if Plasma is dropped later | − component is coupled to the plasmoid API surface | ++ portable to any wlroots/KWin/Mutter compositor | + portable |

### 3.2 Recommendation

**Build Gate Menu as a Plasma plasmoid written in QML, inside a Gate-OS Look-and-Feel package, with
all view logic factored into a plain QML module that a plasmoid-free harness can also load.**

The deciding reason: **popup mode and full-screen mode are a solved, first-class pair in the
plasmoid API (`CompactRepresentation`/`FullRepresentation` plus a dashboard containment), and
`ADR-0002` already commits the ISO to KWin as the compositor — so option (a) is the only one of the
three where the dual-mode requirement costs zero new runtime dependencies.** Options (b) and (c)
both require hand-rolling layer-shell surfaces, focus stealing and dismissal, which is the exact
work Plasma already ships and tests.

Two guardrails make this decision reversible, which matters because `ADR-0002` is still "Proposed":

1. **The hard-dependency split.** All layout, tiles, theming, navigation and `menu.json` parsing live
   in `gateos.menu` — a QML module with no `org.kde.plasma.*` imports. The plasmoid is a ~100-line
   shim that maps `Plasmoid.compactRepresentation`/`fullRepresentation` onto that module. Switching
   to option (b) later means replacing the shim with a `LayerShellQt` window, not rewriting the menu.
   This also gives the CI screenshot harness something to load without a Plasma session.
2. **Plasma-specific services behind interfaces.** Icon lookup, application listing
   (`KServiceTypeTrader`/`.desktop` indexing), window/task data, and notifications are accessed
   through QML singletons (`IconProvider`, `AppIndex`, `TaskModel`, `Notifier`) with a Plasma
   implementation and a fixtures implementation. The fixtures implementation is what tests use.

Consequences to record in the ADR:

- Add to `iso/config/package-lists/`: `plasma-framework`/`libplasma` QML runtime bits as pulled by
  `plasma-desktop` (verify at build time), plus explicitly `qml6-module-qtquick-controls`,
  `qml6-module-qtquick-layouts`, `qml6-module-qt-labs-platform` (names to be confirmed against
  Noble), and `plasma-sdk` **only** in the CI/test image, never in the shipped ISO.
- Keep GTK4 in the image for `gateos-ui` (admin window) — it is already there and costs nothing new.
- Supersede `docs/ui-ux/desktop-integration.md` (DDE interim shell) and freeze
  `gateos_manager/ui/dde_panel.py`.
- Satisfies `ROADMAP.md` L50 only when the two proof-of-concepts exist: PoC-1 popup+full-screen mode
  switch on Plasma Wayland in QEMU; PoC-2 the same `gateos.menu` module rendered offscreen in CI.

Deliverable: `docs/decisions/ADR-0003-gate-menu-component.md` (task GM-01).

## 4. PROPOSED — `menu.json`: files, schema, examples

### 4.1 File layout and ownership

Three layers, in increasing precedence. Only layer 3 is writable by the user, which is what makes
"reset to default" a file deletion rather than a reconstruction.

| Layer | Role | Repository path | Installed path | Writable |
| --- | --- | --- | --- | --- |
| 1 | Shared defaults (tokens, icon map, provider list) | `data/menu/_shared/*.json` | `/usr/share/gateos/menu/_shared/` | no |
| 2 | Per-environment default menu | `data/menu/<env>/menu.json` | `/usr/share/gateos/menu/<env>/menu.json` | no |
| 2b | Admin/site override (optional, OEM or fleet) | n/a | `/etc/gateos/menu/<env>.json` | root only |
| 3 | Per-user layout overrides | n/a | `$XDG_CONFIG_HOME/gateos/menu/<env>.overrides.json` | user |

Schemas (new files, both validated in CI like the environment manifests already are):

- `schemas/menu.schema.json` — `$id` `https://gate-os.ucubetech.com/schemas/menu.v1.json`,
  `schemaVersion` const `gateos.menu.v1`.
- `schemas/menu-overrides.schema.json` — `$id` `.../menu-overrides.v1.json`,
  `schemaVersion` const `gateos.menu-overrides.v1`.
- `schemas/tile-provider.schema.json` — see section 7.

The seven environment ids are fixed: `everyday`, `gaming`, `dev`, `design`, `media`, `security`,
`business`. They must match `metadata.name` in the environment manifest.

### 4.2 Relationship to the existing environment manifest

The environment manifest (`docs/architecture/schemas/environment-manifest.schema.yaml`) stays the
authority on *runtime* (containers, services, mounts, profile, security, hooks). `menu.json` is the
authority on *presentation*. They are joined by reference, never merged, so that the menu can be
read and rendered without parsing or trusting any runtime section.

Two additive changes are needed to the manifest schema (task GM-03):

```yaml
# docs/architecture/schemas/environment-manifest.schema.yaml — PROPOSED additions
spec:
  properties:
    profile:
      properties:
        category:
          # PROPOSED: extend the existing enum, which today is
          # [gaming, dev, design, media, security, custom]
          enum: [everyday, gaming, dev, design, media, security, business, custom]
    menu:
      type: object
      required: [ref]
      properties:
        ref:
          type: string
          description: "Path of the default menu.json, relative to /usr/share/gateos/menu/"
          pattern: "^[a-z0-9-]{3,32}/menu\\.json$"
        digest:
          type: string
          description: "sha256 of the shipped menu.json; required in release mode"
          pattern: "^sha256:[a-f0-9]{64}$"
        requiredProviders:
          type: array
          items: { type: string }
```

Validation rules that cross the two files (implemented in `gateos_manager/menu/loader.py`):

1. `menu.environment` must equal manifest `metadata.name`.
2. Every tile with `"requiresEnvironment": true` must name an app that the manifest can actually
   provide (a `spec.containers[].name`, a `spec.services[].name`, or a `.desktop` id listed in the
   environment's package set). A dangling reference is a validation error, not a runtime surprise.
3. Every `providerId` used by a `live` tile must appear in `menu.providers[]` and in the manifest's
   `spec.menu.requiredProviders`.
4. In release mode, `spec.menu.digest` must match the shipped file, mirroring the existing
   image-digest policy described in `docs/architecture/INTEGRATION.md`.

### 4.3 Override and reset model

The override file is a *patch*, not a copy. It stores only what the user changed, keyed by stable
ids, which keeps user customization alive across menu updates and makes reset trivial.

Merge algorithm (deterministic, implemented once in Python and once in TypeScript for the web
simulator, with a shared fixture corpus asserting identical output — task GM-18):

1. Load layer 2 default; if `/etc/gateos/menu/<env>.json` exists, apply it as a layer-2 patch using
   the same algorithm (admins get the same expressive power as users, no more).
2. Load layer 3 overrides. If `baseRevision` is lower than the default's `revision`, still apply it
   but drop operations whose target ids no longer exist, and record one `menu.override.stale`
   telemetry event plus a dismissible in-menu notice offering "Reset this environment".
3. Apply in fixed order: `sidebarOrder` → `groupOrder` → per-group `tileOrder` → per-group `hidden`
   → per-group `added` → per-tile property overrides (`size`, `label`, `icon`, `parentFolder`) →
   `taskbarPinned` → `themeOverrides`.
4. Unknown fields are ignored with a warning (forward compatibility); unknown *ids* are dropped.
5. Ordering is total: tiles present in the default but absent from `tileOrder` are appended in
   default order, so an update that adds a tile never hides it.

**Reset semantics.** "Reset this group" removes that group's entry from the override file; "Reset this
environment" deletes the environment's override file; "Reset everything" deletes the
`$XDG_CONFIG_HOME/gateos/menu/` directory. The previous override file is moved to
`<name>.overrides.json.bak` once (single-slot undo), so an accidental reset is recoverable.
Writes are atomic (`write to <name>.tmp` → `fsync` → `rename`) and debounced 750 ms after the last
drag, so a drag session produces one write.

### 4.4 How the web simulator consumes the same file

Parity is enforced by build and test, not by discipline:

- `data/menu/**` is the only source. The web build copies it verbatim into the simulator's public
  assets (`web/live/public/menu/`) in a `make live-assets` step; no second copy is ever edited.
- The simulator imports the same `schemas/menu.schema.json` and fails its build on a validation
  error, using the same schema file that `scripts/validate-menus.sh` uses in CI.
- The merge algorithm has a shared fixture corpus (`tests/fixtures/menu-merge/*.json`, each with
  `default.json`, `overrides.json`, `expected.json`). The Python test and the TypeScript test both
  read it. Divergence fails CI.
- The simulator persists user overrides to `localStorage` under the same override schema, so a
  layout exported from the web page can be dropped into `~/.config/gateos/menu/` and vice versa.
- A `parity` CI job renders the same environment in both tiers and compares the *structural*
  output (group ids, tile ids, order, sizes) as JSON — a cheap check that catches drift even when
  pixel comparison is skipped. Pixel parity is explicitly **not** required: the web tier is a
  simulator, not a pixel-exact mirror.
- Blocker to clear first: `s9-gateos-v1-builder.md` gap G8 — the Live page is not in this repo. The
  plan assumes it will live at `web/live/` in this repository (task GM-24). If the owner points to
  an external repository instead, `menu.json` must be published as a versioned artifact
  (`gateos-menu-<version>.tar.zst` + digest) and consumed as a dependency; the schema and the merge
  corpus then become the contract across repos.

### 4.5 `schemas/menu.schema.json` (complete, JSON Schema draft 2020-12)

Checked while writing this plan: compiled with Ajv 8 (`ajv/dist/2020`, `ajv-formats`), both worked
examples in 4.7 and 4.8 validate, and the eight negative cases listed in GM-03 are rejected. Note
`unevaluatedProperties` is used for the tile discriminator, so the Python side needs
`jsonschema>=4.18` (the package already depends on `jsonschema`; pin the floor in GM-03).

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://gate-os.ucubetech.com/schemas/menu.v1.json",
  "title": "Gate-OS Gate Menu Definition",
  "description": "Presentation model for one Gate-OS environment menu. Runtime lives in the environment manifest.",
  "type": "object",
  "required": ["schemaVersion", "environment", "revision", "meta", "theme", "sidebar", "groups", "bottomRegion"],
  "additionalProperties": false,

  "$defs": {
    "id": {
      "type": "string",
      "pattern": "^[a-z0-9][a-z0-9-]{1,63}$",
      "description": "Stable identifier. Overrides reference these; never reuse an id for a different thing."
    },
    "envId": {
      "type": "string",
      "enum": ["everyday", "gaming", "dev", "design", "media", "security", "business"]
    },
    "i18nKey": {
      "type": "string",
      "pattern": "^[a-z0-9][A-Za-z0-9._-]{2,80}$",
      "description": "Message id resolved from gateos-menu.<locale>.qm / menu.<locale>.json. Lower-case first char, camelCase allowed."
    },
    "text": {
      "type": "object",
      "description": "Localizable string: an i18n key plus a mandatory source-language fallback.",
      "required": ["key", "fallback"],
      "additionalProperties": false,
      "properties": {
        "key": {"$ref": "#/$defs/i18nKey"},
        "fallback": {"type": "string", "minLength": 1, "maxLength": 160},
        "fallbackLocale": {"type": "string", "default": "en", "pattern": "^[a-z]{2}(-[A-Z]{2})?$"}
      }
    },
    "hexColor": {"type": "string", "pattern": "^#[0-9a-fA-F]{6}$"},
    "semver": {"type": "string", "pattern": "^\\d+\\.\\d+\\.\\d+$"},
    "digest": {"type": "string", "pattern": "^sha256:[a-f0-9]{64}$"},
    "desktopId": {
      "type": "string",
      "pattern": "^[A-Za-z0-9._+-]{3,128}\\.desktop$",
      "description": "Freedesktop application id. The menu never stores a command line."
    },
    "iconRef": {
      "type": "string",
      "pattern": "^(gateos:[a-z0-9-]{2,64}|theme:[a-zA-Z0-9._-]{2,96}|app:)$",
      "description": "gateos: = vendored Gate-OS icon id; theme: = system icon-theme name; app: = icon from the app's own .desktop. No file paths, no URLs."
    },
    "tileSize": {
      "type": "string",
      "enum": ["small", "medium", "wide", "large", "hero", "folder"],
      "description": "Grid units: small 1x1, medium 2x2, wide 4x2, large 4x4, hero 6x4, folder 2x2 with 2x2 preview."
    },
    "condition": {
      "type": "object",
      "description": "All present fields must hold for the tile/item to be shown. Evaluated locally, no network.",
      "additionalProperties": false,
      "properties": {
        "appInstalled": {"$ref": "#/$defs/desktopId"},
        "providerAvailable": {"$ref": "#/$defs/id"},
        "environmentActive": {"type": "boolean"},
        "locales": {"type": "array", "items": {"type": "string", "pattern": "^[a-z]{2}(-[A-Z]{2})?$"}},
        "inputDevice": {"type": "string", "enum": ["keyboard", "gamepad", "touch"]},
        "featureFlag": {"$ref": "#/$defs/id"},
        "online": {"type": "boolean"}
      }
    },

    "tileBase": {
      "type": "object",
      "required": ["id", "kind", "size", "label"],
      "properties": {
        "id": {"$ref": "#/$defs/id"},
        "kind": {"type": "string", "enum": ["app", "folder", "live", "action", "web", "separator"]},
        "size": {"$ref": "#/$defs/tileSize"},
        "label": {"$ref": "#/$defs/text"},
        "icon": {"$ref": "#/$defs/iconRef"},
        "accent": {"$ref": "#/$defs/hexColor"},
        "tooltip": {"$ref": "#/$defs/text"},
        "a11yLabel": {"$ref": "#/$defs/text"},
        "badge": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "kind": {"type": "string", "enum": ["none", "count", "dot", "text"], "default": "none"},
            "binding": {"type": "string", "pattern": "^[a-z0-9_.-]{1,120}$"},
            "max": {"type": "integer", "minimum": 1, "maximum": 999, "default": 99}
          }
        },
        "locked": {
          "type": "boolean",
          "default": false,
          "description": "User cannot move, resize, hide or unpin this tile. Used for safety-critical actions."
        },
        "hiddenByDefault": {"type": "boolean", "default": false},
        "visibleWhen": {"$ref": "#/$defs/condition"},
        "keywords": {
          "type": "array",
          "maxItems": 24,
          "items": {"$ref": "#/$defs/i18nKey"},
          "description": "Extra search terms (i18n keys so Arabic synonyms are translatable)."
        }
      }
    },
    "tileApp": {
      "type": "object",
      "required": ["kind", "desktopId"],
      "properties": {
        "kind": {"const": "app"},
        "desktopId": {"$ref": "#/$defs/desktopId"},
        "launchMode": {
          "type": "string",
          "enum": ["host", "environment", "flatpak", "container", "waydroid", "terminal"],
          "default": "host"
        },
        "requiresEnvironment": {
          "type": "boolean",
          "default": false,
          "description": "If true, launching from a previewed environment triggers the switch flow (section 6)."
        },
        "singleInstance": {"type": "boolean", "default": true},
        "args": {
          "type": "array",
          "maxItems": 8,
          "items": {"type": "string", "maxLength": 120, "pattern": "^[^;&|`$<>\\n]*$"},
          "description": "Appended to the .desktop Exec via its own field codes. Shell metacharacters rejected."
        }
      }
    },
    "tileFolder": {
      "type": "object",
      "required": ["kind", "children"],
      "properties": {
        "kind": {"const": "folder"},
        "children": {
          "type": "array",
          "minItems": 1,
          "maxItems": 64,
          "items": {"$ref": "#/$defs/tileNoFolder"},
          "description": "Folder depth is 1. Nested folders are rejected."
        },
        "preview": {"type": "string", "enum": ["grid", "stack", "count"], "default": "grid"},
        "openAs": {"type": "string", "enum": ["inline", "page", "popup"], "default": "inline"}
      }
    },
    "tileLive": {
      "type": "object",
      "required": ["kind", "providerId", "binding"],
      "properties": {
        "kind": {"const": "live"},
        "providerId": {"$ref": "#/$defs/id"},
        "binding": {
          "type": "string",
          "pattern": "^[a-z0-9_.-]{1,120}$",
          "description": "Same shape as dataBinding in schemas/ui-spec.schema.json."
        },
        "component": {
          "type": "string",
          "enum": ["text", "metric", "list", "calendar", "status", "image", "chart"],
          "default": "text",
          "description": "Allowlisted renderer. text/metric/list/calendar/status match gateos.ui.v1 exactly."
        },
        "refreshSec": {"type": "integer", "minimum": 15, "maximum": 86400, "default": 900},
        "placeholder": {"$ref": "#/$defs/text"},
        "tapAction": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "kind": {"type": "string", "enum": ["none", "open-app", "open-web", "refresh"], "default": "none"},
            "desktopId": {"$ref": "#/$defs/desktopId"},
            "url": {"type": "string", "format": "uri", "pattern": "^https://"}
          }
        },
        "adaptive": {
          "type": "boolean",
          "default": false,
          "description": "Ultra AI may propose replacing this tile's content; requires user consent (section 7.5)."
        }
      }
    },
    "tileAction": {
      "type": "object",
      "required": ["kind", "action"],
      "properties": {
        "kind": {"const": "action"},
        "action": {
          "type": "string",
          "enum": [
            "open-user", "open-files", "open-settings", "open-menu-settings",
            "lock", "logout", "suspend", "hibernate", "reboot", "shutdown",
            "switch-environment", "browse-environment", "back-to-desktop",
            "task-view", "open-launcher", "reset-layout", "ask-ultra-ai"
          ]
        },
        "target": {"$ref": "#/$defs/envId"},
        "confirm": {
          "type": "boolean",
          "default": false,
          "description": "Must be true for logout, reboot, shutdown and reset-layout; enforced by the loader."
        }
      }
    },
    "tileWeb": {
      "type": "object",
      "required": ["kind", "url"],
      "properties": {
        "kind": {"const": "web"},
        "url": {"type": "string", "format": "uri", "pattern": "^https://", "maxLength": 512},
        "openIn": {"type": "string", "enum": ["browser", "sandboxed-webview"], "default": "browser"},
        "connectorId": {
          "$ref": "#/$defs/id",
          "description": "Required when openIn is sandboxed-webview; resolves to a gateos.connector.v1 manifest."
        }
      }
    },
    "tileSeparator": {
      "type": "object",
      "required": ["kind"],
      "properties": {
        "kind": {"const": "separator"},
        "spanFullRow": {"type": "boolean", "default": true}
      }
    },
    "tile": {
      "allOf": [{"$ref": "#/$defs/tileBase"}],
      "oneOf": [
        {"$ref": "#/$defs/tileApp"},
        {"$ref": "#/$defs/tileFolder"},
        {"$ref": "#/$defs/tileLive"},
        {"$ref": "#/$defs/tileAction"},
        {"$ref": "#/$defs/tileWeb"},
        {"$ref": "#/$defs/tileSeparator"}
      ],
      "unevaluatedProperties": false
    },
    "tileNoFolder": {
      "allOf": [{"$ref": "#/$defs/tileBase"}],
      "oneOf": [
        {"$ref": "#/$defs/tileApp"},
        {"$ref": "#/$defs/tileLive"},
        {"$ref": "#/$defs/tileAction"},
        {"$ref": "#/$defs/tileWeb"}
      ],
      "unevaluatedProperties": false
    },

    "group": {
      "type": "object",
      "required": ["id", "title", "source"],
      "additionalProperties": false,
      "properties": {
        "id": {"$ref": "#/$defs/id"},
        "title": {"$ref": "#/$defs/text"},
        "source": {
          "type": "string",
          "enum": ["static", "pinned", "recents", "frequent", "all-apps", "provider"],
          "description": "static/pinned read tiles[]; recents/frequent/all-apps/provider are generated at render time."
        },
        "tiles": {"type": "array", "maxItems": 128, "items": {"$ref": "#/$defs/tile"}},
        "providerId": {"$ref": "#/$defs/id"},
        "max": {"type": "integer", "minimum": 1, "maximum": 128, "default": 12},
        "columns": {"type": "integer", "minimum": 1, "maximum": 24},
        "defaultTileSize": {"$ref": "#/$defs/tileSize", "default": "small"},
        "collapsible": {"type": "boolean", "default": true},
        "collapsedByDefault": {"type": "boolean", "default": false},
        "reorderable": {"type": "boolean", "default": true},
        "acceptsDrops": {"type": "boolean", "default": true},
        "visibleWhen": {"$ref": "#/$defs/condition"},
        "emptyState": {"$ref": "#/$defs/text"}
      },
      "allOf": [
        {
          "if": {"properties": {"source": {"enum": ["static", "pinned"]}}, "required": ["source"]},
          "then": {"required": ["tiles"]}
        },
        {
          "if": {"properties": {"source": {"const": "provider"}}, "required": ["source"]},
          "then": {"required": ["providerId"]}
        }
      ]
    },

    "bottomItem": {
      "type": "object",
      "required": ["id", "action", "label"],
      "additionalProperties": false,
      "properties": {
        "id": {"$ref": "#/$defs/id"},
        "action": {
          "type": "string",
          "enum": [
            "open-user", "open-files", "open-settings", "open-menu-settings",
            "power", "lock", "logout", "back-to-desktop"
          ]
        },
        "label": {"$ref": "#/$defs/text"},
        "icon": {"$ref": "#/$defs/iconRef"},
        "locked": {"type": "boolean", "default": true}
      }
    },

    "providerBinding": {
      "type": "object",
      "required": ["id", "manifest"],
      "additionalProperties": false,
      "properties": {
        "id": {"$ref": "#/$defs/id"},
        "manifest": {
          "type": "string",
          "pattern": "^[a-z0-9/_-]{3,128}\\.json$",
          "description": "Path under /usr/share/gateos/tile-providers/ of a gateos.tile-provider.v1 manifest."
        },
        "enabled": {"type": "boolean", "default": true},
        "refreshSec": {"type": "integer", "minimum": 15, "maximum": 86400},
        "cacheTtlSec": {"type": "integer", "minimum": 0, "maximum": 604800, "default": 3600},
        "offline": {"type": "string", "enum": ["stale", "placeholder", "hide"], "default": "stale"},
        "scopes": {"type": "array", "maxItems": 20, "items": {"type": "string", "pattern": "^[a-z0-9_:.-]{1,80}$"}},
        "previewAllowed": {
          "type": "boolean",
          "default": false,
          "description": "If false, the provider is not polled while its environment is only being browsed."
        },
        "consent": {"type": "string", "enum": ["not-required", "first-use", "every-session"], "default": "first-use"}
      }
    }
  },

  "properties": {
    "schemaVersion": {"const": "gateos.menu.v1"},
    "environment": {"$ref": "#/$defs/envId"},
    "revision": {
      "type": "integer",
      "minimum": 1,
      "description": "Monotonic content revision. Overrides record the revision they were authored against."
    },
    "minShellVersion": {"$ref": "#/$defs/semver"},
    "meta": {
      "type": "object",
      "required": ["title", "license"],
      "additionalProperties": false,
      "properties": {
        "title": {"$ref": "#/$defs/text"},
        "description": {"$ref": "#/$defs/text"},
        "author": {"type": "string", "maxLength": 120},
        "license": {"type": "string", "maxLength": 64, "description": "SPDX id, e.g. GPL-3.0-or-later."},
        "updatedAt": {"type": "string", "format": "date-time"},
        "sourceDigest": {"$ref": "#/$defs/digest"}
      }
    },
    "i18n": {
      "type": "object",
      "description": "Optional inline catalogue for keys not shipped in the .qm files. locale -> key -> string.",
      "propertyNames": {"pattern": "^[a-z]{2}(-[A-Z]{2})?$"},
      "additionalProperties": {
        "type": "object",
        "propertyNames": {"$ref": "#/$defs/i18nKey"},
        "additionalProperties": {"type": "string", "maxLength": 240}
      }
    },
    "theme": {
      "type": "object",
      "required": ["accent", "template"],
      "additionalProperties": false,
      "properties": {
        "accent": {"$ref": "#/$defs/hexColor"},
        "accentStrong": {"$ref": "#/$defs/hexColor"},
        "onAccent": {"$ref": "#/$defs/hexColor"},
        "template": {
          "type": "string",
          "enum": [
            "calm-grid", "game-grid", "dev-board", "project-shelf",
            "media-wall", "terminal-screen", "exec-board"
          ],
          "description": "Selects a QML layout component. One template per environment per requirement 5."
        },
        "tileStyle": {
          "type": "string",
          "enum": ["flat", "outline", "elevated", "glass", "scanline"],
          "default": "flat"
        },
        "cornerRadius": {"type": "integer", "minimum": 0, "maximum": 24},
        "density": {"type": "string", "enum": ["compact", "regular", "roomy"], "default": "regular"},
        "wallpaper": {
          "type": "string",
          "pattern": "^gateos:[a-z0-9-]{2,64}$",
          "description": "Vendored wallpaper id; no file paths so a menu.json can never point outside the package."
        },
        "backdrop": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "blurPx": {"type": "integer", "minimum": 0, "maximum": 64, "default": 24},
            "dimPercent": {"type": "integer", "minimum": 0, "maximum": 90, "default": 40}
          }
        },
        "tokens": {
          "type": "object",
          "description": "Per-environment overrides of docs/design/tokens.json keys. Keys are validated, values are not themed guesses.",
          "propertyNames": {"pattern": "^(color|type|space|radius|motion)\\.[A-Za-z0-9]{1,32}$"},
          "additionalProperties": {"type": "string", "maxLength": 120}
        }
      }
    },
    "sidebar": {
      "type": "object",
      "required": ["order"],
      "additionalProperties": false,
      "properties": {
        "order": {
          "type": "array",
          "minItems": 7,
          "maxItems": 7,
          "uniqueItems": true,
          "items": {"$ref": "#/$defs/envId"},
          "description": "All seven environments, always. Hiding one is a user override, not a default."
        },
        "showLabels": {"type": "boolean", "default": false},
        "labelsToggle": {
          "type": "boolean",
          "default": true,
          "description": "Render the hamburger that reveals environment names (requirement 2)."
        },
        "position": {
          "type": "string",
          "enum": ["auto", "start", "end"],
          "default": "auto",
          "description": "auto = logical start, which mirrors to the right under RTL. start/end force a physical side."
        },
        "widthPx": {"type": "integer", "minimum": 56, "maximum": 120, "default": 72},
        "widthExpandedPx": {"type": "integer", "minimum": 160, "maximum": 360, "default": 240},
        "showStatusDots": {"type": "boolean", "default": true},
        "showActiveMarker": {"type": "boolean", "default": true},
        "gotoButton": {
          "type": "object",
          "description": "The explicit 'go to this environment' affordance shown while previewing (section 6).",
          "additionalProperties": false,
          "properties": {
            "show": {"type": "boolean", "default": true},
            "label": {"$ref": "#/$defs/text"},
            "confirm": {"type": "boolean", "default": true},
            "placement": {"type": "string", "enum": ["header", "sidebar-foot", "both"], "default": "header"}
          }
        }
      }
    },
    "layout": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "modes": {
          "type": "array",
          "minItems": 1,
          "uniqueItems": true,
          "items": {"type": "string", "enum": ["fullscreen", "popup"]},
          "default": ["fullscreen", "popup"]
        },
        "defaultMode": {"type": "string", "enum": ["fullscreen", "popup"], "default": "fullscreen"},
        "popup": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "widthPx": {"type": "integer", "minimum": 320, "maximum": 1200, "default": 640},
            "heightPx": {"type": "integer", "minimum": 320, "maximum": 1200, "default": 720},
            "groupAllowlist": {
              "type": "array",
              "items": {"$ref": "#/$defs/id"},
              "description": "Groups rendered in popup mode. Empty/absent = all groups, scrollable."
            }
          }
        },
        "gridUnitPx": {"type": "integer", "minimum": 48, "maximum": 160, "default": 88},
        "gapPx": {"type": "integer", "minimum": 0, "maximum": 32, "default": 8},
        "columns": {"type": "integer", "minimum": 4, "maximum": 24, "default": 12},
        "groupOrder": {"type": "array", "uniqueItems": true, "items": {"$ref": "#/$defs/id"}}
      }
    },
    "groups": {"type": "array", "minItems": 1, "maxItems": 24, "items": {"$ref": "#/$defs/group"}},
    "pinned": {
      "type": "object",
      "description": "Ordered ids of tiles declared elsewhere in groups[] that are also surfaced in the pinned group.",
      "additionalProperties": false,
      "properties": {
        "groupId": {"$ref": "#/$defs/id"},
        "order": {"type": "array", "maxItems": 64, "uniqueItems": true, "items": {"$ref": "#/$defs/id"}},
        "maxPins": {"type": "integer", "minimum": 1, "maximum": 64, "default": 24}
      }
    },
    "recents": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "enabled": {"type": "boolean", "default": true},
        "max": {"type": "integer", "minimum": 1, "maximum": 32, "default": 6},
        "sources": {
          "type": "array",
          "uniqueItems": true,
          "items": {"type": "string", "enum": ["apps", "files", "projects", "games", "media"]},
          "default": ["apps", "files"]
        },
        "scope": {
          "type": "string",
          "enum": ["environment", "global"],
          "default": "environment",
          "description": "environment = recents are tracked per environment, so Security never shows Gaming history."
        },
        "excludeGlobs": {"type": "array", "maxItems": 32, "items": {"type": "string", "maxLength": 160}},
        "retentionDays": {"type": "integer", "minimum": 1, "maximum": 365, "default": 30}
      }
    },
    "launcher": {
      "type": "object",
      "description": "The macOS-style paged all-apps grid (requirement 6).",
      "additionalProperties": false,
      "properties": {
        "enabled": {"type": "boolean", "default": true},
        "columns": {"type": "integer", "minimum": 4, "maximum": 12, "default": 7},
        "rows": {"type": "integer", "minimum": 3, "maximum": 8, "default": 5},
        "pageIndicator": {"type": "string", "enum": ["dots", "bar", "none"], "default": "dots"},
        "folders": {"type": "boolean", "default": true},
        "sort": {"type": "string", "enum": ["manual", "alphabetical", "frequency"], "default": "manual"},
        "quickPreview": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "enabled": {"type": "boolean", "default": true},
            "hotkey": {"type": "string", "maxLength": 32, "default": "Space"},
            "maxFileBytes": {"type": "integer", "minimum": 0, "maximum": 268435456, "default": 33554432},
            "types": {
              "type": "array",
              "uniqueItems": true,
              "items": {"type": "string", "enum": ["image", "text", "pdf", "audio", "video", "archive"]},
              "default": ["image", "text", "pdf"]
            },
            "sandboxed": {
              "type": "boolean",
              "const": true,
              "description": "Preview always runs in a seccomp-confined helper; not configurable."
            }
          }
        }
      }
    },
    "bottomRegion": {
      "type": "object",
      "description": "Present in every environment (requirement 3). user/files/settings/power are required by schema.",
      "required": ["items"],
      "additionalProperties": false,
      "properties": {
        "items": {
          "type": "array",
          "minItems": 4,
          "maxItems": 8,
          "items": {"$ref": "#/$defs/bottomItem"},
          "allOf": [
            {"contains": {"properties": {"action": {"const": "open-user"}}, "required": ["action"]}},
            {"contains": {"properties": {"action": {"const": "open-files"}}, "required": ["action"]}},
            {"contains": {"properties": {"action": {"const": "open-settings"}}, "required": ["action"]}},
            {"contains": {"properties": {"action": {"const": "power"}}, "required": ["action"]}}
          ]
        },
        "showLabels": {"type": "boolean", "default": true},
        "userCard": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "showAvatar": {"type": "boolean", "default": true},
            "showFullName": {"type": "boolean", "default": true}
          }
        }
      }
    },
    "taskbar": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "show": {"type": "boolean", "default": true},
        "position": {"type": "string", "enum": ["bottom", "top"], "default": "bottom"},
        "heightPx": {"type": "integer", "minimum": 32, "maximum": 72, "default": 44},
        "autoHide": {"type": "boolean", "default": false},
        "search": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "show": {"type": "boolean", "default": true},
            "style": {"type": "string", "enum": ["field", "icon"], "default": "field"},
            "placeholder": {"$ref": "#/$defs/text"},
            "widthPx": {"type": "integer", "minimum": 120, "maximum": 640, "default": 280}
          }
        },
        "taskView": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "show": {"type": "boolean", "default": true},
            "hotkey": {"type": "string", "maxLength": 32, "default": "Meta+Tab"},
            "showVirtualDesktops": {"type": "boolean", "default": true}
          }
        },
        "pinned": {
          "type": "array",
          "maxItems": 16,
          "items": {
            "type": "object",
            "required": ["id", "desktopId"],
            "additionalProperties": false,
            "properties": {
              "id": {"$ref": "#/$defs/id"},
              "desktopId": {"$ref": "#/$defs/desktopId"},
              "icon": {"$ref": "#/$defs/iconRef"},
              "label": {"$ref": "#/$defs/text"},
              "locked": {"type": "boolean", "default": false}
            }
          }
        },
        "systemArea": {
          "type": "array",
          "uniqueItems": true,
          "items": {
            "type": "string",
            "enum": [
              "network", "volume", "battery", "bluetooth", "notifications",
              "clipboard", "input-method", "updates", "vpn", "env-indicator"
            ]
          }
        },
        "envIndicator": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "show": {"type": "boolean", "default": true},
            "style": {"type": "string", "enum": ["dot", "pill", "icon", "icon-label"], "default": "pill"},
            "showBrowsingHint": {
              "type": "boolean",
              "default": true,
              "description": "While previewing another environment, the indicator states which one is actually active."
            }
          }
        },
        "clock": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "show": {"type": "boolean", "default": true},
            "format": {"type": "string", "enum": ["system", "24h", "12h"], "default": "system"},
            "showDate": {"type": "boolean", "default": true},
            "showSeconds": {"type": "boolean", "default": false},
            "calendarPopup": {"type": "boolean", "default": true},
            "secondaryCalendar": {"type": "string", "enum": ["none", "hijri"], "default": "none"}
          }
        }
      }
    },
    "search": {
      "type": "object",
      "description": "Unified search (requirement 10).",
      "additionalProperties": false,
      "properties": {
        "hotkey": {"type": "string", "maxLength": 32, "default": "Ctrl+K"},
        "typeToSearch": {"type": "boolean", "default": true},
        "placeholder": {"$ref": "#/$defs/text"},
        "minChars": {"type": "integer", "minimum": 1, "maximum": 4, "default": 1},
        "debounceMs": {"type": "integer", "minimum": 0, "maximum": 500, "default": 120},
        "providers": {
          "type": "array",
          "minItems": 1,
          "items": {
            "type": "object",
            "required": ["id"],
            "additionalProperties": false,
            "properties": {
              "id": {"type": "string", "enum": ["apps", "files", "settings", "menu-items", "web", "ultra-ai"]},
              "enabled": {"type": "boolean", "default": true},
              "weight": {"type": "integer", "minimum": 0, "maximum": 100, "default": 50},
              "maxResults": {"type": "integer", "minimum": 1, "maximum": 50, "default": 8},
              "scope": {"type": "string", "enum": ["environment", "global"], "default": "environment"}
            }
          }
        },
        "ultraAi": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "enabled": {"type": "boolean", "default": false},
            "requiresConsent": {"type": "boolean", "const": true},
            "localFirst": {"type": "boolean", "const": true},
            "askLabel": {"$ref": "#/$defs/text"}
          }
        }
      }
    },
    "providers": {"type": "array", "maxItems": 32, "items": {"$ref": "#/$defs/providerBinding"}},
    "input": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "keyboard": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "openFullscreen": {"type": "string", "maxLength": 32, "default": "Meta"},
            "openPopup": {"type": "string", "maxLength": 32, "default": "Meta+M"},
            "close": {"type": "string", "maxLength": 32, "default": "Escape"},
            "nextEnvironment": {"type": "string", "maxLength": 32, "default": "Ctrl+Tab"},
            "gotoEnvironment": {"type": "string", "maxLength": 32, "default": "Ctrl+Return"},
            "wrapNavigation": {"type": "boolean", "default": false}
          }
        },
        "gamepad": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "enabled": {"type": "boolean", "default": false},
            "mapping": {"type": "string", "enum": ["generic", "xbox", "playstation", "switch"], "default": "generic"},
            "analogDeadzone": {"type": "number", "minimum": 0, "maximum": 0.9, "default": 0.25},
            "repeatDelayMs": {"type": "integer", "minimum": 80, "maximum": 800, "default": 300},
            "actions": {
              "type": "object",
              "additionalProperties": false,
              "properties": {
                "activate": {"type": "string", "default": "south"},
                "back": {"type": "string", "default": "east"},
                "nextGroup": {"type": "string", "default": "r1"},
                "prevGroup": {"type": "string", "default": "l1"},
                "nextEnvironment": {"type": "string", "default": "r2"},
                "prevEnvironment": {"type": "string", "default": "l2"},
                "search": {"type": "string", "default": "north"}
              }
            }
          }
        },
        "touch": {
          "type": "object",
          "additionalProperties": false,
          "properties": {
            "enabled": {"type": "boolean", "default": true},
            "longPressMs": {"type": "integer", "minimum": 200, "maximum": 1200, "default": 500},
            "edgeSwipeOpen": {"type": "boolean", "default": true},
            "minTargetPx": {"type": "integer", "minimum": 40, "maximum": 72, "default": 44}
          }
        }
      }
    },
    "performance": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "preload": {
          "type": "string",
          "enum": ["none", "metadata", "metadata+icons"],
          "default": "metadata",
          "description": "What is loaded for a non-active environment. Never processes, never containers (requirement 11)."
        },
        "openBudgetMs": {
          "type": "integer",
          "minimum": 16,
          "maximum": 2000,
          "default": 100,
          "description": "Target, asserted by the benchmark in section 9.4, not an assumed achievement."
        },
        "switchBudgetMs": {"type": "integer", "minimum": 100, "maximum": 60000, "default": 5000},
        "maxTilesPerPage": {"type": "integer", "minimum": 12, "maximum": 200, "default": 60},
        "lazyProviderStart": {"type": "boolean", "default": true},
        "iconCache": {"type": "string", "enum": ["memory", "memory+disk"], "default": "memory+disk"}
      }
    },
    "a11y": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "reduceMotion": {"type": "string", "enum": ["system", "always", "never"], "default": "system"},
        "highContrastVariant": {"type": "boolean", "default": true},
        "focusVisibleAlways": {"type": "boolean", "default": true},
        "minContrastRatio": {"type": "number", "minimum": 3, "maximum": 21, "default": 4.5},
        "screenReaderGroupHeadings": {"type": "boolean", "default": true},
        "textScalePercent": {"type": "integer", "minimum": 75, "maximum": 200, "default": 100}
      }
    }
  }
}
```

### 4.6 `schemas/menu-overrides.schema.json` (complete)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://gate-os.ucubetech.com/schemas/menu-overrides.v1.json",
  "title": "Gate-OS Gate Menu User Overrides",
  "description": "Sparse patch over a shipped menu.json. Deleting this file restores shipped defaults.",
  "type": "object",
  "required": ["schemaVersion", "environment", "baseRevision"],
  "additionalProperties": false,
  "$defs": {
    "id": {"type": "string", "pattern": "^[a-z0-9][a-z0-9-]{1,63}$"},
    "idList": {"type": "array", "uniqueItems": true, "maxItems": 256, "items": {"$ref": "#/$defs/id"}}
  },
  "properties": {
    "schemaVersion": {"const": "gateos.menu-overrides.v1"},
    "environment": {
      "type": "string",
      "enum": ["everyday", "gaming", "dev", "design", "media", "security", "business"]
    },
    "baseRevision": {"type": "integer", "minimum": 1},
    "updatedAt": {"type": "string", "format": "date-time"},
    "sidebarOrder": {"$ref": "#/$defs/idList"},
    "groupOrder": {"$ref": "#/$defs/idList"},
    "groups": {
      "type": "object",
      "propertyNames": {"$ref": "#/$defs/id"},
      "additionalProperties": {
        "type": "object",
        "additionalProperties": false,
        "properties": {
          "tileOrder": {"$ref": "#/$defs/idList"},
          "hidden": {"$ref": "#/$defs/idList"},
          "collapsed": {"type": "boolean"},
          "title": {"type": "string", "maxLength": 160, "description": "User-renamed group; plain string, not an i18n key."},
          "added": {
            "type": "array",
            "maxItems": 128,
            "items": {"$ref": "https://gate-os.ucubetech.com/schemas/menu.v1.json#/$defs/tileNoFolder"}
          },
          "tiles": {
            "type": "object",
            "propertyNames": {"$ref": "#/$defs/id"},
            "additionalProperties": {
              "type": "object",
              "additionalProperties": false,
              "properties": {
                "size": {"$ref": "https://gate-os.ucubetech.com/schemas/menu.v1.json#/$defs/tileSize"},
                "label": {"type": "string", "maxLength": 160},
                "icon": {"$ref": "https://gate-os.ucubetech.com/schemas/menu.v1.json#/$defs/iconRef"},
                "parentFolder": {"$ref": "#/$defs/id"},
                "pinned": {"type": "boolean"}
              }
            }
          }
        }
      }
    },
    "taskbarPinned": {"$ref": "#/$defs/idList"},
    "launcherPages": {
      "type": "array",
      "maxItems": 20,
      "items": {"$ref": "#/$defs/idList"},
      "description": "Manual page assignment for the macOS-style grid; index = page number."
    },
    "themeOverrides": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "accent": {"type": "string", "pattern": "^#[0-9a-fA-F]{6}$"},
        "density": {"type": "string", "enum": ["compact", "regular", "roomy"]},
        "tileStyle": {"type": "string", "enum": ["flat", "outline", "elevated", "glass", "scanline"]}
      }
    },
    "providerConsent": {
      "type": "object",
      "description": "Per-provider consent decisions. Absent = not yet asked. Never pre-granted by a default menu.",
      "propertyNames": {"$ref": "#/$defs/id"},
      "additionalProperties": {
        "type": "object",
        "required": ["granted"],
        "additionalProperties": false,
        "properties": {
          "granted": {"type": "boolean"},
          "decidedAt": {"type": "string", "format": "date-time"},
          "scopes": {"type": "array", "items": {"type": "string", "pattern": "^[a-z0-9_:.-]{1,80}$"}}
        }
      }
    }
  }
}
```

### 4.7 Worked example 1 — `data/menu/everyday/menu.json`

Template `calm-grid`, accent from `docs/design/tokens.json` (`#d9583f`), no live providers in the
first-ISO subset except the local clock-backed calendar.

```json
{
  "schemaVersion": "gateos.menu.v1",
  "environment": "everyday",
  "revision": 1,
  "minShellVersion": "2.0.0",
  "meta": {
    "title": {"key": "env.everyday.title", "fallback": "Everyday"},
    "description": {"key": "env.everyday.desc", "fallback": "A calmer workspace for daily work"},
    "author": "Ultra-Cube Tech",
    "license": "GPL-3.0-or-later",
    "updatedAt": "2026-11-28T00:00:00Z"
  },
  "i18n": {
    "ar": {
      "env.everyday.title": "اليومي",
      "group.pinned": "مدبّس",
      "group.recent": "الأحداث",
      "group.essentials": "الأساسيات",
      "group.glance": "نظرة سريعة",
      "bottom.user": "المستخدم",
      "bottom.files": "الملفات",
      "bottom.settings": "الإعدادات",
      "bottom.power": "الطاقة",
      "search.placeholder": "ابحث في التطبيقات والملفات والإعدادات",
      "sidebar.goto": "انتقل إلى هذه البيئة"
    }
  },
  "theme": {
    "accent": "#d9583f",
    "accentStrong": "#a9342b",
    "onAccent": "#fffdf8",
    "template": "calm-grid",
    "tileStyle": "flat",
    "cornerRadius": 14,
    "density": "regular",
    "wallpaper": "gateos:paper-dawn",
    "backdrop": {"blurPx": 24, "dimPercent": 35},
    "tokens": {"radius.lg": "14px", "motion.normal": "220ms"}
  },
  "sidebar": {
    "order": ["everyday", "gaming", "dev", "design", "media", "security", "business"],
    "showLabels": false,
    "labelsToggle": true,
    "position": "auto",
    "widthPx": 72,
    "widthExpandedPx": 240,
    "showStatusDots": true,
    "showActiveMarker": true,
    "gotoButton": {
      "show": true,
      "label": {"key": "sidebar.goto", "fallback": "Go to this environment"},
      "confirm": true,
      "placement": "header"
    }
  },
  "layout": {
    "modes": ["fullscreen", "popup"],
    "defaultMode": "fullscreen",
    "popup": {"widthPx": 640, "heightPx": 720, "groupAllowlist": ["pinned", "recent", "essentials"]},
    "gridUnitPx": 88,
    "gapPx": 8,
    "columns": 12,
    "groupOrder": ["pinned", "recent", "essentials", "glance"]
  },
  "groups": [
    {
      "id": "pinned",
      "title": {"key": "group.pinned", "fallback": "Pinned"},
      "source": "pinned",
      "defaultTileSize": "medium",
      "columns": 12,
      "tiles": [
        {
          "id": "web-browser",
          "kind": "app",
          "size": "medium",
          "label": {"key": "app.browser", "fallback": "Browser"},
          "icon": "app:",
          "desktopId": "firefox.desktop",
          "launchMode": "host",
          "keywords": ["app.browser.kw.web", "app.browser.kw.internet"]
        },
        {
          "id": "files",
          "kind": "app",
          "size": "medium",
          "label": {"key": "app.files", "fallback": "Files"},
          "icon": "theme:system-file-manager",
          "desktopId": "org.kde.dolphin.desktop"
        },
        {
          "id": "mail",
          "kind": "app",
          "size": "medium",
          "label": {"key": "app.mail", "fallback": "Mail"},
          "icon": "app:",
          "desktopId": "thunderbird.desktop",
          "visibleWhen": {"appInstalled": "thunderbird.desktop"}
        },
        {
          "id": "writer",
          "kind": "app",
          "size": "medium",
          "label": {"key": "app.writer", "fallback": "Documents"},
          "icon": "app:",
          "desktopId": "libreoffice-writer.desktop"
        }
      ]
    },
    {
      "id": "recent",
      "title": {"key": "group.recent", "fallback": "Recent"},
      "source": "recents",
      "max": 6,
      "defaultTileSize": "small",
      "collapsible": true,
      "emptyState": {"key": "group.recent.empty", "fallback": "Nothing opened yet"}
    },
    {
      "id": "essentials",
      "title": {"key": "group.essentials", "fallback": "Essentials"},
      "source": "static",
      "defaultTileSize": "small",
      "tiles": [
        {
          "id": "terminal",
          "kind": "app",
          "size": "small",
          "label": {"key": "app.terminal", "fallback": "Terminal"},
          "icon": "theme:utilities-terminal",
          "desktopId": "org.kde.konsole.desktop"
        },
        {
          "id": "calculator",
          "kind": "app",
          "size": "small",
          "label": {"key": "app.calc", "fallback": "Calculator"},
          "icon": "theme:accessories-calculator",
          "desktopId": "org.kde.kcalc.desktop"
        },
        {
          "id": "system-settings",
          "kind": "action",
          "size": "small",
          "label": {"key": "app.settings", "fallback": "Settings"},
          "icon": "gateos:settings",
          "action": "open-settings"
        },
        {
          "id": "all-apps",
          "kind": "action",
          "size": "small",
          "label": {"key": "app.all", "fallback": "All apps"},
          "icon": "gateos:grid",
          "action": "open-launcher"
        },
        {
          "id": "utilities",
          "kind": "folder",
          "size": "folder",
          "label": {"key": "folder.utilities", "fallback": "Utilities"},
          "icon": "gateos:folder",
          "preview": "grid",
          "openAs": "inline",
          "children": [
            {
              "id": "archive",
              "kind": "app",
              "size": "small",
              "label": {"key": "app.archive", "fallback": "Archive Manager"},
              "icon": "theme:utilities-file-archiver",
              "desktopId": "org.kde.ark.desktop"
            },
            {
              "id": "screenshot",
              "kind": "app",
              "size": "small",
              "label": {"key": "app.screenshot", "fallback": "Screenshot"},
              "icon": "theme:applets-screenshooter",
              "desktopId": "org.kde.spectacle.desktop"
            }
          ]
        }
      ]
    },
    {
      "id": "glance",
      "title": {"key": "group.glance", "fallback": "At a glance"},
      "source": "static",
      "defaultTileSize": "wide",
      "tiles": [
        {
          "id": "calendar-today",
          "kind": "live",
          "size": "wide",
          "label": {"key": "tile.calendar", "fallback": "Today"},
          "icon": "gateos:calendar",
          "providerId": "local-calendar",
          "binding": "calendar.today",
          "component": "calendar",
          "refreshSec": 900,
          "placeholder": {"key": "tile.calendar.empty", "fallback": "No events today"},
          "tapAction": {"kind": "open-app", "desktopId": "org.kde.korganizer.desktop"}
        },
        {
          "id": "weather-now",
          "kind": "live",
          "size": "medium",
          "label": {"key": "tile.weather", "fallback": "Weather"},
          "icon": "gateos:weather",
          "providerId": "weather",
          "binding": "weather.current",
          "component": "metric",
          "refreshSec": 1800,
          "placeholder": {"key": "tile.weather.off", "fallback": "Weather is off"},
          "visibleWhen": {"providerAvailable": "weather", "online": true}
        },
        {
          "id": "system-health",
          "kind": "live",
          "size": "medium",
          "label": {"key": "tile.health", "fallback": "System"},
          "icon": "gateos:pulse",
          "providerId": "system-status",
          "binding": "system.summary",
          "component": "status",
          "refreshSec": 30
        }
      ]
    }
  ],
  "pinned": {"groupId": "pinned", "order": ["web-browser", "files", "mail", "writer"], "maxPins": 24},
  "recents": {
    "enabled": true,
    "max": 6,
    "sources": ["apps", "files"],
    "scope": "environment",
    "excludeGlobs": ["**/.cache/**", "**/*.part"],
    "retentionDays": 30
  },
  "launcher": {
    "enabled": true,
    "columns": 7,
    "rows": 5,
    "pageIndicator": "dots",
    "folders": true,
    "sort": "manual",
    "quickPreview": {
      "enabled": true,
      "hotkey": "Space",
      "maxFileBytes": 33554432,
      "types": ["image", "text", "pdf"],
      "sandboxed": true
    }
  },
  "bottomRegion": {
    "showLabels": true,
    "userCard": {"showAvatar": true, "showFullName": true},
    "items": [
      {
        "id": "user",
        "action": "open-user",
        "label": {"key": "bottom.user", "fallback": "User"},
        "icon": "gateos:user"
      },
      {
        "id": "files",
        "action": "open-files",
        "label": {"key": "bottom.files", "fallback": "Files"},
        "icon": "gateos:folder"
      },
      {
        "id": "settings",
        "action": "open-settings",
        "label": {"key": "bottom.settings", "fallback": "Settings"},
        "icon": "gateos:settings"
      },
      {
        "id": "power",
        "action": "power",
        "label": {"key": "bottom.power", "fallback": "Power"},
        "icon": "gateos:power"
      }
    ]
  },
  "taskbar": {
    "show": true,
    "position": "bottom",
    "heightPx": 44,
    "autoHide": false,
    "search": {
      "show": true,
      "style": "field",
      "widthPx": 280,
      "placeholder": {"key": "search.placeholder", "fallback": "Search apps, files and settings"}
    },
    "taskView": {"show": true, "hotkey": "Meta+Tab", "showVirtualDesktops": true},
    "pinned": [
      {"id": "tb-browser", "desktopId": "firefox.desktop", "icon": "app:"},
      {"id": "tb-files", "desktopId": "org.kde.dolphin.desktop", "icon": "theme:system-file-manager"},
      {"id": "tb-terminal", "desktopId": "org.kde.konsole.desktop", "icon": "theme:utilities-terminal"}
    ],
    "systemArea": ["network", "volume", "battery", "bluetooth", "notifications", "env-indicator"],
    "envIndicator": {"show": true, "style": "pill", "showBrowsingHint": true},
    "clock": {
      "show": true,
      "format": "system",
      "showDate": true,
      "showSeconds": false,
      "calendarPopup": true,
      "secondaryCalendar": "hijri"
    }
  },
  "search": {
    "hotkey": "Ctrl+K",
    "typeToSearch": true,
    "minChars": 1,
    "debounceMs": 120,
    "placeholder": {"key": "search.placeholder", "fallback": "Search apps, files and settings"},
    "providers": [
      {"id": "apps", "weight": 90, "maxResults": 8, "scope": "environment"},
      {"id": "menu-items", "weight": 80, "maxResults": 6},
      {"id": "files", "weight": 60, "maxResults": 8},
      {"id": "settings", "weight": 50, "maxResults": 5},
      {"id": "ultra-ai", "enabled": false, "weight": 10, "maxResults": 1}
    ],
    "ultraAi": {
      "enabled": false,
      "requiresConsent": true,
      "localFirst": true,
      "askLabel": {"key": "search.askAi", "fallback": "Ask Ultra AI"}
    }
  },
  "providers": [
    {
      "id": "local-calendar",
      "manifest": "local-calendar.json",
      "enabled": true,
      "refreshSec": 900,
      "cacheTtlSec": 3600,
      "offline": "stale",
      "scopes": ["calendar:read"],
      "previewAllowed": true,
      "consent": "first-use"
    },
    {
      "id": "system-status",
      "manifest": "system-status.json",
      "enabled": true,
      "refreshSec": 30,
      "cacheTtlSec": 60,
      "offline": "stale",
      "scopes": ["system:read"],
      "previewAllowed": true,
      "consent": "not-required"
    },
    {
      "id": "weather",
      "manifest": "weather.json",
      "enabled": false,
      "refreshSec": 1800,
      "cacheTtlSec": 10800,
      "offline": "stale",
      "scopes": ["location:coarse", "net:weather"],
      "previewAllowed": false,
      "consent": "first-use"
    }
  ],
  "input": {
    "keyboard": {
      "openFullscreen": "Meta",
      "openPopup": "Meta+M",
      "close": "Escape",
      "nextEnvironment": "Ctrl+Tab",
      "gotoEnvironment": "Ctrl+Return",
      "wrapNavigation": false
    },
    "gamepad": {"enabled": false},
    "touch": {"enabled": true, "longPressMs": 500, "edgeSwipeOpen": true, "minTargetPx": 44}
  },
  "performance": {
    "preload": "metadata",
    "openBudgetMs": 100,
    "switchBudgetMs": 5000,
    "maxTilesPerPage": 60,
    "lazyProviderStart": true,
    "iconCache": "memory+disk"
  },
  "a11y": {
    "reduceMotion": "system",
    "highContrastVariant": true,
    "focusVisibleAlways": true,
    "minContrastRatio": 4.5,
    "screenReaderGroupHeadings": true,
    "textScalePercent": 100
  }
}
```

### 4.8 Worked example 2 — `data/menu/gaming/menu.json`

Template `game-grid`, gamepad enabled, big hero tiles, `requiresEnvironment: true` on the tiles that
need the gaming runtime (so launching one from a preview triggers the switch flow in section 6).
Steam is referenced by `.desktop` id only and its icon comes from its own package (`app:`), never
from a Gate-OS icon pack — see section 8.

```json
{
  "schemaVersion": "gateos.menu.v1",
  "environment": "gaming",
  "revision": 1,
  "minShellVersion": "2.0.0",
  "meta": {
    "title": {"key": "env.gaming.title", "fallback": "Gaming"},
    "description": {"key": "env.gaming.desc", "fallback": "Low-latency play and capture"},
    "author": "Ultra-Cube Tech",
    "license": "GPL-3.0-or-later",
    "updatedAt": "2026-11-28T00:00:00Z"
  },
  "i18n": {
    "ar": {
      "env.gaming.title": "الألعاب",
      "group.continue": "متابعة اللعب",
      "group.library": "المكتبة",
      "group.tools": "الأدوات",
      "group.status": "الحالة",
      "sidebar.goto": "انتقل إلى هذه البيئة"
    }
  },
  "theme": {
    "accent": "#7c3aed",
    "accentStrong": "#5b21b6",
    "onAccent": "#f8f7ff",
    "template": "game-grid",
    "tileStyle": "elevated",
    "cornerRadius": 8,
    "density": "roomy",
    "wallpaper": "gateos:violet-grid",
    "backdrop": {"blurPx": 32, "dimPercent": 55},
    "tokens": {"color.accent": "#7c3aed", "radius.lg": "8px", "motion.fast": "90ms"}
  },
  "sidebar": {
    "order": ["everyday", "gaming", "dev", "design", "media", "security", "business"],
    "showLabels": false,
    "labelsToggle": true,
    "position": "auto",
    "widthPx": 72,
    "widthExpandedPx": 240,
    "showStatusDots": true,
    "showActiveMarker": true,
    "gotoButton": {
      "show": true,
      "label": {"key": "sidebar.goto", "fallback": "Go to this environment"},
      "confirm": true,
      "placement": "both"
    }
  },
  "layout": {
    "modes": ["fullscreen", "popup"],
    "defaultMode": "fullscreen",
    "popup": {"widthPx": 720, "heightPx": 760, "groupAllowlist": ["continue", "library"]},
    "gridUnitPx": 104,
    "gapPx": 12,
    "columns": 12,
    "groupOrder": ["continue", "library", "tools", "status"]
  },
  "groups": [
    {
      "id": "continue",
      "title": {"key": "group.continue", "fallback": "Continue playing"},
      "source": "recents",
      "max": 4,
      "defaultTileSize": "hero",
      "collapsible": false,
      "emptyState": {"key": "group.continue.empty", "fallback": "No recent sessions"}
    },
    {
      "id": "library",
      "title": {"key": "group.library", "fallback": "Library"},
      "source": "static",
      "defaultTileSize": "large",
      "columns": 12,
      "tiles": [
        {
          "id": "steam",
          "kind": "app",
          "size": "large",
          "label": {"key": "app.steam", "fallback": "Steam"},
          "icon": "app:",
          "desktopId": "steam.desktop",
          "launchMode": "environment",
          "requiresEnvironment": true,
          "visibleWhen": {"appInstalled": "steam.desktop"},
          "keywords": ["app.steam.kw.library", "app.steam.kw.store"]
        },
        {
          "id": "lutris",
          "kind": "app",
          "size": "wide",
          "label": {"key": "app.lutris", "fallback": "Lutris"},
          "icon": "app:",
          "desktopId": "net.lutris.Lutris.desktop",
          "launchMode": "environment",
          "requiresEnvironment": true,
          "visibleWhen": {"appInstalled": "net.lutris.Lutris.desktop"}
        },
        {
          "id": "retro",
          "kind": "app",
          "size": "wide",
          "label": {"key": "app.retroarch", "fallback": "RetroArch"},
          "icon": "app:",
          "desktopId": "org.libretro.RetroArch.desktop",
          "launchMode": "environment",
          "requiresEnvironment": true,
          "visibleWhen": {"appInstalled": "org.libretro.RetroArch.desktop"}
        },
        {
          "id": "more-games",
          "kind": "folder",
          "size": "folder",
          "label": {"key": "folder.moreGames", "fallback": "More games"},
          "icon": "gateos:folder-game",
          "preview": "stack",
          "openAs": "page",
          "children": [
            {
              "id": "heroic",
              "kind": "app",
              "size": "medium",
              "label": {"key": "app.heroic", "fallback": "Heroic"},
              "icon": "app:",
              "desktopId": "com.heroicgameslauncher.hgl.desktop",
              "requiresEnvironment": true
            },
            {
              "id": "dosbox",
              "kind": "app",
              "size": "medium",
              "label": {"key": "app.dosbox", "fallback": "DOSBox"},
              "icon": "gateos:game-retro",
              "desktopId": "dosbox-staging.desktop"
            }
          ]
        }
      ]
    },
    {
      "id": "tools",
      "title": {"key": "group.tools", "fallback": "Tools"},
      "source": "static",
      "defaultTileSize": "small",
      "tiles": [
        {
          "id": "capture",
          "kind": "app",
          "size": "small",
          "label": {"key": "app.obs", "fallback": "Capture"},
          "icon": "gateos:record",
          "desktopId": "com.obsproject.Studio.desktop",
          "requiresEnvironment": true
        },
        {
          "id": "voice",
          "kind": "app",
          "size": "small",
          "label": {"key": "app.voice", "fallback": "Voice chat"},
          "icon": "gateos:headset",
          "desktopId": "org.mumble.Mumble.desktop"
        },
        {
          "id": "perf-overlay",
          "kind": "action",
          "size": "small",
          "label": {"key": "app.perfOverlay", "fallback": "Performance overlay"},
          "icon": "gateos:gauge",
          "action": "open-settings"
        },
        {
          "id": "controller-setup",
          "kind": "action",
          "size": "small",
          "label": {"key": "app.controller", "fallback": "Controller setup"},
          "icon": "gateos:gamepad",
          "action": "open-settings",
          "visibleWhen": {"inputDevice": "gamepad"}
        }
      ]
    },
    {
      "id": "status",
      "title": {"key": "group.status", "fallback": "Status"},
      "source": "static",
      "defaultTileSize": "wide",
      "tiles": [
        {
          "id": "gpu-status",
          "kind": "live",
          "size": "wide",
          "label": {"key": "tile.gpu", "fallback": "GPU"},
          "icon": "gateos:chip",
          "providerId": "system-status",
          "binding": "system.gpu",
          "component": "metric",
          "refreshSec": 15,
          "placeholder": {"key": "tile.gpu.na", "fallback": "GPU data unavailable"}
        },
        {
          "id": "friends-online",
          "kind": "live",
          "size": "medium",
          "label": {"key": "tile.friends", "fallback": "Friends online"},
          "icon": "gateos:users",
          "providerId": "game-status",
          "binding": "game.friends",
          "component": "list",
          "refreshSec": 300,
          "placeholder": {"key": "tile.friends.off", "fallback": "Not connected"},
          "visibleWhen": {"providerAvailable": "game-status", "online": true},
          "adaptive": false
        },
        {
          "id": "session-suggestion",
          "kind": "live",
          "size": "medium",
          "label": {"key": "tile.suggestion", "fallback": "Suggested"},
          "icon": "gateos:sparkle",
          "providerId": "ultra-ai",
          "binding": "ai.gaming.suggestion",
          "component": "text",
          "refreshSec": 3600,
          "placeholder": {"key": "tile.suggestion.off", "fallback": "Ultra AI is off"},
          "visibleWhen": {"providerAvailable": "ultra-ai"},
          "adaptive": true
        }
      ]
    }
  ],
  "pinned": {"groupId": "library", "order": ["steam", "lutris", "retro"], "maxPins": 12},
  "recents": {
    "enabled": true,
    "max": 4,
    "sources": ["games", "apps"],
    "scope": "environment",
    "retentionDays": 60
  },
  "launcher": {
    "enabled": true,
    "columns": 6,
    "rows": 4,
    "pageIndicator": "dots",
    "folders": true,
    "sort": "frequency",
    "quickPreview": {"enabled": false, "sandboxed": true}
  },
  "bottomRegion": {
    "showLabels": true,
    "items": [
      {
        "id": "user",
        "action": "open-user",
        "label": {"key": "bottom.user", "fallback": "User"},
        "icon": "gateos:user"
      },
      {
        "id": "files",
        "action": "open-files",
        "label": {"key": "bottom.files", "fallback": "Files"},
        "icon": "gateos:folder"
      },
      {
        "id": "settings",
        "action": "open-settings",
        "label": {"key": "bottom.settings", "fallback": "Settings"},
        "icon": "gateos:settings"
      },
      {
        "id": "power",
        "action": "power",
        "label": {"key": "bottom.power", "fallback": "Power"},
        "icon": "gateos:power"
      }
    ]
  },
  "taskbar": {
    "show": true,
    "position": "bottom",
    "heightPx": 48,
    "autoHide": true,
    "search": {"show": true, "style": "icon"},
    "taskView": {"show": true, "hotkey": "Meta+Tab", "showVirtualDesktops": false},
    "pinned": [
      {"id": "tb-steam", "desktopId": "steam.desktop", "icon": "app:"},
      {"id": "tb-voice", "desktopId": "org.mumble.Mumble.desktop", "icon": "gateos:headset"},
      {"id": "tb-browser", "desktopId": "firefox.desktop", "icon": "app:"}
    ],
    "systemArea": ["network", "volume", "notifications", "env-indicator"],
    "envIndicator": {"show": true, "style": "icon-label", "showBrowsingHint": true},
    "clock": {"show": true, "format": "24h", "showDate": false, "calendarPopup": false}
  },
  "search": {
    "hotkey": "Ctrl+K",
    "typeToSearch": true,
    "providers": [
      {"id": "apps", "weight": 95, "maxResults": 10, "scope": "environment"},
      {"id": "menu-items", "weight": 70, "maxResults": 6},
      {"id": "files", "weight": 30, "maxResults": 4},
      {"id": "settings", "weight": 40, "maxResults": 4},
      {"id": "ultra-ai", "enabled": false, "weight": 10, "maxResults": 1}
    ],
    "ultraAi": {"enabled": false, "requiresConsent": true, "localFirst": true}
  },
  "providers": [
    {
      "id": "system-status",
      "manifest": "system-status.json",
      "enabled": true,
      "refreshSec": 15,
      "cacheTtlSec": 60,
      "offline": "stale",
      "scopes": ["system:read", "gpu:read"],
      "previewAllowed": true,
      "consent": "not-required"
    },
    {
      "id": "game-status",
      "manifest": "game-status.json",
      "enabled": false,
      "refreshSec": 300,
      "cacheTtlSec": 900,
      "offline": "placeholder",
      "scopes": ["game:presence"],
      "previewAllowed": false,
      "consent": "first-use"
    },
    {
      "id": "ultra-ai",
      "manifest": "ultra-ai.json",
      "enabled": false,
      "refreshSec": 3600,
      "cacheTtlSec": 7200,
      "offline": "hide",
      "scopes": ["ai:suggest"],
      "previewAllowed": false,
      "consent": "every-session"
    }
  ],
  "input": {
    "keyboard": {"openFullscreen": "Meta", "openPopup": "Meta+M", "close": "Escape", "wrapNavigation": true},
    "gamepad": {
      "enabled": true,
      "mapping": "generic",
      "analogDeadzone": 0.25,
      "repeatDelayMs": 260,
      "actions": {
        "activate": "south",
        "back": "east",
        "nextGroup": "r1",
        "prevGroup": "l1",
        "nextEnvironment": "r2",
        "prevEnvironment": "l2",
        "search": "north"
      }
    },
    "touch": {"enabled": true, "longPressMs": 450, "edgeSwipeOpen": true, "minTargetPx": 48}
  },
  "performance": {
    "preload": "metadata+icons",
    "openBudgetMs": 100,
    "switchBudgetMs": 15000,
    "maxTilesPerPage": 40,
    "lazyProviderStart": true,
    "iconCache": "memory+disk"
  },
  "a11y": {
    "reduceMotion": "system",
    "highContrastVariant": true,
    "focusVisibleAlways": true,
    "minContrastRatio": 4.5,
    "screenReaderGroupHeadings": true,
    "textScalePercent": 100
  }
}
```

### 4.9 Remaining five environments — template and accent assignment

For completeness, the per-environment template/accent table the other five files must follow
(requirement 5). Accents are proposals that still need a contrast audit against both the light and
dark token sets from `docs/design/tokens.css`.

| Environment | `theme.template` | Accent (proposed) | Layout character |
| --- | --- | --- | --- |
| `everyday` | `calm-grid` | `#d9583f` | Even medium tiles, generous spacing, recents prominent |
| `gaming` | `game-grid` | `#7c3aed` | Hero art tiles, roomy density, gamepad focus ring |
| `dev` | `dev-board` | `#1261a0` | Dense two-column board: projects left, services/status right |
| `design` | `project-shelf` | `#b8528a` | Horizontal shelves of recent project thumbnails, large previews |
| `media` | `media-wall` | `#277d57` | Full-bleed large tiles, 10-foot type scale, remote/gamepad first |
| `security` | `terminal-screen` | `#2f7f6f` | Monospace, single-column list, no live network tiles by default |
| `business` | `exec-board` | `#a96616` | KPI metric tiles top row, documents and calendar below |

## 5. PROPOSED — component architecture and new files

### 5.1 Runtime components

```mermaid
flowchart LR
    subgraph Session["Plasma Wayland session (KWin)"]
        PS["plasmashell"] --> PL["gateos.menu plasmoid shim"]
        PL --> QM["gateos.menu QML module"]
        QM --> MD["MenuModel (C++/QML)"]
        QM --> IC["IconProvider"]
        QM --> AI2["AppIndex (.desktop)"]
        QM --> TB["TileBroker client"]
        QM --> GP["GamepadBridge (evdev)"]
    end
    MD --> LOAD["gateos-menud: load + merge + validate"]
    LOAD --> DEF["/usr/share/gateos/menu/*"]
    LOAD --> OVR["~/.config/gateos/menu/*.overrides.json"]
    TB --> BROKER["gateos-tiled (tile broker, user service)"]
    BROKER --> PROV["provider processes (sandboxed)"]
    QM --> API["Control API / WebSocket (existing)"]
    API --> ORCH["switch orchestrator (existing)"]
```

Boundaries that matter:

- The QML module never reads a file itself. `gateos-menud` (a D-Bus activated user service, or a
  thin library linked into the plasmoid — decide in GM-02 after the open-latency measurement) owns
  loading, schema validation, merge, atomic override writes and change notification.
- The QML module never talks to providers directly. `gateos-tiled` is the only process that polls or
  receives pushes, and it hands the menu validated, size-capped JSON payloads.
- Switching goes through the existing Control API (`gateos_manager/api/server.py`,
  `POST /switch/{name}`) and the existing orchestrator. The menu adds no new privileged path.
- Reusing the existing contract: the menu subscribes to the same switch events that
  `gateos_manager/ui/shell_adapter.py` defines (`on_switch_start`, `on_switch`,
  `on_env_list_changed`), delivered over the existing WebSocket (`gateos_manager/api/websocket.py`).

### 5.2 New files this plan creates (nothing here exists today)

```text
schemas/menu.schema.json
schemas/menu-overrides.schema.json
schemas/tile-provider.schema.json

data/menu/_shared/tokens.json            # generated from docs/design/tokens.json
data/menu/_shared/icons.map.json         # gateos:<id> -> file + license entry
data/menu/everyday/menu.json
data/menu/gaming/menu.json
data/menu/dev/menu.json
data/menu/design/menu.json
data/menu/media/menu.json
data/menu/security/menu.json
data/menu/business/menu.json
data/tile-providers/system-status.json
data/tile-providers/local-calendar.json
data/tile-providers/weather.json
data/tile-providers/game-status.json
data/tile-providers/ultra-ai.json

shell/plasmoid/io.gateos.menu/metadata.json          # kpackage, Plasma/Applet
shell/plasmoid/io.gateos.menu/contents/ui/main.qml   # shim: compact + full representation
shell/lnf/io.gateos.lookandfeel/metadata.json        # kpackage, Plasma/LookAndFeel
shell/lnf/io.gateos.lookandfeel/contents/...         # defaults layout, colors, splash
shell/qml/gateos/menu/qmldir
shell/qml/gateos/menu/GateMenu.qml                   # root, mode-agnostic
shell/qml/gateos/menu/EnvironmentSidebar.qml
shell/qml/gateos/menu/BottomRegion.qml
shell/qml/gateos/menu/GroupView.qml
shell/qml/gateos/menu/Tile.qml
shell/qml/gateos/menu/tiles/{AppTile,FolderTile,LiveTile,ActionTile,WebTile}.qml
shell/qml/gateos/menu/templates/{CalmGrid,GameGrid,DevBoard,ProjectShelf,MediaWall,
                                 TerminalScreen,ExecBoard}.qml
shell/qml/gateos/menu/LauncherGrid.qml               # macOS-style paged grid
shell/qml/gateos/menu/SearchPalette.qml
shell/qml/gateos/menu/Taskbar.qml
shell/qml/gateos/menu/SwitchFlow.qml                 # confirm / progress / rollback toast
shell/qml/gateos/menu/Theme.qml                      # token singleton
shell/harness/menu-harness.qml                       # offscreen host for CI screenshots
shell/harness/render.py                              # drives the harness, writes PNGs

gateos_manager/menu/__init__.py
gateos_manager/menu/loader.py        # validate + merge + atomic write
gateos_manager/menu/model.py         # dataclasses mirroring the schema
gateos_manager/menu/overrides.py
gateos_manager/menu/recents.py
gateos_manager/menu/search.py
gateos_manager/tiles/__init__.py
gateos_manager/tiles/broker.py       # gateos-tiled
gateos_manager/tiles/provider.py     # provider manifest loading + sandbox launch
gateos_manager/tiles/cache.py

apps/gate-menu-settings/             # the menu settings app (requirement 13)

assets/icons/ICONS.manifest.json
assets/icons/LICENSES/*.txt
assets/icons/svg/*.svg
assets/wallpapers/*.avif

scripts/validate-menus.sh
scripts/check-icon-licenses.py
scripts/render-menu-screenshots.py

tests/test_menu_schema.py
tests/test_menu_merge.py
tests/test_menu_browse_no_spawn.py
tests/test_tile_broker.py
tests/test_perf_menu_open.py
tests/fixtures/menu-merge/**
tests/visual/baselines/web/**
tests/visual/baselines/native/**
tests/visual/fixtures/providers/*.json

docs/decisions/ADR-0003-gate-menu-component.md
docs/ui-ux/gate-menu-schema.md
docs/benchmarks/menu-open.md
```

## 6. PROPOSED — browse-vs-switch interaction model

The owner's recommendation is adopted literally: **selecting an environment in the sidebar only
browses it.** A switch starts only from an explicit affordance or from launching a tile that
declares `requiresEnvironment: true`.

### 6.1 State machine

```mermaid
stateDiagram-v2
    [*] --> Hidden
    Hidden --> Opening: OPEN(mode)
    Opening --> Browsing: READY
    Opening --> Hidden: ESC
    Browsing --> Previewing: SELECT_ENV(e) [e != active]
    Previewing --> Previewing: SELECT_ENV(f) [f != active, f != e]
    Previewing --> Browsing: SELECT_ENV(active)
    Browsing --> Launching: LAUNCH(t) [!t.requiresEnvironment]
    Previewing --> Launching: LAUNCH(t) [!t.requiresEnvironment]
    Previewing --> Confirming: GOTO_ENV
    Previewing --> Confirming: LAUNCH(t) [t.requiresEnvironment]
    Confirming --> Switching: CONFIRM [g_available && g_policy && g_notBusy]
    Confirming --> Previewing: CANCEL
    Confirming --> Previewing: DENIED [!g_available || !g_policy]
    Switching --> Browsing: SWITCH_OK
    Switching --> RollingBack: SWITCH_FAIL
    Switching --> RollingBack: TIMEOUT(switchBudgetMs)
    RollingBack --> Previewing: ROLLBACK_OK
    RollingBack --> Recovery: ROLLBACK_FAIL
    Recovery --> Hidden: OPEN_RECOVERY
    Launching --> Hidden: LAUNCHED
    Browsing --> Hidden: ESC
    Previewing --> Hidden: ESC
    Browsing --> Hidden: BACK_TO_DESKTOP
    Previewing --> Hidden: BACK_TO_DESKTOP
```

### 6.2 States, and exactly what is loaded in each

| State | Visible | Loaded / started | Explicitly NOT done |
| --- | --- | --- | --- |
| `Hidden` | nothing | plasmoid instance resident; active environment's `menu.json` parsed and cached in memory; icon disk cache warm | no provider polling for inactive envs |
| `Opening` | backdrop + skeleton | first frame from the cached model; `openBudgetMs` timer running | no file I/O on the open path (the model is pre-parsed; a `menu.json` change arrives via inotify, not on open) |
| `Browsing` | active env's menu | provider subscriptions for the **active** env only; recents query (local index) | nothing for other envs beyond sidebar icon + label |
| `Previewing` | previewed env's menu, with a persistent "You are still in <active>" banner | previewed env's `menu.json` + merged overrides (file read, <1 ms typical), its icon set, and cached-only provider values; providers with `previewAllowed: true` may serve **cache only**, never a fresh poll | **no container start, no systemd unit start, no profile change, no provider network call, no Waydroid, no Odoo, no Kodi** |
| `Confirming` | modal sheet naming the environment, what will start, and the estimated cost | manifest read + signature/digest check; consent prompt for `security` | nothing started yet |
| `Switching` | progress sheet with a cancel button, driven by WebSocket stage events | `POST /switch/{name}`; the existing orchestrator does stop → profile → start | the menu does not touch systemd/podman itself |
| `RollingBack` | progress + "restoring <previous>" | orchestrator rollback path (already implemented and tested) | no retry loop; one attempt |
| `Recovery` | full-screen recovery panel: open a terminal, view the log, retry, reboot | nothing automatic | never traps the user: `BACK_TO_DESKTOP` and the global hotkey stay live |
| `Launching` | menu closing | `.desktop` activation via the existing launcher service | no shell string is ever constructed from `menu.json` |

### 6.3 Events

| Event | Source | Payload |
| --- | --- | --- |
| `OPEN(mode)` | `Meta` / `Meta+M` / panel click / touch edge swipe | `fullscreen` or `popup` |
| `SELECT_ENV(e)` | sidebar click, `Ctrl+Tab`, gamepad `r2`/`l2` | environment id |
| `GOTO_ENV` | "Go to this environment" button, `Ctrl+Return`, gamepad `start` | previewed env id |
| `LAUNCH(t)` | tile activation, search result, taskbar pin | tile id |
| `CONFIRM` / `CANCEL` | confirmation sheet | — |
| `SWITCH_OK` / `SWITCH_FAIL` | WebSocket switch event (existing `shell_adapter` contract) | env id, detail |
| `TIMEOUT` | local timer `performance.switchBudgetMs` | — |
| `ESC` | `Escape`, gamepad `east`, click outside (popup) | — |
| `BACK_TO_DESKTOP` | bottom-region/global action, always present | — |
| `MENU_CHANGED` | inotify on default or override file | env id (re-parse, keep state) |

### 6.4 Guards

| Guard | Definition | Failure behaviour |
| --- | --- | --- |
| `g_available` | the environment manifest exists, parses, and (in release mode) its signature and `spec.menu.digest` verify | `DENIED` with the reason; the sidebar entry gets a warning badge; browsing still allowed |
| `g_policy` | capability/consent policy allows activation now (e.g. `security` requires explicit consent, per `docs/environments/security.md` and `gateos_manager/security/policy.py`) | `DENIED` with the consent prompt |
| `g_notBusy` | no switch in flight | the `GOTO_ENV` affordance is disabled with a tooltip naming the in-flight target |
| `g_appPresent` | the tile's `desktopId` resolves in the target environment's app index | tile is rendered disabled, not hidden, with "not installed" |

### 6.5 Failure handling: rollback and toast

1. On `SWITCH_FAIL` or `TIMEOUT`, the menu stops showing progress and enters `RollingBack`. The
   orchestrator's own rollback runs (stop started resources, restore the previous profile) — the
   behaviour already covered by `tests/test_switch_failure_shutdown_hook.py`.
2. On `ROLLBACK_OK`: return to `Previewing` of the attempted environment, with a toast:
   "Couldn't switch to Gaming. You are still in Everyday." Buttons: **Details** (opens the switch
   log) and **Try again**. Arabic example: "تعذر الانتقال إلى الألعاب. لا تزال في اليومي."
   The toast is a notification, not a modal; the menu stays usable.
3. On `ROLLBACK_FAIL`: enter `Recovery`. This is the only state with a loud, persistent banner. It
   offers a terminal, the log, retry, and reboot, and it never removes `BACK_TO_DESKTOP`, honouring
   `docs/architecture/INTEGRATION.md`: "no dedicated shell may trap the user".
4. Every transition out of `Switching` emits a telemetry event through the existing emitter
   (`gateos_manager/telemetry/emitter.py`): `menu.switch.requested`, `menu.switch.ok`,
   `menu.switch.failed`, `menu.switch.rolled_back`, `menu.switch.recovery`, each with the target env
   and duration, and no secrets.

### 6.6 Testable assertions for this model

- `tests/test_menu_browse_no_spawn.py`: snapshot the process table and the active systemd user units,
  drive `SELECT_ENV` across all seven environments through the headless harness, snapshot again,
  assert the sets are identical. This is the machine-checkable form of requirement 11 and of the
  owner's recommendation.
- A state-machine unit test enumerating all (state, event) pairs, asserting that no path reaches
  `Switching` without passing `Confirming`, and that `BACK_TO_DESKTOP` is accepted in every state
  except `Switching`/`RollingBack` (where it is queued, not dropped).

## 7. PROPOSED — live-tile data provider interface (contract only)

This section defines a contract, not an implementation. It deliberately reuses two schemas that
already exist in the repository: `schemas/ui-spec.schema.json` (`gateos.ui.v1`) for payload shape and
`schemas/connector-manifest.schema.json` (`gateos.connector.v1`) for the scope/privacy/signature
vocabulary.

### 7.1 Provider manifest `gateos.tile-provider.v1`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://gate-os.ucubetech.com/schemas/tile-provider.v1.json",
  "title": "Gate-OS Tile Data Provider",
  "type": "object",
  "required": ["schemaVersion", "id", "title", "transport", "bindings", "permissions", "privacyClass"],
  "additionalProperties": false,
  "properties": {
    "schemaVersion": {"const": "gateos.tile-provider.v1"},
    "id": {"type": "string", "pattern": "^[a-z0-9][a-z0-9-]{1,63}$"},
    "title": {"type": "string", "maxLength": 120},
    "vendor": {"type": "string", "maxLength": 120},
    "version": {"type": "string", "pattern": "^\\d+\\.\\d+\\.\\d+$"},
    "transport": {
      "type": "object",
      "required": ["mode", "exec"],
      "additionalProperties": false,
      "properties": {
        "mode": {"type": "string", "enum": ["poll", "push", "hybrid"]},
        "exec": {
          "type": "string",
          "pattern": "^/usr/libexec/gateos/tile-providers/[a-z0-9-]{2,64}$",
          "description": "Fixed install prefix. The broker refuses any other path."
        },
        "protocol": {"const": "jsonl-stdio", "description": "One JSON object per line on stdout; requests on stdin."},
        "startupTimeoutMs": {"type": "integer", "minimum": 100, "maximum": 10000, "default": 2000},
        "responseTimeoutMs": {"type": "integer", "minimum": 100, "maximum": 30000, "default": 5000},
        "maxPayloadBytes": {"type": "integer", "minimum": 256, "maximum": 262144, "default": 16384}
      }
    },
    "bindings": {
      "type": "array",
      "minItems": 1,
      "maxItems": 32,
      "items": {
        "type": "object",
        "required": ["name", "component"],
        "additionalProperties": false,
        "properties": {
          "name": {"type": "string", "pattern": "^[a-z0-9_.-]{1,120}$"},
          "component": {
            "type": "string",
            "enum": ["text", "metric", "list", "calendar", "status", "image", "chart"]
          },
          "minRefreshSec": {"type": "integer", "minimum": 5, "maximum": 86400, "default": 300},
          "defaultRefreshSec": {"type": "integer", "minimum": 5, "maximum": 86400, "default": 900},
          "schema": {
            "type": "string",
            "const": "gateos.ui.v1#tile",
            "description": "Payload must validate against the tile subset of schemas/ui-spec.schema.json."
          }
        }
      }
    },
    "permissions": {
      "type": "object",
      "required": ["network", "filesystem"],
      "additionalProperties": false,
      "properties": {
        "network": {"type": "string", "enum": ["none", "connector-only", "localhost"]},
        "connectorId": {"type": "string", "pattern": "^[a-z0-9-]{3,64}$"},
        "filesystem": {
          "type": "array",
          "maxItems": 8,
          "items": {
            "type": "object",
            "required": ["path", "mode"],
            "additionalProperties": false,
            "properties": {
              "path": {"type": "string", "maxLength": 200},
              "mode": {"type": "string", "enum": ["ro"]}
            }
          }
        },
        "devices": {"type": "array", "maxItems": 4, "items": {"type": "string", "enum": ["gpu-stats", "battery", "sensors"]}},
        "dbus": {"type": "array", "maxItems": 8, "items": {"type": "string", "maxLength": 120}},
        "seccompProfile": {"type": "string", "enum": ["gateos-default", "gateos-security"], "default": "gateos-default"},
        "apparmorProfile": {"type": "string", "maxLength": 80}
      }
    },
    "scopes": {
      "type": "array",
      "minItems": 1,
      "maxItems": 20,
      "items": {"type": "string", "pattern": "^[a-z0-9_:.-]{1,80}$"}
    },
    "privacyClass": {"type": "string", "enum": ["public", "personal", "sensitive"]},
    "consent": {"type": "string", "enum": ["not-required", "first-use", "every-session"], "default": "first-use"},
    "cache": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "ttlSec": {"type": "integer", "minimum": 0, "maximum": 604800, "default": 3600},
        "maxBytes": {"type": "integer", "minimum": 0, "maximum": 1048576, "default": 65536},
        "persist": {"type": "boolean", "default": true},
        "encryptAtRest": {
          "type": "boolean",
          "default": false,
          "description": "Required true when privacyClass is sensitive; enforced by the broker."
        }
      }
    },
    "offline": {"type": "string", "enum": ["stale", "placeholder", "hide"], "default": "stale"},
    "failure": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "retries": {"type": "integer", "minimum": 0, "maximum": 5, "default": 2},
        "backoff": {"type": "string", "enum": ["fixed", "exponential"], "default": "exponential"},
        "circuitBreakAfter": {"type": "integer", "minimum": 1, "maximum": 20, "default": 3},
        "circuitResetSec": {"type": "integer", "minimum": 30, "maximum": 86400, "default": 900}
      }
    },
    "signature": {
      "type": "object",
      "required": ["algorithm", "keyId", "payloadDigest"],
      "additionalProperties": false,
      "properties": {
        "algorithm": {"const": "ed25519"},
        "keyId": {"type": "string", "maxLength": 120},
        "payloadDigest": {"type": "string", "pattern": "^sha256:[a-f0-9]{64}$"}
      }
    }
  }
}
```

### 7.2 Wire protocol

The broker (`gateos-tiled`) speaks line-delimited JSON over the provider's stdin/stdout. Providers
are short-lived for `poll` mode (spawn, answer, exit) and long-lived for `push`/`hybrid`.

Request (broker to provider):

```json
{"op": "fetch", "requestId": "r-7f3", "binding": "weather.current", "locale": "ar-SA",
 "units": "metric", "deadlineMs": 5000}
```

Response (provider to broker):

```json
{"op": "value", "requestId": "r-7f3", "binding": "weather.current", "ttlSec": 1800,
 "payload": {"component": "metric", "label": "Riyadh", "value": "24", "unit": "\u00b0C",
             "detail": "Clear", "asOf": "2026-11-28T09:40:00Z"}}
```

Push update (long-lived provider, unsolicited):

```json
{"op": "update", "binding": "game.friends", "ttlSec": 300,
 "payload": {"component": "list", "items": [{"primary": "amal", "secondary": "in a match"}]}}
```

Error:

```json
{"op": "error", "requestId": "r-7f3", "code": "upstream-unavailable",
 "message": "host unreachable", "retryAfterSec": 300}
```

Broker rules, all enforced before anything reaches QML:

1. The payload is validated against the `gateos.ui.v1` tile subset. Invalid, oversized
   (`maxPayloadBytes`) or wrongly-typed payloads are dropped, counted, and replaced by the
   placeholder. A provider that fails validation three times is circuit-broken.
2. All strings are treated as plain text: length-capped (label 120, detail 240, list item 120, max
   20 items), stripped of control characters, never interpreted as markup, URLs, QML or format
   strings. `Text` elements are rendered with `textFormat: Text.PlainText`.
3. The provider cannot name a component outside the enum, cannot supply an icon path, cannot supply
   a colour, and cannot supply an action. Appearance stays under `menu.json` and the theme.
4. The provider runs as the user, with `permissions.seccompProfile` applied (`profiles/seccomp/`
   already contains `gateos-default.json` and `gateos-security.json`) and no network namespace at all
   unless `permissions.network` says otherwise. `connector-only` means egress is restricted to the
   hosts declared by the referenced `gateos.connector.v1` manifest.

### 7.3 Polling, caching and offline behaviour

- **Effective refresh** = `max(binding.minRefreshSec, menu.providers[].refreshSec or
  binding.defaultRefreshSec)`. Clamped so a menu author cannot create a hot loop.
- Polling runs only while the menu is visible **and** the tile is on screen, plus one refresh on
  open if the cached value is older than `ttlSec`. A hidden menu polls nothing. A previewed
  environment polls nothing (`previewAllowed` only unlocks cache reads).
- Timers are jittered by ±10% and coalesced into a single wake-up per provider to avoid a timer
  storm on a laptop.
- Cache lives at `$XDG_CACHE_HOME/gateos/tiles/<providerId>/<binding>.json` with `ttlSec`,
  `maxBytes` and an `asOf` timestamp. `privacyClass: sensitive` forces `encryptAtRest` via the
  session keyring; the broker refuses to start such a provider if the keyring is unavailable.
- **Offline** (no route, or `online: false`): `stale` renders the last value with a visible "as of
  HH:mm" and a dimmed state; `placeholder` renders `tile.placeholder`; `hide` removes the tile and
  reflows the group. Default is `stale` because a dimmed old number is more useful than a hole.
- **Failure placeholder** is always the tile's own `placeholder` text plus a small warning glyph and
  an optional "Retry" on hover/focus. The provider's `message` is never shown in the tile; it goes
  to the log and to the tile's detail popup, truncated to 160 characters.

### 7.4 Permissions and consent

- Default deny. A provider does nothing until (a) its binding appears in a `menu.json`, (b) its
  manifest validates and (in release mode) its Ed25519 signature verifies, and (c) consent is
  recorded in the user's override file under `providerConsent`.
- `consent: first-use` prompts once, naming the provider, the scopes and the privacy class, with
  "Not now" as the default-focused button. `every-session` re-prompts per login (used for Ultra AI).
- A shipped default `menu.json` must never set a provider's consent; the schema has no field for it,
  and `providers[].enabled: true` only means "offer it", never "grant it". Weather and Ultra AI are
  shipped `enabled: false` in both worked examples.
- Revocation is immediate: clearing consent in the menu settings app kills the provider process,
  purges its cache directory and re-renders affected tiles as placeholders.

### 7.5 How Ultra AI plugs in without executing UI code

Ultra AI is **one provider among many**, with no privileged path:

1. It registers as `data/tile-providers/ultra-ai.json`, `privacyClass: sensitive`,
   `permissions.network: connector-only` with a `gateos.connector.v1` connector, `consent:
   every-session`, `offline: hide`.
2. It can do exactly two things: (a) return payloads for bindings referenced by tiles whose
   `adaptive` flag is `true`, and (b) answer the search provider `ultra-ai` with a single text
   result. Both paths carry data only.
3. For anything structural — proposing a new tile, a new group or a reordering — it must emit a
   `gateos.ui.v1` spec, which goes through the existing policy gate described in
   `docs/ai-native/SPEC.md` and implemented in `gateos_manager/ai_native/policy.py`: schema check,
   component allowlist, capability check, **preview**, explicit user accept, audit-log entry,
   reversible. An accepted proposal is written into the user's override file as ordinary
   `added`/`tileOrder` entries, so it is visible, diffable and resettable like any manual change.
4. Hard limits, restating the existing principle that model output is untrusted data:
   - no QML, JS, CSS, HTML, SVG, image bytes, font, URL or file path may originate from Ultra AI;
   - `component` must be one of the allowlisted renderers, which are pre-compiled QML files shipped
     in our package and selected by a `switch`, never loaded by name from a provider string;
   - no `action`, `exec`, `desktopId` or `url` field is accepted from a provider payload, so a tile
     can never be made to launch something the user did not configure;
   - rate limit: at most one structural proposal per environment per hour, and proposals are only
     generated while the menu is open and focused;
   - every accept/reject is recorded in the audit log with the proposal digest.
5. The same contract makes adaptive tiles testable: `tests/visual/fixtures/providers/ultra-ai.json`
   supplies deterministic payloads, so an "AI tile" screenshot is as reproducible as any other.

## 8. PROPOSED — icon set and license strategy

### 8.1 Starting position

**VERIFIED:** `assets/` contains one file, `assets/logo.svg`. `docs/LICENSES-AND-THIRD-PARTY.md` L31
lists "Fonts/icons/wallpapers — Branding/UI — Pending per asset". `.github/workflows/ci.yml` has no
asset-license job. So requirement 7 starts from zero, which is the best possible position: nothing
has to be audited retroactively.

### 8.2 The two-source rule

The decisive design choice is to **not** vendor application icons at all.

| Icon class | Source | Redistributed by Gate-OS? |
| --- | --- | --- |
| UI chrome (search, folder, power, user, settings, chevrons, badges, gamepad glyphs) | vendored Gate-OS pack | yes |
| Environment glyphs (seven sidebar icons) | drawn in-house for Gate-OS | yes |
| Category glyphs (games, media, security, business...) | vendored Gate-OS pack | yes |
| Installed application icons | the application's own package, via `iconRef` `app:` or the system icon theme via `theme:` | **no** |
| Third-party brand marks (Steam, Discord, Spotify, Windows, Apple, Google, Office...) | never | **no** |

This is what `iconRef` in the schema encodes: `gateos:` resolves inside our audited pack, `theme:`
resolves in the system icon theme at runtime, `app:` resolves from the target `.desktop` entry. There
is no file-path form, so no `menu.json` — shipped, admin, user, or AI-proposed — can point at an
arbitrary image.

### 8.3 Candidate packs with verified licenses

Licenses below were read from each project's upstream license file on 2026-11-28 (recorded here as
evidence; CI re-verifies the exact vendored commit, see 8.5).

| Pack | License as published upstream | Verified how | Fit |
| --- | --- | --- | --- |
| Lucide | ISC, plus MIT for the ~110 icons inherited from Feather (both license texts are in the one `LICENSE` file, which enumerates the Feather-derived names) | fetched `lucide-icons/lucide` `LICENSE` | **Primary candidate.** Permissive, no brand category at all, consistent 24px stroke grid, 1,500+ glyphs |
| Tabler Icons | MIT | fetched `tabler/tabler-icons` `LICENSE` | **Secondary candidate.** MIT, very large set, includes brand icons in a separate `brands` directory that must be excluded at vendor time |
| Breeze Icons (KDE) | copyleft; the repository ships `COPYING.LIB` containing the **LGPL v2.1** text, and newer releases carry per-file SPDX tags via REUSE | fetched `KDE/breeze-icons` `COPYING.LIB` | **Runtime fallback, not vendored.** Already installed by `iso/config/package-lists/desktop.list.chroot` (`breeze`, `kde-style-breeze`), so `theme:` lookups resolve without us redistributing anything new |
| Papirus | GPL-3.0 (repository `LICENSE` is the GPLv3 text) | fetched `PapirusDevelopmentTeam/papirus-icon-theme` `LICENSE` | Compatible with Gate-OS's own GPL-3.0-or-later, but copyleft on artwork complicates downstream reuse; keep as an optional user-selectable theme, not the base pack |
| Simple Icons | CC0-1.0 | not fetched — **irrelevant** | **Banned.** The set consists entirely of brand marks; CC0 on the SVG does not license the trademark |
| Font Awesome Free | icons CC-BY-4.0, fonts SIL OFL 1.1, code MIT, with a `brands` family | not fetched | Not recommended: attribution burden plus a large brand family that must be stripped |

**Recommendation:** base the Gate-OS pack on **Lucide (ISC/MIT)**, fill gaps from **Tabler (MIT)**,
draw the seven environment glyphs in-house, and rely on the already-installed **Breeze** theme for
`theme:` lookups. Rationale: permissive licenses keep the artwork reusable by downstream rebuilds
and by the web simulator; neither pack carries a brand family we would have to police beyond a
single excluded directory; both are plain single-colour SVG, which makes per-environment accent
tinting a `ColorOverlay`/`currentColor` operation rather than seven redraws.

The per-pack license review is a gate, not a formality: each pack enters the tree through one PR that
must be approved by the license-compliance-auditor role (`.github/agents/license-compliance-auditor.agent.md`)
and recorded as a new row in `docs/LICENSES-AND-THIRD-PARTY.md`.

### 8.4 Rule set (normative)

1. Only SPDX ids on the allowlist may be vendored: `ISC`, `MIT`, `Apache-2.0`, `CC0-1.0`,
   `CC-BY-4.0` (with attribution file), `GPL-3.0-or-later`, `LGPL-3.0-or-later`, `OFL-1.1`.
2. No proprietary artwork, no redrawn imitation of proprietary artwork, no Apple or Microsoft
   system icons, no store, service or platform logos, no trademarked shapes or wordmarks.
3. No glyph may be named after, or recognisably depict, a commercial product. Representing Steam in
   a menu is done with the Steam package's own icon (`app:`) or a generic controller glyph.
4. Every vendored file is single-colour SVG (`fill="currentColor"` or `stroke="currentColor"`), no
   embedded raster, no embedded font, no external reference, no script element.
5. Every vendored file has a manifest entry with: `gateos:` id, pack, upstream URL, upstream commit
   or release tag, upstream path, SPDX id, sha256, and whether it was modified.
6. In-house glyphs are marked `pack: "gateos"`, `license: "CC-BY-SA-4.0"` (proposal — owner to
   confirm; the project logo may want stricter terms than the icon set).
7. Wallpapers follow the same manifest discipline in `assets/wallpapers/` with an `AVIF` + source
   `SVG`/`XCF` pair where applicable.

### 8.5 `assets/icons/ICONS.manifest.json` and the CI gate

Manifest shape (one entry per file; the loader also uses it to resolve `gateos:` ids):

```json
{
  "schemaVersion": "gateos.icons.v1",
  "generatedAt": "2026-11-28T00:00:00Z",
  "packs": [
    {
      "pack": "lucide",
      "spdx": "ISC",
      "upstream": "https://github.com/lucide-icons/lucide",
      "ref": "0.468.0",
      "licenseFile": "LICENSES/lucide-ISC.txt",
      "noticeRequired": true
    },
    {
      "pack": "tabler",
      "spdx": "MIT",
      "upstream": "https://github.com/tabler/tabler-icons",
      "ref": "v3.26.0",
      "licenseFile": "LICENSES/tabler-MIT.txt",
      "noticeRequired": true,
      "excludedPaths": ["icons/brands/**"]
    },
    {
      "pack": "gateos",
      "spdx": "CC-BY-SA-4.0",
      "upstream": "in-house",
      "ref": "2026-11",
      "licenseFile": "LICENSES/gateos-CC-BY-SA-4.0.txt",
      "noticeRequired": true
    }
  ],
  "icons": [
    {
      "id": "gateos:search",
      "file": "svg/search.svg",
      "pack": "lucide",
      "upstreamPath": "icons/search.svg",
      "spdx": "ISC",
      "sha256": "<64 hex>",
      "modified": false
    },
    {
      "id": "gateos:env-gaming",
      "file": "svg/env-gaming.svg",
      "pack": "gateos",
      "upstreamPath": null,
      "spdx": "CC-BY-SA-4.0",
      "sha256": "<64 hex>",
      "modified": false
    }
  ]
}
```

`scripts/check-icon-licenses.py` — the gate, added to `.github/workflows/ci.yml` as a job named
`icon-license-gate`, failing the build on any of:

1. a file under `assets/icons/svg/` or `assets/wallpapers/` with no manifest entry, or a manifest
   entry with no file;
2. a sha256 mismatch (artwork changed without a license review);
3. an SPDX id outside the allowlist, or a pack with `noticeRequired: true` whose `licenseFile` is
   missing from `assets/icons/LICENSES/`;
4. a filename, `gateos:` id, SVG `<title>`, or any SVG text content matching the **brand denylist**
   (case-insensitive regex list, versioned in the script): `apple`, `macos`, `windows`, `microsoft`,
   `office`, `onedrive`, `google`, `android`, `play-?store`, `chrome`, `steam`, `epic-?games`,
   `discord`, `spotify`, `netflix`, `youtube`, `whatsapp`, `facebook`, `instagram`, `twitter`, `tiktok`,
   `playstation`, `xbox`, `nintendo`, `adobe`, `photoshop`, `figma`, `slack`, `zoom`, `dropbox`,
   `amazon`, `aws`, `nvidia`, `amd`, `intel`;
5. an SVG containing `<script>`, `<foreignObject>`, `<image>`, an `xlink:href` to an external
   resource, an `@font-face`, or a `data:` URI;
6. an `iconRef` of the form `gateos:<id>` appearing in any `data/menu/**/menu.json` that the manifest
   does not define (dangling icon reference);
7. a wallpaper or icon larger than the size budget (SVG 32 KiB, AVIF 1.5 MiB) — keeps the squashfs
   budget in `desktop.list.chroot` honest.

Additionally: add `reuse lint` (REUSE 3.x) over `assets/` so every asset file carries SPDX headers,
and add the new rows to `docs/LICENSES-AND-THIRD-PARTY.md` as part of the same PR that vendors a
pack. The existing Syft/Grype job covers packages, not artwork — this gate is the artwork equivalent.

### 8.6 Icon inventory needed for the first ISO

Thirty-four glyphs cover the minimum viable menu: `search`, `close`, `chevron-left/right/up/down`,
`menu` (hamburger), `grid`, `folder`, `folder-game`, `user`, `settings`, `power`, `lock`, `logout`,
`restart`, `shutdown`, `suspend`, `pin`, `unpin`, `drag-handle`, `reset`, `warning`, `offline`,
`refresh`, `calendar`, `weather`, `pulse`, `chip`, `gauge`, `gamepad`, `headset`, `record`, `users`,
`sparkle`, plus the seven environment glyphs. All are present in Lucide today; the environment
glyphs are the only in-house drawing work.

## 9. PROPOSED — test plan for requirement 14

### 9.1 What exists and what it is missing

**VERIFIED:** `.github/workflows/docs-and-design.yml` job `design-screenshots` already installs
Playwright 1.49.1 + Chromium, serves `docs/design` with `python3 -m http.server 4173`, renders four
variants (`light`, `dark`, `contrast`, `mobile-rtl`) of `index.html` by setting
`document.documentElement.dataset.theme` and `document.documentElement.dir`, and uploads
`design-*.png` with 14-day retention. It does **not** store baselines or compare images, so it
produces evidence, not regressions. The plan keeps the harness and adds the missing half.

### 9.2 The matrix

The required matrix is 7 environments × {light, dark} × {LTR, RTL} = **28 cases**. Two extra axes
are recommended but gated differently, so the PR cost stays bounded:

| Axis | Values | Where it runs |
| --- | --- | --- |
| Environment | everyday, gaming, dev, design, media, security, business | all tiers |
| Theme | light, dark | all tiers |
| Direction | ltr (`en-US`), rtl (`ar-SA`) | all tiers |
| Surface | fullscreen menu | web tier on every PR (28 images) |
| Surface | popup menu, launcher grid, taskbar | web tier nightly (84 more images) |
| Theme (extra) | high-contrast | web tier nightly (28 more) |
| Tier | native Plasma render | nightly + release gate; `everyday` and `gaming` only on PRs (8 images) |

### 9.3 Two tiers, one fixture set

**Tier 1 — web (fast, required on every PR).** `web/live` renders from the same
`data/menu/<env>/menu.json`. Playwright drives it, `expect(page).toHaveScreenshot()` compares against
`tests/visual/baselines/web/<env>-<theme>-<dir>.png`.

**Tier 2 — native (slow, nightly + release gate).** `shell/harness/menu-harness.qml` loads the
`gateos.menu` QML module with the fixture service implementations, under
`QT_QPA_PLATFORM=offscreen`, and grabs the window via `QQuickWindow::grabWindow()`;
`shell/harness/render.py` writes PNGs. Comparison with `odiff` (or ImageMagick `compare -metric AE`).
A KDE-neon-based container image provides the Qt6/QML runtime; it is a CI image only and never
enters the ISO. A third, heavier variant (`plasmoidviewer` inside the QEMU Plasma session) runs only
at release time, to prove the plasmoid shim itself renders — one image per mode, not the full matrix.

Both tiers read the same inputs:

```text
tests/visual/fixtures/clock.json             # frozen time: 2026-01-01T09:41:00Z, Asia/Riyadh
tests/visual/fixtures/user.json              # fixed display name, avatar, hostname
tests/visual/fixtures/apps.json              # fixed .desktop index (so "not installed" is stable)
tests/visual/fixtures/recents/<env>.json     # seeded recents per environment
tests/visual/fixtures/providers/*.json       # canned provider payloads, incl. ultra-ai
tests/visual/fixtures/overrides/*.json       # one case with user overrides applied
```

Selected by `GATEOS_MENU_FIXTURES=<dir>` in the native tier and by Playwright route interception
plus a `?fixtures=` query parameter in the web tier.

### 9.4 Flakiness controls

Every one of these is a known cause of screenshot churn, so each is pinned, not hoped for:

1. **Time.** Frozen to `2026-01-01T09:41:00Z` with `page.clock.install()` (web) and a
   `GATEOS_FAKE_NOW` hook in the `Theme`/clock singleton (native). Clock seconds disabled. The Hijri
   secondary calendar is computed from the frozen time, so it is stable too.
2. **Animation.** `prefers-reduced-motion: reduce` forced, plus `a11y.reduceMotion: "always"` in the
   fixture menus, plus injected CSS/QML that sets all durations to 0. Screenshot taken after an
   explicit "idle" signal the menu emits when layout and icon loading have settled — never after a
   fixed `sleep`.
3. **Fonts.** The two font families named in `docs/design/tokens.json` (Fraunces, IBM Plex
   Sans/Mono) are vendored under `assets/fonts/` with their OFL licenses and installed into the CI
   container and the web page via `@font-face`; `document.fonts.ready` (web) and
   `QFontDatabase::addApplicationFont` (native) are awaited. No system font fallback is permitted —
   font fallback is the single biggest source of cross-runner diff noise.
4. **Geometry and scaling.** Fixed viewport 1440×900 at DPR 1 for fullscreen, 720×760 for popup;
   `QT_SCALE_FACTOR=1`, `QT_FONT_DPI=96`.
5. **Network.** Playwright `page.route('**', route => route.abort())` for anything not under the
   fixtures origin; native providers replaced by the fixture implementation, which has no network
   permission at all. A test that needs the network is a bug in the test.
6. **Nondeterministic content.** Backdrop blur of a live wallpaper, battery level, network strength,
   and the Ultra AI tile are rendered from fixtures. Anything genuinely unstable gets an explicit
   mask region declared next to the baseline (`<name>.masks.json`), not a global tolerance bump.
7. **Tolerances.** Web tier `maxDiffPixelRatio: 0.002` with `threshold: 0.2`; native tier 0.5% of
   pixels, because GPU-less Qt rasterisation differs slightly across runner kernels. One retry on
   failure, then hard fail; a test that only passes on retry is reported as flaky in the job summary.
8. **Baseline hygiene.** Baselines live in-tree as 8-bit PNGs (28 fullscreen images at 1440×900
   compress to roughly 6–10 MiB total — acceptable without LFS, and measurable at GM-21). They are
   regenerated only by `make visual-update`, which refuses to run unless `GATEOS_VISUAL_ACCEPT=1` is
   set, and every baseline change must be visible in the PR diff with a reviewer sign-off from the
   visual-qa-engineer role.
9. **Runner pinning.** `runs-on: ubuntu-24.04` (not `ubuntu-latest`) for both tiers, and the native
   container is digest-pinned, matching the existing practice of pinning Syft/Grype versions in
   `ci.yml`.

### 9.5 Assertions beyond pixels

Pixel comparison catches regressions but does not express intent. Four cheap assertions do:

- **RTL geometry:** in every `rtl` case, assert the sidebar's bounding box centre x is greater than
  half the viewport width, and in every `ltr` case that it is less. This is the machine-checkable
  form of "the sidebar flips in Arabic" and it cannot be satisfied by a mirrored screenshot that
  merely looks plausible.
- **Structural parity:** dump `{groupIds, tileIds, order, sizes}` from both tiers and compare as JSON
  (section 4.4). Catches drift even when images are masked.
- **Contrast:** run `axe-core` on the web tier and assert no colour-contrast violation for each
  environment accent against both themes — this is what makes the accent table in 4.9 real rather
  than decorative.
- **Keyboard path:** a Playwright/`qmltestrunner` test that tabs from the search field through the
  sidebar, the first group and the bottom region, asserting a visible focus ring at each stop and no
  focus trap.

### 9.6 The performance measurement (requirement 11)

Separate from screenshots and deliberately honest about what a number means:

- `tests/test_perf_menu_open.py` — modelled on the existing `tests/test_perf_switch_latency.py`
  (same `@pytest.mark.benchmark` pattern, same "log to stdout so it appears in CI" approach) —
  measures model load + merge + first-layout in the offscreen harness. CI asserts a loose ceiling
  (e.g. 250 ms) so it catches algorithmic regressions without pretending to measure the real thing.
- The real number comes from the QEMU Plasma session: `GATEOS_MENU_TRACE=1` records the timestamp of
  the hotkey event and of the first `frameSwapped`, over 50 opens, reported as p50/p95 with the VM
  specification. Written to `docs/benchmarks/menu-open.md`.
- `performance.openBudgetMs: 100` stays labelled a **target**, exactly as `gate-menu.md` L31 and
  `docs/architecture/INTEGRATION.md` already insist. If p95 exceeds it, the fix order is: pre-parse
  on login → lazy group instantiation → icon atlas → reduce blur → renegotiate the target with
  evidence.

## 10. PROPOSED — ordered task backlog

Owner roles use the existing agent definitions in `.github/agents/`. "First ISO" means the task must
be complete before the first bootable Gate-OS v2 ISO ships; "Later" means it can follow.

### 10.1 Phase A — foundations

- **GM-01 — Write ADR-0003: Gate Menu component technology**
  - Owner: desktop-ui-engineer (reviewers: orchestrator, distro-release-engineer, security-engineer)
  - Depends on: nothing
  - Deliverable: `docs/decisions/ADR-0003-gate-menu-component.md`
  - Acceptance: records the plasmoid decision of section 3 with the comparison table, the
    `gateos.menu`-module split, the QML package additions to the ISO, and the formal supersession of
    `docs/ui-ux/desktop-integration.md` and `gateos_manager/ui/dde_panel.py`; closes `M1` in
    `docs/ui-ux/gate-menu.md` and `ROADMAP.md` L50's ADR half
  - First ISO: **yes**
- **GM-02 — Two proof-of-concepts**
  - Owner: desktop-ui-engineer
  - Depends on: GM-01
  - Deliverables: `shell/plasmoid/io.gateos.menu/**` (minimal), `shell/harness/menu-harness.qml`,
    `shell/harness/render.py`
  - Acceptance: PoC-1 — the same QML renders as a panel popup and as a full-screen surface in a
    Plasma Wayland session in QEMU, with `Escape` and a global hotkey both working, evidenced by two
    screenshots; PoC-2 — the same module renders offscreen in CI with no Plasma session and writes a
    PNG. Satisfies `ROADMAP.md` L50's PoC half
  - First ISO: **yes**
- **GM-03 — Publish the menu schemas**
  - Owner: backend-python-engineer (reviewer: product-manager)
  - Depends on: GM-01
  - Deliverables: `schemas/menu.schema.json`, `schemas/menu-overrides.schema.json`,
    `docs/ui-ux/gate-menu-schema.md`
  - Acceptance: both schemas are the documents in sections 4.5 and 4.6, each validates with a
    draft-2020-12 validator (`unevaluatedProperties` support required — pin `jsonschema>=4.18`), and
    the two worked examples validate, and a negative-case suite rejects all eight of: a nested
    folder, a `bottomRegion` with fewer than four items, a `bottomRegion` missing `power`, a sidebar
    with six entries, an `http://` web tile, a shell metacharacter in `args`, an unknown
    `component`, and an unknown tile property. All eight were confirmed rejected by the schema text
    in section 4.5 while writing this plan
  - First ISO: **yes**
- **GM-04 — Extend the environment manifest and add the three missing environments**
  - Owner: backend-python-engineer (reviewer: linux-systems-engineer)
  - Depends on: GM-03
  - Deliverables: edits to `docs/architecture/schemas/environment-manifest.schema.yaml`
    (category enum + `spec.menu`), `examples/environments/{everyday,media,business}.yaml`
  - Acceptance: `scripts/validate-manifests.sh` passes for all seven; every manifest carries
    `spec.menu.ref`; the cross-file rules in section 4.2 are enforced by
    `gateos_manager/menu/loader.py` and covered by tests
  - First ISO: **yes**
- **GM-05 — Menu loader, merge and CI validation**
  - Owner: backend-python-engineer
  - Depends on: GM-03
  - Deliverables: `gateos_manager/menu/{loader,model,overrides}.py`, `scripts/validate-menus.sh`,
    a new `validate-menus` step in `.github/workflows/ci.yml`, `tests/test_menu_schema.py`,
    `tests/test_menu_merge.py`
  - Acceptance: merge is deterministic per section 4.3 (stale-override handling, append-unknown,
    atomic debounced writes, single-slot `.bak`); reset by file deletion restores byte-identical
    shipped output; coverage of the new package ≥ 90% so the repository-wide 70% gate is not diluted
  - First ISO: **yes**
- **GM-06 — Vendor the icon packs and add the license gate**
  - Owner: ux-visual-designer + license-compliance-auditor
  - Depends on: GM-01
  - Deliverables: `assets/icons/svg/**` (the 34 glyphs of section 8.6), `assets/icons/LICENSES/**`,
    `assets/icons/ICONS.manifest.json`, `scripts/check-icon-licenses.py`, an `icon-license-gate` job
    in `.github/workflows/ci.yml`, new rows in `docs/LICENSES-AND-THIRD-PARTY.md`
  - Acceptance: the gate fails on each of the seven conditions in section 8.5 (one fixture per
    condition); `reuse lint` passes over `assets/`; no vendored file matches the brand denylist; the
    seven environment glyphs exist and are marked in-house
  - First ISO: **yes**
- **GM-07 — Per-environment design tokens and contrast audit**
  - Owner: ux-visual-designer (reviewer: visual-qa-engineer)
  - Depends on: nothing
  - Deliverables: `data/menu/_shared/tokens.json` generated from `docs/design/tokens.json`, a
    generator script, and a contrast report
  - Acceptance: the seven accents in section 4.9 pass ≥ 4.5:1 against both the light and dark token
    sets in `docs/design/tokens.css` for text-on-accent and accent-on-surface, or are adjusted until
    they do; the high-contrast theme keeps a distinguishable per-environment marker
  - First ISO: **yes**
- **GM-08 — Author the seven default `menu.json` files**
  - Owner: ux-visual-designer + product-manager
  - Depends on: GM-03, GM-06, GM-07
  - Deliverables: `data/menu/{everyday,gaming,dev,design,media,security,business}/menu.json`
  - Acceptance: all seven validate; every `desktopId` is either present in
    `iso/config/package-lists/*.list.chroot` or guarded by `visibleWhen.appInstalled`; every
    `gateos:` icon resolves; no provider ships consented or enabled except `system-status` and
    `local-calendar`; English fallbacks and Arabic `i18n.ar` entries complete for all labels
  - First ISO: **yes**

### 10.2 Phase B — shell MVP

- **GM-09 — `gateos.menu` QML module skeleton**
  - Owner: desktop-ui-engineer
  - Depends on: GM-02, GM-05
  - Deliverables: `shell/qml/gateos/menu/{qmldir,GateMenu.qml,Theme.qml}`, the four service
    interfaces (`IconProvider`, `AppIndex`, `TaskModel`, `Notifier`) with Plasma and fixture
    implementations
  - Acceptance: zero `org.kde.plasma.*` imports anywhere under `shell/qml/`; the module loads in both
    the plasmoid and the offscreen harness; `Theme` reads `data/menu/_shared/tokens.json` plus the
    per-environment `theme.tokens` override
  - First ISO: **yes**
- **GM-10 — Environment sidebar (browse-only)**
  - Owner: desktop-ui-engineer
  - Depends on: GM-09
  - Deliverable: `shell/qml/gateos/menu/EnvironmentSidebar.qml`
  - Acceptance: seven icons, hamburger reveals names and animates width `widthPx` →
    `widthExpandedPx`; `LayoutMirroring` places it on the right under `ar`; status dots reflect
    active/stopped/unavailable; selecting an entry swaps content and starts nothing (verified by
    GM-20); the "go to this environment" affordance appears only while previewing
  - First ISO: **yes**
- **GM-11 — Fixed bottom region**
  - Owner: desktop-ui-engineer
  - Depends on: GM-09
  - Deliverable: `shell/qml/gateos/menu/BottomRegion.qml`
  - Acceptance: user/files/settings/power present in all seven environments; `power` opens a submenu
    (lock, logout, suspend, reboot, shutdown) where destructive items require confirmation; items
    are `locked` and cannot be removed by an override; a `back-to-desktop` action is reachable in
    every state
  - First ISO: **yes**
- **GM-12 — Groups, tiles, and the first two templates**
  - Owner: desktop-ui-engineer
  - Depends on: GM-09
  - Deliverables: `GroupView.qml`, `Tile.qml`, `tiles/{AppTile,FolderTile,ActionTile}.qml`,
    `templates/{CalmGrid,GameGrid}.qml`
  - Acceptance: all six tile sizes render on the `gridUnitPx` grid; folders open inline and as a
    page, depth-1 enforced; `recents`/`frequent` groups are generated; empty states render; group
    collapse persists; `visibleWhen` conditions are honoured; a disabled "not installed" tile is
    shown rather than silently dropped
  - First ISO: **yes**
- **GM-13 — Plasmoid shim and Look-and-Feel package**
  - Owner: desktop-ui-engineer + distro-release-engineer
  - Depends on: GM-10, GM-11, GM-12
  - Deliverables: `shell/plasmoid/io.gateos.menu/**`, `shell/lnf/io.gateos.lookandfeel/**`
  - Acceptance: `kpackagetool6` installs both without warnings; compact representation is the panel
    button, full representation is the popup, and the full-screen mode opens as a dashboard surface;
    the LNF sets the default panel layout, colour scheme and splash; no symlinks (a Plasma 6
    constraint recorded in `docs/re/findings/s10-shell-customization.md`)
  - First ISO: **yes**
- **GM-14 — Browse/switch state machine and failure UX**
  - Owner: desktop-ui-engineer + backend-python-engineer
  - Depends on: GM-10, GM-13
  - Deliverables: `shell/qml/gateos/menu/SwitchFlow.qml`, WebSocket subscription code, telemetry
    events
  - Acceptance: implements section 6 exactly; `Confirming` names what will start; `Switching` shows
    orchestrator stages and can be cancelled; failure produces rollback plus the toast with
    **Details** and **Try again**; `ROLLBACK_FAIL` produces the recovery panel; all six telemetry
    events fire with no secrets
  - First ISO: **yes**
- **GM-15 — Application launch service**
  - Owner: backend-python-engineer (reviewer: security-engineer)
  - Depends on: GM-12
  - Status: **implemented, not yet verified on ISO** (`gateos_manager/menu/launch.py`,
    `POST /menu/launch`, `gateos menu launch`, QML `launchDesktop`). Single-instance
    focus-raise and `args` passing are not implemented yet.
  - Deliverable: launch path in `gateos_manager/menu/` plus the QML binding
  - Acceptance: launching goes through `.desktop` activation (`KIO::ApplicationLauncherJob` or
    `gio launch` equivalent); no command string is ever built from `menu.json`; `args` are passed as
    an argv array; a malicious `menu.json` cannot execute anything not already installed; single
    instance focus-raises instead of re-launching
  - First ISO: **yes**
- **GM-16 — Keyboard navigation and hotkeys**
  - Owner: desktop-ui-engineer (reviewer: qa-test-engineer)
  - Depends on: GM-12
  - Acceptance: `Meta` opens full-screen, `Meta+M` popup, `Escape` closes, `Ctrl+Tab` cycles the
    sidebar for browsing, `Ctrl+Return` triggers `GOTO_ENV`, arrows traverse tiles in logical order
    (mirrored under RTL), `Home`/`End`/`PageUp`/`PageDown` work, every stop shows a focus ring, no
    focus trap, and typing anywhere focuses the search field when `typeToSearch` is true
  - First ISO: **yes**
- **GM-17 — Drag-and-drop reorder, persistence and reset**
  - Owner: desktop-ui-engineer + backend-python-engineer
  - Depends on: GM-05, GM-12
  - Acceptance: tiles reorder within and across groups and resize via context menu; `locked` tiles
    refuse both; a drag session produces exactly one debounced atomic write; "reset this group",
    "reset this environment" and "reset everything" behave as in section 4.3; the written file
    validates against `menu-overrides.schema.json`
  - First ISO: **yes** (reorder + persist + reset; cross-environment drag may be deferred)
- **GM-18 — Merge-parity corpus (Python and TypeScript)**
  - Owner: backend-python-engineer + ai-integration-engineer
  - Depends on: GM-05, GM-24
  - Deliverables: `tests/fixtures/menu-merge/**`, the TypeScript merge implementation in the
    simulator, and a parity test on both sides
  - Acceptance: at least 12 fixture cases (empty overrides, reorder, hide, add, rename, stale
    revision, unknown ids, locked-tile attempt, theme override, taskbar pins, launcher pages,
    conflicting admin + user layers) produce byte-identical normalised output in both languages
  - First ISO: no — **unless** the Live page ships with the ISO announcement, in which case yes
- **GM-19 — ISO packaging**
  - Owner: distro-release-engineer
  - Depends on: GM-06, GM-08, GM-13
  - Deliverables: additions to `iso/config/package-lists/gateos.list.chroot` (explicit QML modules),
    `iso/config/includes.chroot/usr/share/{plasma,gateos}/**`, a `0102-gateos-menu.chroot` hook
  - Acceptance: a freshly built ISO boots to a Plasma Wayland session where the Gate Menu is the
    default launcher in the panel, the seven defaults are installed read-only under
    `/usr/share/gateos/menu/`, the icon pack is installed, and the squashfs stays inside the
    ≤ 3.0 GiB budget recorded in `ADR-0002` §5 (measured, reported in the build log)
  - First ISO: **yes**
- **GM-20 — Browse-does-not-spawn and state-machine tests**
  - Owner: qa-test-engineer
  - Depends on: GM-14
  - Deliverables: `tests/test_menu_browse_no_spawn.py`, state-machine unit tests
  - Acceptance: as described in section 6.6; the process/unit snapshot comparison runs in CI and in
    the QEMU job; the test fails loudly if any environment process appears during browsing
  - First ISO: **yes**
- **GM-21 — Visual tier 1: web baselines for the 28 cases**
  - Owner: visual-qa-engineer
  - Depends on: GM-08, GM-24
  - Deliverables: `tests/visual/baselines/web/**`, `tests/visual/fixtures/**`, a `visual-web` job
  - Acceptance: 28 baselines committed; the job fails on a deliberate one-pixel accent change;
    rerunning twice on a clean tree produces zero diffs; the RTL geometry assertion of section 9.5
    passes for all seven environments; total baseline size measured and reported
  - First ISO: **yes**
- **GM-22 — Visual tier 2: native offscreen renders**
  - Owner: visual-qa-engineer + desktop-ui-engineer
  - Depends on: GM-02, GM-13
  - Deliverables: the digest-pinned CI container, `tests/visual/baselines/native/**`, a `visual-native`
    job (PR: `everyday` + `gaming` = 8 images; nightly: all 28)
  - Acceptance: offscreen render is reproducible across two consecutive runs within the 0.5%
    tolerance; the fixture services supply time, user, apps, recents and providers; no network access
  - First ISO: **yes** (the two-environment PR subset; the full nightly matrix can land after)
- **GM-23 — Menu-open benchmark and published numbers**
  - Owner: qa-test-engineer + desktop-ui-engineer
  - Depends on: GM-13
  - Deliverables: `tests/test_perf_menu_open.py`, `docs/benchmarks/menu-open.md`
  - Acceptance: CI benchmark enforces a loose algorithmic ceiling; the QEMU run publishes p50/p95
    over 50 opens with the VM specification and the measurement method; the document states plainly
    whether the 100 ms target is met, and does not claim it if it is not
  - First ISO: **yes** (the measurement must exist; meeting 100 ms is a target, not a release gate)
- **GM-24 — Bootstrap the web "Live" simulator around `menu.json`**
  - Owner: ai-integration-engineer or docs-devrel-seo (web owner) + product-manager
  - Depends on: GM-03, GM-08; **blocked** on the owner resolving gap G8 in
    `docs/re/findings/s9-gateos-v1-builder.md` (where the Live page lives)
  - Deliverables: `web/live/**`, `make live-assets`
  - Acceptance: renders all seven environments from the unmodified `data/menu/**`; schema validation
    failure breaks its build; overrides persist in the override schema shape; structural parity dump
    matches the native tier
  - First ISO: **no** (but required for requirement 15, and GM-21 depends on it — see the risk in
    section 11)

### 10.3 Phase C — after the first ISO

- **GM-25 — Remaining five visual templates** (`dev-board`, `project-shelf`, `media-wall`,
  `terminal-screen`, `exec-board`). Owner: desktop-ui-engineer + ux-visual-designer. Depends on
  GM-12. Acceptance: each template has its own layout logic, not just a different accent, and each
  passes the full visual matrix. First ISO: no (ship all seven menus on the two generic templates
  first, then specialise).
- **GM-26 — macOS-style launcher grid** with paging, folders and the sandboxed quick-preview helper.
  Owner: desktop-ui-engineer + security-engineer. Depends on GM-12. Acceptance: preview runs in a
  seccomp-confined helper process with a read-only file descriptor, honours `maxFileBytes`, and
  cannot open a type outside `types`. First ISO: no.
- **GM-27 — Unified search palette** (`apps`, `files`, `settings`, `menu-items` providers, weighted
  ranking, `Ctrl+K`). Owner: desktop-ui-engineer + backend-python-engineer. Depends on GM-12.
  Acceptance: results appear under 50 ms for a warm index of 2,000 entries; file search respects
  `scope: environment`; no result can execute anything outside the launch service of GM-15.
  First ISO: no — a plain app-name filter over the current environment's tiles is the ISO subset.
- **GM-28 — Taskbar component** (search field, task view, pinned apps, environment indicator,
  clock with calendar popup). Owner: desktop-ui-engineer. Depends on GM-13. Acceptance: the
  environment indicator always states the **active** environment, never the browsed one; task view
  uses the Plasma task model. First ISO: no — the ISO uses the stock Plasma panel plus the Gate Menu
  button, which is honest and much cheaper.
- **GM-29 — Tile provider schema and broker** (`schemas/tile-provider.schema.json`,
  `gateos_manager/tiles/**`, `system-status` and `local-calendar` providers). Owner:
  backend-python-engineer + security-engineer. Depends on GM-12. Acceptance: section 7 enforced —
  payload validation, size caps, plain-text rendering, seccomp profile applied, circuit breaker,
  cache TTL, offline behaviours, zero polling while hidden or previewing. First ISO: no — the ISO
  ships the `live` tile kind rendering its placeholder only.
- **GM-30 — Networked providers and consent UI** (`weather`, `game-status`). Owner:
  backend-python-engineer + security-engineer. Depends on GM-29. Acceptance: no egress without a
  connector manifest and recorded consent; revocation kills the process and purges the cache.
  First ISO: no.
- **GM-31 — Ultra AI provider and adaptive tiles.** Owner: ai-integration-engineer +
  security-engineer. Depends on GM-29. Acceptance: section 7.5 enforced — data-only payloads,
  allowlisted components, policy-gated structural proposals with preview/accept/revert and audit
  entries, rate limits, and an explicit test proving a provider cannot supply QML, a URL, an action
  or an icon path. First ISO: no.
- **GM-32 — Gamepad bridge.** Owner: gaming-engineer + desktop-ui-engineer. Depends on GM-16.
  Acceptance: an `evdev`-based bridge exposes a QML focus driver; the mapping in `input.gamepad`
  works for a generic pad; Gaming and Media are fully navigable with no keyboard; hot-plug is
  handled; the bridge holds no device open when the menu is hidden. First ISO: no.
- **GM-33 — Gate Menu settings app** (`apps/gate-menu-settings/`): customize, reorder, per-group and
  per-environment reset, provider consent management, template and accent selection. Owner:
  desktop-ui-engineer. Depends on GM-17, GM-29. Acceptance: everything it writes validates against
  `menu-overrides.schema.json`; it is the only UI that can revoke provider consent; it opens from the
  bottom region and from Plasma System Settings. First ISO: no — the in-menu context menu covers
  reorder and reset for the ISO.
- **GM-34 — Full nightly visual matrix** (popup, launcher, taskbar surfaces; high-contrast theme;
  `axe-core` contrast assertions; keyboard-path test). Owner: visual-qa-engineer. Depends on GM-21,
  GM-22. First ISO: no.
- **GM-35 — Localization pipeline** (`ar` and `en` catalogues, `.qm` build, Hijri secondary calendar,
  pseudo-locale run to catch hard-coded strings). Owner: docs-devrel-seo + desktop-ui-engineer.
  Depends on GM-08. Acceptance: no user-visible string outside a catalogue; a pseudo-locale render
  shows no untranslated text and no clipped layout. First ISO: partial — the ISO needs `ar`/`en`
  for the menu chrome, the pipeline can mature later.
- **GM-36 — Touch gestures** (edge-swipe open, long-press context menu, page swipe in the launcher).
  Owner: desktop-ui-engineer. Depends on GM-26. First ISO: no.
- **GM-37 — Documentation** (`docs/ui-ux/gate-menu-schema.md` authoring guide, mkdocs nav entries for
  the new pages, update `docs/ui-ux/gate-menu.md` M1–M14 status, note the retirement of the DDE
  path). Owner: docs-devrel-seo. Depends on GM-01, GM-03. First ISO: **yes** for the ADR and schema
  pages; the authoring guide can follow.

### 10.4 The minimum viable Gate Menu for the first bootable ISO

**In scope (GM-01 … GM-23, excluding GM-18 and GM-24):**

1. ADR-0003 ratified and two proof-of-concepts rendered (GM-01, GM-02).
2. `menu.schema.json` + `menu-overrides.schema.json` published and CI-validated (GM-03, GM-05).
3. Seven environment manifests, each pointing at its `menu.json` (GM-04).
4. Seven default `menu.json` files, validated, with Arabic and English labels (GM-08).
5. A plasmoid that opens in **both** popup and full-screen mode (GM-13).
6. The seven-icon sidebar with the hamburger, RTL flip, and **browse-only** behaviour (GM-10).
7. The fixed bottom region in every environment: user, files, settings, power (GM-11).
8. Static tiles only — `app`, `folder` (depth 1), `action`, plus `live` tiles rendering their
   placeholder — on two templates, `calm-grid` and `game-grid` (GM-12).
9. Launching via `.desktop` activation with no constructed command strings (GM-15).
10. The explicit "go to this environment" affordance, the confirmation sheet, the progress sheet,
    the rollback toast, the recovery panel, and an always-available escape to the desktop (GM-14).
11. Drag-reorder within a group, persisted per environment, with reset (GM-17).
12. Keyboard navigation and hotkeys (GM-16).
13. The vendored icon pack with the CI license gate (GM-06) and per-environment accents that pass
    the contrast audit (GM-07).
14. Tests: the browse-does-not-spawn snapshot test, the state-machine tests, the 28 web screenshot
    baselines, the 8-image native PR subset, and a published menu-open measurement
    (GM-20 … GM-23).
15. ISO packaging with the measured squashfs impact (GM-19).

**Explicitly out of scope for the first ISO:** live data providers and the tile broker, Ultra AI
tiles, unified search beyond a filter over the current environment's tiles, the custom taskbar (use
the stock Plasma panel plus the Gate Menu button), the macOS-style paged launcher and quick preview,
the five specialised templates, gamepad input, the separate settings app, touch gestures, and the
web-simulator parity job.

This subset is defensible because it delivers every structural promise — seven environments, browse
without cost, one schema, reset, RTL, both modes — while deferring everything whose value depends on
network data, AI, or artwork breadth. It is also the subset whose correctness can be proven by tests
that run without a GPU, a network, or a model.

## 11. Risks, open questions and decisions the owner must make

| # | Item | Why it matters | Proposed handling |
| --- | --- | --- | --- |
| R1 | The Live page is not in this repository (`s9` gap G8) | GM-21's web screenshot tier and requirement 15 both assume it | Owner supplies the pointer. If it stays external, GM-21 moves to tier 2 (native) as the PR gate and `menu.json` is published as a versioned artifact |
| R2 | `ADR-0002` is still "Proposed" | GM-01 builds on it; if Plasma is reversed, GM-09's module split limits the damage to the shim and the LNF package | Ratify `ADR-0002` at the I0 checkpoint before GM-13 starts |
| R3 | Plasma footprint versus the ≤ 3.0 GiB squashfs budget | Already a stated risk in `ADR-0002` consequences | GM-19 measures and reports; the icon/wallpaper size caps in section 8.5 keep our own contribution bounded |
| R4 | The 100 ms open target is unmeasured | `gate-menu.md` L31 already flags it | GM-23 publishes p50/p95 with method and hardware; the target is not a release gate |
| R5 | No hands-on Plasma theming has been done yet (`s10` limitation) | Risk of API surprises in GM-13 | GM-02 is the de-risking task; run it in a KDE neon container plus QEMU before Phase B is scheduled |
| R6 | Baseline PNGs in git | 28–140 images will grow the repository | GM-21 measures; if it exceeds ~25 MiB, adopt git-lfs (note `iso/.gitattributes` already exists) or an external baseline store |
| R7 | `theme.tokens` lets a menu override arbitrary token values | A bad value could make a menu unreadable | Keys are allowlisted by pattern; add a loader-side sanity check (contrast ≥ `a11y.minContrastRatio`) that rejects the override and logs, rather than rendering unreadable text |
| R8 | Markdown and docs gates | `markdownlint-cli2 "**/*.md"` and `mkdocs build --strict` run on every PR | Measured: this file produces only `MD013/line-length` findings, all from wide evidence tables \u2014 the same class and cause as the existing `docs/ui-ux/gate-menu.md` (7), `docs/architecture/INTEGRATION.md` (15) and `docs/LICENSES-AND-THIRD-PARTY.md` (14), so the gate's behaviour is unchanged from today's baseline. No structural rule is violated. The file is not in `mkdocs.yml` `nav`, consistent with everything under `docs/re/` and `docs/ui-ux/` |

Open questions for the owner, each blocking a specific task:

1. **Live page location** (blocks GM-24, shapes GM-21). Repository, URL, or "build it fresh here"?
2. **Icon set license for in-house glyphs** (blocks GM-06). `CC-BY-SA-4.0` is proposed; the project
   logo may warrant different terms from the icon set.
3. **Does the first ISO ship a custom taskbar or the stock Plasma panel?** This plan assumes the
   stock panel plus a Gate Menu button (GM-28 deferred). Choosing a custom taskbar for the first ISO
   adds roughly one engineer-month and a new visual-matrix surface.
4. **Everyday and Business manifest categories** (blocks GM-04). Extend the enum as proposed, or
   model them as `custom`? Extending is cleaner but touches a schema that already validates in CI.
5. **Security environment consent model** (shapes GM-14's `g_policy`). Is consent per switch, per
   session, or once with a policy file? `docs/environments/security.md` should be the authority.
6. **Whether `gateos-ui` (the GTK4 window) stays user-visible** in the first ISO, or becomes a
   developer-only tool invoked from a terminal. Keeping it visible means two launchers in the menu
   with overlapping purposes.

## 12. Traceability: requirements to tasks

| Req | Subject | Tasks | First ISO |
| --- | --- | --- | --- |
| 1 | Technology decision, popup + full-screen | GM-01, GM-02, GM-13 | yes |
| 2 | Sidebar, hamburger, browse-only | GM-10, GM-14, GM-20 | yes |
| 3 | Fixed bottom region | GM-11 | yes |
| 4 | `menu.json` engine, DnD, save, reset | GM-03, GM-05, GM-08, GM-17 | yes |
| 5 | Per-environment visual template | GM-07, GM-12 (2 templates), GM-25 (5 more) | partial |
| 6 | macOS-style launcher, quick preview | GM-26 | no |
| 7 | Unified openly licensed icon set | GM-06 | yes |
| 8 | Live tiles, provider API, Ultra AI hook | GM-29, GM-30, GM-31 | no (placeholders only) |
| 9 | Taskbar | GM-28 | no (stock Plasma panel) |
| 10 | Unified search | GM-27 | no (tile filter only) |
| 11 | Performance, lazy environment load | GM-20, GM-23 | yes |
| 12 | Accessibility: RTL, keyboard, gamepad, touch | GM-10, GM-16, GM-32, GM-36 | partial (RTL + keyboard) |
| 13 | Menu settings app | GM-33 | no (in-menu context menu) |
| 14 | Screenshot matrix | GM-21, GM-22, GM-34 | yes (28 web + 8 native) |
| 15 | Parity with the web Live page | GM-18, GM-24 | no (blocked by R1) |
