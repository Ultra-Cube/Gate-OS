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

# Gate Menu — UI reference (Gate Shell v2)

**Status:** E0 common frame implemented in QML + schema v1.1 + Python domain
model. On-ISO rendering is **UNVERIFIED** until the next QEMU boot proof.

## Architecture

```text
menus/<env>/menu.json          shipped defaults (schema gateos.menu.v1.1)
        │  +  ~/.local/share/gateos/menu/<env>.user.json   sparse user overlay
        ▼
gateos_manager/menu/model.py   load + merge (canonical, unit-tested)
        │
gateos_manager/menu/enter.py   EnterButton state machine (canonical, unit-tested)
gateos_manager/menu/providers.py  provider contract + mock providers
        │
shell/gate-menu/.../gatemenu/  QML mirror (Plasma-free module; QtQuick/Controls only)
web/gate-menu/                 website simulator (same menu files)
```

The QML layer mirrors the Python state machine; the Python layer is canonical
for API/tests. Both must stay in sync — `tests/test_menu_enter.py` pins the
seven states.

## Schema v1.1 blocks (all optional; v1 documents still validate)

| Block | Purpose |
|---|---|
| `header` | `title`, `subtitle`, `estimate` (ramGb/gpu), `enter` (`label`, `setupLabel`, `confirm.starts/pauses/stops`, `unavailableReason`), `statusChip` |
| `views` | Ordered list of `pinned` / `all-apps` / `widgets`; first content-bearing view is the default |
| `search` | `enabled`, `scopes` (`environment`, `everywhere`), `askUltraAI` (opt-in) |
| `sections` | Typed blocks: `hero`, `posterRow`, `tileGroup`, `widgetRow`, `statStrip`, `appGrid`, `searchBar`, `mediaRow` |
| `controlStrip` | Quick controls: `toggle`, `segmented`, `slider`, `menuButton`, `button`; `requires` hides unsupported controls |
| `pinnedToTaskbar` | Tile ids pinned for this environment |
| `userOverrides` | Path of the per-user overlay file |
| `providers[]` | `permissions`, `refresh.interval_s/on_focus`, `offlineFallback`, `schema`; `status`: `placeholder` (no runtime — must stay `enabled:false`), `builtin` (implemented in `providers_builtin.py`), `external` (3rd-party bridge). Schema enforces placeholder⇒disabled via if/then |

## EnterButton states (identical in all seven menus)

`not_installed` → setup flow · `idle` → ConfirmSheet · `confirming` ·
`switching` (cancelable until point of no return) · `active` → "Back to
desktop" · `failed` → Retry + details (rollback reported by orchestrator) ·
`unavailable` → disabled + actionable reason.

## QML components (`shell/gate-menu/.../gatemenu/`)

| Component | Role |
|---|---|
| `GateMenu.qml` | Root; browse-vs-switch rule; hosts all views |
| `EnvironmentSidebar.qml` | EnvRail: 7 envs + hamburger + bottom block (RTL-mirrored via LayoutMirroring) |
| `EnterButton.qml` | State-machine button (E0) |
| `ConfirmSheet.qml` | Switch/power/setup confirmation + progress |
| `SearchBar.qml` | Scoped search (environment/everywhere) |
| `ViewSwitch.qml` | Pinned / All apps / Widgets segmented control |
| `GroupView.qml` + `MenuTile.qml` | Pinned tile groups (v1) |
| `SectionsView.qml` | Sections + ControlStrip renderer for all-apps/widgets views (E0 skeleton: placeholder badges until providers are live) |
| `BottomRegion.qml` | User / Files / Settings / Power — identical in every env |
| `MenuStore.qml` | Loads `menu.json` — prefers `GET /menu/{env}` (server-merged overrides) when the API is configured, `file://` fallback otherwise |
| `ControlApiClient.qml` | Authenticated GET/POST: `/menu*`, `/menu/{env}/enter-state`, `/menu/{env}/providers`, `.../refresh`, `/switch/{env}` |
| `ProviderRuntime.qml` | Visibility-driven provider fetch cache; resolves `tile.binding` for live tiles; clears on env change |

## Control API surface (gateos-api, 127.0.0.1:8088)

| Endpoint | Purpose |
|---|---|
| `GET /menu` | env ids + active env |
| `GET /menu/{env}` | merged menu document (shipped + user overrides) |
| `GET /menu/{env}/enter-state` | EnterButton snapshot + facts |
| `GET /menu/{env}/providers` | declarations + last runtime state |
| `POST /menu/{env}/providers/{id}/refresh` | explicit provider fetch (renderer calls only while visible) |
| `POST /menu/{env}/providers/{id}/consent` | `{granted: bool}` — opt-in for permissioned providers; persisted per env, warms/drops cache |
| `POST /switch/{env}` | orchestrated environment switch (unchanged) |

## Built-in providers (`gateos_manager/menu/providers_builtin.py`)

Read-only, local-only, no external network: `time-local`/`local-calendar`
(clock), `system-status`/`sys-stats` (/proc loadavg+meminfo+disk),
`sys-ports`/`security-ports` (LISTEN sockets), `git-status`/`dev-recent`
(repo in context), `container-status`/`security-container` (docker ps,
tight timeout), `media-mpris`/`media-session` (MPRIS players via session-bus
gdbus; session shapes `media.now_playing` for the live tile),
`android-session` (`waydroid status`), `security-net` (/sys/class/net +
addresses + default route), `security-lab` (enforcement posture flags),
`security-audit` (recent gateos-api journal lines),
`media-indexer`/`design-recents` (bounded recent-file scans under
`GATEOS_MEDIA_DIRS`/`GATEOS_DESIGN_DIRS`, default `~/Videos|Music|Pictures`
and `~/Documents`), `tasks-local` (`~/.local/share/gateos/tasks.json`,
override `GATEOS_TASKS_FILE`), `games-sources` (filesystem detection of
Steam/Lutris/Heroic/RetroArch/Waydroid games), `games-recent` and
`games-lastplayed` (Lutris `pga.db`, read-only sqlite). Fetcher payloads carry the
binding-addressable subtrees live tiles resolve (`system.summary`,
`git.summary`, `containers.running`, `calendar.today`,
`media.now_playing`, `audit.recent`) and an `items` array that
`SectionsView.sectionItems` prefers over a section's static placeholder
items once the provider reports ok/stale. `kodi-bridge` is `status: external`:
loopback Kodi JSON-RPC (`GATEOS_KODI_RPC`, default `127.0.0.1:8080`).
`weather-default` is the first network provider: Open-Meteo current
weather (no API key), gated by `permissions:["network"]` consent and a
user-written location file (`~/.config/gateos/weather.json` or
`/etc/gateos/weather.json`, `GATEOS_WEATHER_CONFIG` override; fields
`latitude`/`longitude`/`label`). Consent persists per
`<env>:<provider>` in `/var/lib/gateos/provider-consent.json`
(`GATEOS_CONSENT_PATH` override); a consent-gated live tile renders
"Tap to allow access" and grants via the consent endpoint on click.
`media-server` is a Jellyfin client (latest music albums → the media
"music" posterRow) reading `~/.config/gateos/jellyfin.json` or
`/etc/gateos/jellyfin.json` (`GATEOS_JELLYFIN_CONFIG`; `url` + `api_key`
sent as `X-Emby-Token`, never logged); example shipped at
`/etc/gateos/jellyfin.json.example`.
`games-continue` is local-only (Lutris recents + RetroArch savestate
ROMs). The six Odoo providers (`odoo-kpi` live-tile bindings
`odoo.invoices.open`/`odoo.tasks.due`, plus business-today/directory/
pipeline/services/alerts sections) use Odoo JSON-RPC against
`~/.config/gateos/odoo.json` or `/etc/gateos/odoo.json`
(`GATEOS_ODOO_CONFIG`; `url`+`db`+`login`+`api_key` as the RPC password);
`/etc/gateos/odoo.json.example` is shipped. Model/method choices
(res.partner, sale.order, project.task, mail.activity, account.move) are
the standard Community apps and need a live audit — UNVERIFIED.
Still `placeholder`: `asset-export`, `design-render` (need a render
backend), `ultra-ai` (sensitive AI backend).

## Menu settings, update badge and Super key

- `settings.env_tap_behavior` (optional top-level block in `menu.json`): `browse`
  (default) only previews the tapped environment; `switch` previews it and opens
  the same confirmation sheet as the Go button. The value is read from the menu
  of the environment that is running. Unavailable or not-installed targets stay
  browse-only. `sidebar.selectionBehavior` remains `browse` only.
- Update badge: when the menu becomes visible it calls `GET /update/status`. If
  `badge` is true, the bottom bar shows a dot and "Update available"; a click
  emits `actionRequested("update-open", version)`. There is no timer.
- Super key: the plasmoid declares `X-Plasma-Provides: org.kde.plasma.launchermenu`,
  `etc/xdg/kwinrc` maps a bare Meta press to `activateLauncherMenu`, and the
  panel seed script removes the stock Kickoff widget so Gate Menu is the only
  provider.

## Rules that must not regress

- Rail tap = **browse only**; switch requires EnterButton or confirmed app launch.
- Menu JSON is inert: ids and icon refs only — never commands, paths, URLs.
- User edits are a sparse overlay; "reset" = delete the file.
- Providers are read-only; opt-in consent for network/account data; no polling while the menu is closed (fetches are explicit via `.../refresh`, triggered by `ProviderRuntime.sync` on menu load).
- Local search filters all app/live/folder tiles client-side (label en/ar, id, desktopId); the Ultra-AI row stays opt-in.
- Keyboard: `KeyNavigation` spatial arrows in tile grids/shelves (RTL-aware); Esc closes; Enter/Space activate. Gamepad nav is UNVERIFIED.
- No third-party artwork/logos; icons are `gateos:`/`theme:`/`app:` refs; per-env squircle backgrounds are generated by `scripts/icons/build-squircles.mjs` (pure geometry, staged to `/usr/share/gateos/icons/squircle/`).
