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

# Gate-OS menu audit

**Observed:** 2026-12-04 at `a418373`. This audit describes repository artifacts, not a fresh
boot of the current commit.

## What is in the image

- **Observed:** Gate-OS builds from Ubuntu 24.04 with live-build. The selected desktop is KDE
  Plasma, not Deepin DDE; ADR-0002 supersedes the earlier DDE direction. The image and recorded
  QEMU evidence target Plasma 5.27 / Qt 5.15 ([ADR-0002](decisions/ADR-0002-i0-base-stack.md),
  [AUDIT.md](AUDIT.md), [GATE-MENU-EVIDENCE.md](GATE-MENU-EVIDENCE.md)).
- **Observed:** Gate Menu is packaged as the `io.gateos.menu` Plasma applet. Its view code is in
  the QML module under `shell/gate-menu/`; the applet is not the GTK manager window. The seven
  environment definitions are `menus/*/menu.json`, validated against
  [menu.schema.json](https://github.com/Ultra-Cube/Gate-OS/blob/main/docs/architecture/schemas/menu.schema.json).
  They use schema v1.1 and selection behavior
  `browse`.
- **Observed:** The menu has pinned groups, All Apps / Widgets view controls, search, an Enter
  action, provider-backed sections, a sparse override API, and a persistent bottom region. The
  common components include `EnterButton.qml`, `EnvironmentSidebar.qml`, `MenuStore.qml`,
  `ProviderRuntime.qml`, and `SectionsView.qml`.
- **Observed update:** the current worktree wires the compact panel button to a
  `PlasmaCore.Dialog` with `FullScreen` location and Qt Quick full-screen visibility. This wiring
  has not been validated in the target Plasma session or on an ISO.
- **Observed limitation:** app activation in `main.qml` still logs the requested desktop ID and
  closes the overlay rather than launching the app.

## Implementation and evidence

- **Observed:** Built-in providers cover local system/status, media, weather, games, and the six
  Odoo business feeds. `asset-export`, `design-render`, and `ultra-ai` remain explicit
  placeholders. Odoo model/method choices still need validation against a real configured
  instance ([menu-verification.md](qa/menu-verification.md),
  `gateos_manager/menu/providers_builtin.py`).
- **Observed:** Upstream integration includes v2 manifests, contract-smoke tests, an ownership
  scan, and Kodi skin/bridge files. Their presence does not prove a live upstream instance or
  successful ISO integration; see the verification checklist.
- **Observed:** CI-recorded QEMU images exist for the live desktop and the Everyday menu
  ([GATE-MENU-EVIDENCE.md](GATE-MENU-EVIDENCE.md)). `scripts/qemu-menu-shots.sh` also attempts
  captures for each browsed environment, search, and closing the menu. It does not generate
  the full light/dark, LTR/RTL, tablet/desktop, or state matrix required by the specification.
- **Unverified:** Tile launch and switch confirmation, forced-failure rollback, RTL rendering,
  touch/gamepad behavior, Calamares GUI installation, real hardware, and Secure Boot. Release
  limitations are listed in the [project README](https://github.com/Ultra-Cube/Gate-OS/blob/main/README.md);
  current QA state is in
  [menu-verification.md](qa/menu-verification.md).

## Decisions and next evidence

- **Decision status:** ADR-0003 now records Plasma 5.27 / Qt 5.15 as the current integration target,
  keeps the DDE package set out of the image, and leaves Plasma 6 / DDE as future PoCs. The ADR
  remains Proposed pending its integration checkpoint.
- **Observed alternative:** UbuntuDDE's Launchpad PPA lists Noble builds but explicitly calls them
  unsupported and the PPA untrusted. No supported, signed Noble package source has been verified for
  Gate-OS; source availability alone is not evidence that DDE's session or ISO path is supported. See
  [the DDE integration gate](ui-ux/desktop-integration.md).
- **Observed limitation of this session:** There is no local ISO or `qemu-system-x86_64`
  executable, so no additional real-system screenshot or boot claim can be made here. The
  existing QEMU screenshot script and CI job are the route to collect that evidence; the web
  simulator is not a substitute.
- **Next:** run the screenshot script against an ISO built from the intended commit, retain the
  QEMU logs and images, then close visual and interaction gaps one environment at a time.
  Leave external-provider behavior unverified until the corresponding live service is available.
