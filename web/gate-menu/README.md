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

# Gate Menu web simulator

This is a concept simulator. It is not the shipped shell. The real Gate Menu is a Plasma plasmoid
(see `docs/decisions/ADR-0003-gate-menu-shell.md`). This page only shows what the menu definitions
describe, and it launches nothing.

## Why it exists

Requirement 15 of the Gate Menu brief says one `menu.json` must drive both the real menu and the web
"Live" simulator. The simulator therefore has no menu content of its own. It fetches
`menus/<dir>/menu.json` for the seven environments and reads icons through
`assets/icons/ICONS.manifest.json`. Edit a menu file, reload, and the simulator shows the change.

## Run it

Serve the repository root, not this folder, because the page reads `../../menus` and `../../assets`:

```text
python -m http.server 8000
```

Then open `http://localhost:8000/web/gate-menu/`. Opening `index.html` as a `file://` page does not
work, since browsers block `fetch` there.

No npm, no build step, no CDN, no external fonts and no network request other than the local files above.

## What it shows

- Slim sidebar with the seven environments. The hamburger toggles the names. In Arabic the page gets
  `dir="rtl"` and the sidebar moves to the right.
- Clicking an environment only browses it. The "Go to this environment" button starts a (simulated)
  switch through a confirmation dialog. Opening an app tile that has `requiresEnvironment` while
  browsing another environment goes through the same dialog.
- The state indicator reads `browsing: X / active: Y`.
- Fixed bottom region (user, files, settings, power with its submenu, back to desktop).
- Tile groups with the sizes, presentation, regions and template that each JSON declares. Live tiles
  are labelled placeholders. `recents` and `frequent` groups show their empty state.
- Taskbar with a search field, pinned apps taken from the active environment's menu, the current
  environment and a clock.
- English and Arabic toggle, using the `en` and `ar` strings in the JSON. Shell strings that are not in
  the JSON (button captions, the state line) are in `app.js`.
- Light and dark toggle. Chrome colours are the values in `docs/design/tokens.json`; environment colours
  come from each menu's `theme`. In dark mode a light environment surface swaps with its text colour.
- Keyboard: Tab moves between the sidebar, the tile grid (one tab stop), the bottom region, the page
  controls and the taskbar. Arrow keys move between tiles, Enter or Space activates, Escape closes the
  power menu, an open folder, the expanded sidebar or the dialog. The focus ring is always drawn.
- `prefers-reduced-motion: reduce` turns off transitions.

## Icons

Only `gateos:` icons from `assets/icons/svg/`, resolved through the manifest. They are painted with a
CSS mask so they follow the text colour. `theme:` and `app:` references have no file in this repository,
so the simulator draws a one-letter placeholder instead. No third-party marks are used.

## Status

Rendering has not been checked in a browser. `tests/test_web_simulator.py` checks only the files, the
absence of external URLs, environment coverage and icon resolution.
