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

# Gate Menu — Annex to the UI Prompt (v2.0 gap analysis)

Status: proposed spec. This annex adds the **Gate Menu** component phases that are
missing from the Gate-OS v2.0 plan and earlier UI prompts, where the whole interface
was covered by a single concept phase. Gate Menu is an independent component: a
Windows-10-style full-screen launcher with a thin environment sidebar and
per-environment content.

## Implementation status (2026-11-30)

The Gate Menu plasmoid is packaged into the ISO (Plasma 5.27 / Qt 5.15). Whether it renders or loads in plasmashell is unverified, and nothing below has been measured. Evidence plan: [../GATE-MENU-EVIDENCE.md](../GATE-MENU-EVIDENCE.md).

| Phase | State | Evidence |
| --- | --- | --- |
| M1 Component tech decision | Proposed, not accepted | [ADR-0003](../decisions/ADR-0003-gate-menu-shell.md) |
| M2 Environment sidebar | QML written and packaged into the ISO; rendering unverified | `shell/gate-menu/plasmoid/io.gateos.menu/contents/ui/gatemenu/EnvironmentSidebar.qml` |
| M3 Fixed bottom zone | QML written and packaged into the ISO; rendering unverified | `.../gatemenu/BottomRegion.qml` |
| M4 Menu engine (`menu.json`) | Schemas and seven per-environment menus exist; 91 schema tests pass. Drag reorder and reset are not verified. | `schemas/menu.schema.json`, `schemas/menu-overrides.schema.json`, `menus/<env>/menu.json`, `tests/test_menu_schema.py` |
| M5 Per-environment template | Data only (theme in each `menu.json`); not rendered by Plasma | `menus/` |
| M6, M8, M9, M10, M13 | Not started | none |
| M7 Unified icon set | 17 original icons and a manifest exist | `assets/icons/` |
| M11 Performance | Not measured | none |
| M12 Accessibility | Not tested | none |
| M14 Visual-regression tests | Not started. The web simulator has 11 tests but has never been rendered in a browser. | `web/gate-menu/`, `tests/test_web_simulator.py` |
| Environment manifests | All seven exist with `spec.menu.ref` | `examples/environments/` |
| ISO packaging | Done: `iso/stage-gate-menu.sh`, hook `iso/config/hooks/0110-gate-menu.chroot`; ISO built in [CI run 46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs). Rendering check is roadmap "Next" item 1 in [../ROADMAP.md](../ROADMAP.md) | `iso/` |

The acceptance gates at the end of this page remain unticked except where a test above covers them only in part.

## Target design (as understood)

- Full-screen menu with a **thin sidebar** of environment icons.
- Named **groups** of items, **pinned** and **recent** entries, **folders**.
- A **taskbar** strip with a search field, pinned icons, and system icons.
- Main menu styled after macOS: paged icon grid, folders, quick-look file preview.
- Unified open-license icon set (no Apple/Microsoft/store/service logos copied).

## Missing phases (each needs spec + acceptance criteria)

| # | Phase | Acceptance criteria (summary) |
| --- | --- | --- |
| M1 | Component tech decision | ADR choosing KDE plasmoid vs standalone Qt6/QML app vs GTK4; must support both popup and fullscreen modes. |
| M2 | Environment sidebar | 7 environment icons at top; compact toggle reveals names; clicking an environment swaps menu content only — it does not launch/switch anything. RTL: sidebar moves to the right in Arabic. |
| M3 | Fixed bottom zone | Present in every environment: User, Files, Settings, Power. |
| M4 | Menu engine (`menu.json`) | Per-environment `menu.json` (extends env manifest) describing groups, tile sizes, pinned, recents, folders. Drag-and-drop reorder, per-env save, reset-to-default. |
| M5 | Per-environment visual template | Distinct accent color, tile pattern, layout per environment (game grid, dev dashboard, design project shelf, large media tiles, security terminal screen, business exec board). |
| M6 | macOS-style main menu | Paged icon grid, folders, quick-look file preview. |
| M7 | Unified icon set | Built only from open-license packs after per-package license check; no copied proprietary artwork. |
| M8 | Live tiles + data providers | Provider API feeding tiles (weather, news, calendar, game status); same API is the Ultra AI hook for adaptive tiles. |
| M9 | Taskbar | Search field, task view, per-environment pinned apps, current-environment indicator, clock. |
| M10 | Unified search | Apps + files + settings + Ultra AI question from one field. |
| M11 | Performance | No environment loads before selection; menu open target <100 ms (target — must be measured, not assumed). |
| M12 | Accessibility | Keyboard nav, gamepad, touch; RTL sidebar flip for Arabic. |
| M13 | Menu settings app | Customize, reorder, reset. |
| M14 | Visual-regression tests | Screenshot comparisons per environment × {light, dark} × {RTL, LTR}. |

## `menu.json` schema (draft, per environment)

```jsonc
{
  "schema": 1,
  "environment": "gaming",
  "theme": { "accent": "#7c3aed", "template": "game-grid" },
  "sidebar": { "order": ["home","gaming","dev","design","media","security","business"], "showLabels": false },
  "groups": [
    { "id": "pinned", "title": "Pinned", "tiles": [
      { "app": "steam", "tile": "large" },
      { "app": "retroarch", "tile": "large" }
    ]},
    { "id": "recent", "title": "Recent", "source": "recents", "max": 6 },
    { "id": "games", "title": "Games", "tiles": [
      { "app": "lutris", "tile": "small" },
      { "folder": "more-games", "tile": "folder" }
    ]}
  ],
  "taskbar": { "pinned": ["browser","files","terminal"], "showEnvBadge": true },
  "search": { "providers": ["apps","files","settings","ultra-ai"] },
  "bottomZone": ["user","files","settings","power"]
}
```

User layout overrides live in a separate per-user file (e.g.
`~/.config/gateos/menu-overrides.json`) merged over the shipped `menu.json`;
"reset" restores the shipped defaults.

## Resolved design question

**Sidebar click = browse, not switch.** Clicking an environment in the sidebar only
swaps the menu's content. The real environment switch happens when the user opens
an app from it or presses "Switch to this environment". Rationale: browsing must not
consume the resources of environments the user is only previewing.

## Compatibility with the Live page

The same `menu.json` drives both the real menu and the web "Live" OS simulator, so
the simulator cannot drift from the shipped UI. Live-page tests reuse the M14
screenshot matrix.

## Acceptance gates (component level)

- [ ] `menu.json` schema validated by tests for all 7 environments.
- [ ] Open-to-visible < 100 ms measured on the reference VM and recorded in `docs/benchmarks/`.
- [ ] No env process spawned by sidebar browsing (verified via process snapshot test).
- [ ] Drag-reorder persists per environment; reset restores defaults.
- [ ] RTL: sidebar on the right; all M14 screenshot pairs pass.
- [ ] Keyboard + gamepad navigation complete in Gaming and Media templates.
- [ ] Every icon traces to an open-license source recorded in an icon manifest.
