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

**Implementation update (2026-12-04):** the repository now contains the `io.gateos.menu` plasmoid, a
Plasma-free QML view module, seven v1.1 menu definitions, and provider/API integration. The recorded ISO
target is Plasma 5.27 / Qt 5.15 (`docs/AUDIT.md`, `docs/GATE-MENU-EVIDENCE.md`). This supersedes the
earlier implementation-plan assumption of a Plasma 6 / Qt 6 runtime; the current branch has not yet been
booted in QEMU.

The GTK4/libadwaita application in `gateos_manager/ui/` remains an administration client, not the desktop
shell.

## Options considered

| Option | Popup and full-screen | Extra runtime parts | Reversibility |
| --- | --- | --- | --- |
| A. Plasma plasmoid in QML | Compact/full representation is the popup model, KWin is already in the image | none beyond QML modules | coupled to the plasmoid API unless view logic is kept separate |
| B. Standalone Qt6/QML app with layer-shell | Possible, but anchoring, focus and dismissal are hand-written | `layer-shell-qt`, an autostart unit | portable to other compositors |
| C. GTK4 app with `gtk4-layer-shell` | Same hand-written work as B | `gtk4-layer-shell`, a second theming stack beside Breeze | portable, but duplicates toolkit plumbing |
| D. UbuntuDDE desktop packages | The UbuntuDDE PPA lists Noble builds but is marked unsupported and untrusted; no supported, signed Noble source has been verified | adds a second desktop/session stack and a third-party package source | package listings do not establish supported installation, startup, or Gate Menu integration |

**DDE evidence:** the [UbuntuDDE Stable Release PPA on Launchpad](https://launchpad.net/~ubuntudde-dev/+archive/ubuntu/stable)
describes its packages as unsupported and the PPA as untrusted; Noble builds there are not an approved Gate-OS
package source. The upstream project and licensing review is recorded in
[desktop-integration.md](../ui-ux/desktop-integration.md). Source availability does not prove a supported
Ubuntu session or Gate Menu integration. The existing S10 shell study also favored Plasma's Look-and-Feel and
plasmoid surfaces for Gate-OS's needs.

## Decision

1. **Use the deployed Plasma 5.27 / Qt 5.15 stack as the current Gate Menu integration target (option A).**
   The packaged applet id is `io.gateos.menu`; the Look-and-Feel package id is `io.gateos.lookandfeel`.
2. **Keep all view logic in a Plasma-free QML module** (`gatemenu/`, importing only QtQuick, Controls and
   Layouts). The plasmoid's `main.qml` is a thin shim that maps the module onto
   `compactRepresentation` and `fullRepresentation`. Keep imports and APIs compatible with the ISO's actual
   Qt version; moving to option B later means replacing the shim.
3. **Describe each environment's menu in `menus/<dir>/menu.json`**, validated by `schemas/menu.schema.json`.
   The environment manifest points at it with `spec.menu.ref`. The two stay separate: the manifest owns runtime,
   the menu owns presentation. The environment id inside the menu must equal `metadata.name` of the manifest.
   The directory name may differ (`dev` uses `menus/development/`), so the manifest ref is authoritative.
4. **Menu data is inert.** Apps are identified by `desktopId` only, icons by `gateos:`, `theme:` or `app:`
   references, and live tiles render a placeholder until a provider runtime exists. A menu file cannot carry a
   command line, path, URL or script.
5. **User changes are a sparse patch** (`schemas/menu-overrides.schema.json`). Deleting the patch restores the
   shipped menu. The bottom region cannot be patched.
6. **Do not replace the current Plasma session with DDE in this phase.** The UbuntuDDE PPA's Noble package
   listings are not evidence of a supported, signed package source. Keep the existing desktop package set
   unchanged; `scripts/install-dde.sh` now fails closed without changing the host. Reconsider DDE only after
   a separate disposable-image PoC verifies boot/session reliability, Gate Menu integration, updates, licensing,
   and rollback against the current Plasma image.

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
- Negative: Plasma-API coupling remains in the shim. The precise Qt/QML packages must match the target image;
  a future Plasma 6 / Qt 6 upgrade is a separate compatibility and image-size change.
- The ISO size budget in ADR-0002 is unaffected by this ADR but unmeasured for the plasmoid.

## Not decided here

- The loader service that validates, merges and watches menu files (GM-05). The skeleton reads files with
  `XMLHttpRequest`, which Qt blocks for `file://` URLs unless `QML_XHR_ALLOW_FILE_READ=1` is set.
- The production launcher service for `desktopId` requests (GM-15), a custom taskbar, paged
  launcher, and gamepad/touch input.
- The licence of the in-house icon set. `assets/icons/ICONS.manifest.json` declares GPL-3.0-or-later; the root
  `LICENSE` is a custom text, so the owner must confirm.
- Whether `everyday` and `business` get their own `spec.profile.category` values. The manifests added with
  this change use `custom` because the current schema enum has no such values.
- A future move to Plasma 6 / Qt 6, standalone layer-shell, or a DDE-hosted desktop. Each needs a separate
  compatibility PoC and an updated ISO boot/screenshot proof before adoption.

## Implementation updates

- The Plasma shim now opens a `PlasmaCore.Dialog` with full-screen location and Qt Quick full-screen
  visibility. `Meta+Alt+G` activation is routed through the applet's expanded state to that dialog.
  This is source-level wiring only; target-session behavior still needs QEMU/ISO verification.
- Application launch remains intentionally unimplemented. The current launch callback logs the
  `desktopId` and closes the overlay. The API system service runs as `gateosd` and does not have the
  interactive session's `XDG_RUNTIME_DIR` or D-Bus environment, so launching a GUI app directly from
  that service would not reliably start it in the user's session. Do not execute a command from
  `menu.json`; GM-15 requires a user-session launcher that accepts a validated desktop ID over
  identity-bound IPC and performs `.desktop` activation.

## Verification status

The JSON Schemas, seven menus, manifest links, and icon manifest are checked by `tests/test_menu_schema.py`.
QEMU evidence recorded in [GATE-MENU-EVIDENCE.md](../GATE-MENU-EVIDENCE.md) confirms the applet loaded without
QML errors and the Everyday menu was visible on earlier commits. Those screenshots do not prove the current
host wiring or the full seven-environment/RTL/touch matrix; see
[`docs/AUDIT-MENUS.md`](../AUDIT-MENUS.md) and [`menu-verification.md`](../qa/menu-verification.md).
