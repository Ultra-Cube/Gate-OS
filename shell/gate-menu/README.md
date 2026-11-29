# Gate Menu shell (skeleton)

Reviewable QML skeleton for the Gate Menu, written for Plasma 6. Design record:
[ADR-0003](../../docs/decisions/ADR-0003-gate-menu-shell.md). Menu data: `menus/<env>/menu.json`,
validated by `schemas/menu.schema.json`.

**Status: nothing in this directory has been run.** The machine that produced it has no Qt, Plasma,
`qmllint` or `kpackagetool6`. Treat every QML file as unreviewed source, not a working launcher.

## Layout

```text
plasmoid/io.gateos.menu/
  metadata.json                 Plasma 6 applet metadata (KPackageStructure Plasma/Applet)
  contents/ui/main.qml          Plasma shim: compact button + full representation. The only file
                                that imports org.kde.*
  contents/ui/gatemenu/         Plasma-free module (QtQuick, Controls and Layouts only)
    GateMenu.qml                root, browse/switch state machine
    MenuStore.qml               loads and caches menu.json files
    ControlApiClient.qml        POST /switch/{name} against the existing Control API
    EnvironmentSidebar.qml      7 icons, hamburger, browse-only, mirrors under RTL
    BottomRegion.qml            fixed user / files / settings / power / back-to-desktop
    GroupView.qml, MenuTile.qml tile grid, list, shelf
    ConfirmSheet.qml            confirm and progress sheet
    L10n.js, Icons.js           en/ar text lookup, iconRef resolution
lookandfeel/io.gateos.lookandfeel/
  metadata.json, contents/defaults   Look-and-Feel stub (no panel layout yet)
```

`tests/test_menu_schema.py` checks that nothing under `gatemenu/` imports `org.kde.*`.

## Behaviour implemented in source

- Clicking a sidebar entry calls `selectEnvironment()`. It loads that environment's `menu.json` and
  changes `browsedEnv`. It makes no API call.
- A switch starts only from the "Go to this environment" button or from an app tile with
  `requiresEnvironment: true` while another environment is browsed. Both open the confirm sheet
  first. `ControlApiClient` then calls `POST /switch/{name}` with an `x-token` header and treats a
  non-`ok` body status as failure.
- On failure the menu stays on the previewed environment and shows a message. There is no
  rollback-failed recovery panel yet.
- `LayoutMirroring` is enabled when `Qt.application.layoutDirection` is right-to-left, which moves
  the sidebar to the right edge and mirrors the layouts.
- Live tiles show their placeholder text and are disabled. No provider runtime exists.

## Unverified, and why

| Item | Why it is unverified |
| --- | --- |
| Every QML file parses and runs | No `qmllint`, `qml` or Qt on this machine |
| Plasma 6 metadata keys, `Category`, `X-Plasma-API-Minimum-Version` | Written from knowledge of the Plasma 6 format, not checked with `kpackagetool6` |
| Compact and full representation in a panel | Needs a Plasma session |
| Full-screen mode | Only popup mode is wired in `main.qml`. A full-screen surface (dashboard containment or a separate window) is not designed yet |
| Reading `menu.json` with `XMLHttpRequest` on `file://` | Qt blocks local file reads in QML unless `QML_XHR_ALLOW_FILE_READ=1`. The ADR plans a loader service instead, and this store is a stand-in |
| `gateos:` icon loading and tinting through `icon.color` | SVGs use `currentColor`. Whether the active Controls style tints them is untested |
| `theme:` / `app:` icon lookup | Relies on the Qt icon theme resolving `icon.name`. The `app:` form guesses the icon name from the desktop id |
| RTL appearance | Mirroring is declared but never rendered. No Arabic screenshot exists |
| Button text colour via `palette.buttonText` | Depends on the style honouring it |
| `contents/defaults` keys in the Look-and-Feel package | Not checked against a Plasma install |
| Every `desktopId` in `menus/` | Not checked against the ISO package lists (owned by another stream) |
| Control API address and token | Not configured. `ControlApiClient` fails with "control API is not configured" until the host sets them |

## Installing for a trial (untested)

1. Copy the SVGs from `assets/icons/svg/` into `plasmoid/io.gateos.menu/contents/icons/`. The shim
   and `GateMenu.iconBase` expect them there. They are not duplicated in this repository.
2. Copy `menus/` to `/usr/share/gateos/menu/` (or set `GateMenu.menuRoot`).
3. `kpackagetool6 -t Plasma/Applet -i plasmoid/io.gateos.menu`
4. Start the shell with `QML_XHR_ALLOW_FILE_READ=1` until the loader service exists.

## Not started

Full-screen surface, search, taskbar, paged launcher, drag-and-drop reorder, override persistence,
recents, tile providers, gamepad input, panel layout in the Look-and-Feel package, and the offscreen
screenshot harness.
