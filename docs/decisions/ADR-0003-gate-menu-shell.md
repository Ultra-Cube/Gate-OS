# ADR-0003: Gate Menu shell, a Plasma plasmoid with a Plasma-free QML module

- **Status:** Proposed. Depends on [ADR-0002](ADR-0002-i0-base-stack.md), which is itself pending its I0 checkpoint.
- **Date:** 2026-11-28
- **Owners:** desktop-ui-engineer, orchestrator
- **Reviewers:** security-engineer, distro-release-engineer
- **Plan:** `docs/review/GATE-MENU-PLAN.md` (backlog items GM-01 to GM-05)

## Context

ADR-0002 decided that the Gate Menu and the seven-environment sidebar are built as a Plasma Look-and-Feel
package plus plasmoids, without forking Plasma. It did not choose the component technology, fix how the menu
is described, or say what clicking an environment does. This ADR covers those three points.

The repository today has no `.qml` file and no plasmoid metadata. The only UI code is the GTK4/libadwaita
manager window in `gateos_manager/ui/`, a 480x640 environment list that has no tile model, no full-screen mode
and no menu definition file. It is not a candidate for the shell.

## Options considered

| Option | Popup and full-screen | Extra runtime parts | Reversibility |
| --- | --- | --- | --- |
| A. Plasma plasmoid in QML | Compact/full representation is the popup model, KWin is already in the image | none beyond QML modules | coupled to the plasmoid API unless view logic is kept separate |
| B. Standalone Qt6/QML app with layer-shell | Possible, but anchoring, focus and dismissal are hand-written | `layer-shell-qt`, an autostart unit | portable to other compositors |
| C. GTK4 app with `gtk4-layer-shell` | Same hand-written work as B | `gtk4-layer-shell`, a second theming stack beside Breeze | portable, but duplicates toolkit plumbing |

## Decision

1. **Build the Gate Menu as a Plasma 6 plasmoid (option A), shipped with a Look-and-Feel package.**
   Package ids are `io.gateos.menu` and `io.gateos.lookandfeel`.
2. **Keep all view logic in a Plasma-free QML module** (`gatemenu/`, importing only QtQuick, Controls and
   Layouts). The plasmoid's `main.qml` is a thin shim that maps the module onto
   `compactRepresentation` and `fullRepresentation`. Moving to option B later means replacing the shim.
3. **Describe each environment's menu in `menus/<dir>/menu.json`**, validated by `schemas/menu.schema.json`.
   The environment manifest points at it with `spec.menu.ref`. The two stay separate: the manifest owns runtime,
   the menu owns presentation. The environment id inside the menu must equal `metadata.name` of the manifest.
   The directory name may differ (`dev` uses `menus/development/`), so the manifest ref is authoritative.
4. **Menu data is inert.** Apps are identified by `desktopId` only, icons by `gateos:`, `theme:` or `app:`
   references, and live tiles render a placeholder until a provider runtime exists. A menu file cannot carry a
   command line, path, URL or script.
5. **User changes are a sparse patch** (`schemas/menu-overrides.schema.json`). Deleting the patch restores the
   shipped menu. The bottom region cannot be patched.
6. **Retire the DDE direction.** `docs/ui-ux/desktop-integration.md` and `gateos_manager/ui/dde_panel.py` assume
   an interim DDE shell, which ADR-0002 superseded. The GTK4 window stays as an admin tool. Editing those files
   is outside this change and left to the owners of those paths.

## Browse versus switch

Clicking an environment in the sidebar only browses it. A switch begins only from an explicit action.

```mermaid
stateDiagram-v2
    [*] --> Browsing
    Browsing --> Previewing: SELECT_ENV(e) where e is not active
    Previewing --> Previewing: SELECT_ENV(f)
    Previewing --> Browsing: SELECT_ENV(active)
    Previewing --> Confirming: GOTO_ENV
    Previewing --> Confirming: OPEN_APP(t) where t.requiresEnvironment
    Browsing --> Browsing: OPEN_APP(t) where not t.requiresEnvironment
    Previewing --> Previewing: OPEN_APP(t) where not t.requiresEnvironment
    Confirming --> Switching: CONFIRM
    Confirming --> Previewing: CANCEL
    Switching --> Browsing: SWITCH_OK
    Switching --> Previewing: SWITCH_FAILED
```

Rules:

- **Browsing and previewing start nothing.** They read a `menu.json` file. No API call, process, container,
  systemd unit or provider poll is made. The menu shows "You are still in X" while previewing.
- **Two triggers start a switch:** the "Go to this environment" button, and opening an app tile that sets
  `requiresEnvironment` while another environment is shown. Both pass through a confirmation sheet that names
  the target. The schema fixes `sidebar.selectionBehavior` to `browse` and `gotoButton.confirm` to `true`.
- **The menu never switches by itself.** It calls `POST /switch/{name}` on the existing Control API and trusts
  the orchestrator's stop, profile and start stages and its rollback. HTTP 200 is not success, because the
  body status can be `error` or `rolled_back`.
- **On failure** the menu stays on the previewed environment and reports that the previous one is still active.
  A recovery panel for a failed rollback, as described in the plan (section 6), is not part of this ADR's skeleton.
- **The bottom region is always reachable,** including a back-to-desktop action, so the menu cannot trap the user.
- **Proprietary applications** (for example Steam, Burp Suite) are allowed as tiles only when marked
  `provenance: proprietary`, `distribution: user-installed`, and shown only when installed. Gate-OS neither
  ships nor redistributes them.

## Consequences

- Positive: popup and full-screen modes use the Plasma model with no new runtime service. The Plasma-free
  module can be loaded by an offscreen test harness. One schema describes all seven menus.
- Negative: Plasma-API coupling remains in the shim. QML modules (for example `qml6-module-qtquick-controls`)
  must be added to the ISO package list, which is outside this change.
- The ISO size budget in ADR-0002 is unaffected by this ADR but unmeasured for the plasmoid.

## Not decided here

- The loader service that validates, merges and watches menu files (GM-05). The skeleton reads files with
  `XMLHttpRequest`, which Qt blocks for `file://` URLs unless `QML_XHR_ALLOW_FILE_READ=1` is set.
- Full-screen surface type, search, taskbar, paged launcher and gamepad input.
- The licence of the in-house icon set. `assets/icons/ICONS.manifest.json` declares GPL-3.0-or-later; the root
  `LICENSE` is a custom text, so the owner must confirm.
- Whether `everyday` and `business` get their own `spec.profile.category` values. The manifests added with
  this change use `custom` because the current schema enum has no such values.

## Verification status

The JSON Schemas, the seven menus, the manifest links and the icon manifest are checked by
`tests/test_menu_schema.py`. The QML, plasmoid metadata and Look-and-Feel files were written without a Qt or
Plasma host and have not been parsed, linted or run. See `shell/gate-menu/README.md`.
