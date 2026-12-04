# Gate Menu — UI reference (Gate Shell v2)

**Status:** E0 common frame implemented in QML + schema v1.1 + Python domain
model. On-ISO rendering is **UNVERIFIED** until the next QEMU boot proof.

## Architecture

```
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
| `providers[]` | Now allows `permissions`, `refresh.interval_s/on_focus`, `offlineFallback`, `schema`; `status` stays `placeholder` and `enabled` stays `false` until the provider runtime ships (schema bump required) |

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
| `MenuStore.qml` | Loads `menu.json`; accepts v1 and v1.1 |
| `ControlApiClient.qml` | Talks to `gateos-api` (`/switch/{env}`) |

## Rules that must not regress

- Rail tap = **browse only**; switch requires EnterButton or confirmed app launch.
- Menu JSON is inert: ids and icon refs only — never commands, paths, URLs.
- User edits are a sparse overlay; "reset" = delete the file.
- Providers are read-only; opt-in consent for network/account data; no polling while the menu is closed.
- No third-party artwork/logos; icons are `gateos:`/`theme:`/`app:` refs rendered through the squircle pipeline (E5/S5).
