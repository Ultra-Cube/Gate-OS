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

# Optional DDE session integration

**Status:** active integration research; production DDE session support remains unverified and is not shipped.

Gate-OS currently ships Plasma as its desktop. The maintainer requests that DDE remain an active integration
target, so development can proceed on the adapter contract and disposable-image investigation. Gate-OS does not
currently install, ship, or claim support for a DDE session. The installer script deliberately refuses to change
the host until package provenance and session integration can be verified.

## Upstream project review

The repositories below are the upstream UI components identified for evaluation. Repository license metadata is
initial evidence only; a selected source revision, exact license text, notices, and redistribution terms must be
reviewed before any component is bundled.

| Upstream | Observed status | License metadata | Gate-OS status |
|---|---|---|---|
| [dde-desktop](https://github.com/linuxdeepin/dde-desktop) | Redirects to an archived repository; upstream says the code was merged into [dde-file-manager](https://github.com/linuxdeepin/dde-file-manager). | No current component release selected. | Do not treat as a current standalone project. |
| [dde-control-center](https://github.com/linuxdeepin/dde-control-center) | Public upstream source. | GPL-3.0 | Not bundled; no version or supported Ubuntu package source selected. |
| [dde-launcher](https://github.com/linuxdeepin/dde-launcher) | Legacy launcher; upstream's [dde-launchpad](https://github.com/linuxdeepin/dde-launchpad) now replaces it. | GPL-3.0-or-later for dde-launchpad | Neither project is bundled; no Noble package version or session binding selected. |
| [dde-dock](https://github.com/linuxdeepin/dde-dock) | Public upstream source. | LGPL-3.0 | Not bundled; no version or supported Ubuntu package source selected. |
| [dde-kwm](https://github.com/linuxdeepin/dde-kwm) / [dde-kwin](https://github.com/linuxdeepin/dde-kwin) | DDE names the KWin integration in its desktop repo; the current window-manager project is [deepin-kwin](https://github.com/linuxdeepin/deepin-kwin). | GPL-2.0-or-later per current deepin-kwin README | Requires Qt 6.7+ and KDE Frameworks 6; the current Gate-OS ISO has Qt 5.15 / Plasma 5.27. Not bundled or ABI-compatible without a separate session proof. |
| [dde](https://github.com/linuxdeepin/dde) | Upstream aggregate project lists a broad session dependency set, including `dde-desktop`, `dde-session-ui`, `startdde`, dock, launcher, control center, and `dde-kwin`. | Aggregate metadata is not a substitute for each package's license. | Useful for dependency discovery only; it does not establish Noble binary availability or a supported Ubuntu session. |

Ubuntu Noble's package index includes some Deepin applications/integration libraries, but this does not establish a
complete DDE session: the upstream aggregate project lists many more required components and still names legacy
`dde-launcher`/`dde-kwin` pieces while current upstream projects have replacements. The
[UbuntuDDE Stable PPA](https://launchpad.net/~ubuntudde-dev/+archive/ubuntu/stable) is a third-party PPA and is
not an approved Gate-OS package source. Gate-OS must not enable it as an installer shortcut. No supported, signed
Noble source for a complete DDE session has been verified for this work.

## Current implementation boundary

- [ADR-0002](../decisions/ADR-0002-i0-base-stack.md) keeps Plasma as the current default desktop.
- `gateos_manager/ui/shell_adapter.py` provides shared event contracts plus callback-only `PlasmaShellAdapter`
  and `DDEShellAdapter` binding points. `DEFAULT_SHELL_ADAPTERS` currently registers Plasma only. These do not
  import shell-private APIs or launch applications.
- `DDEPanelPlugin` injects the DDE adapter contract but does not register with DDE: `DDE_AVAILABLE` remains false
  until a documented, versioned host integration and actual session are verified.
- `scripts/install-dde.sh` exits without running package or repository commands; `tests/test_dde_installer.py`
  verifies that it refuses the unverified source.
- The default ISO package list is unchanged; no DDE packages or session files are bundled.

## Next implementation work

1. Keep Plasma as the production path and expose session choice to a user-visible selector only after an adapter
   reports verified availability; do not import toolkit- or shell-private modules into the manager.
2. Build a disposable Ubuntu Noble image outside the Gate-OS ISO and query the UbuntuDDE PPA metadata for a
   complete, dependency-resolvable package set. Record fingerprints, `InRelease` verification, package versions,
   dependencies, and image size. A valid apt signature proves archive integrity, not Canonical support.
3. If the isolated image resolves cleanly, add a separate optional DDE image build and verify SDDM session startup,
   rollback to Plasma, Gate Menu entry, accessibility/input, and updates before proposing any ISO changes.

## Requirements before a disposable DDE proof of concept

1. Select a source suitable for the experiment. Record its signing key fingerprint, verified repository metadata,
   pinned package versions, update policy, and source licenses. Keep third-party PPA packages out of production ISO
   until explicitly reviewed and approved.
2. Verify package names, session files, dependencies, and startup behavior on a disposable Ubuntu 24.04 image.
   Do not infer a working session from source-repository availability.
3. Implement a Gate-OS binding only against a documented, versioned DDE API or supported desktop integration
   surface. The current callback contract is a placeholder seam, not a working panel plugin. Do not guess plugin
   module names or silently ignore registration failures.
4. Keep Plasma available and the default. Demonstrate that failed DDE startup returns to Plasma without removing
   packages or modifying user data.
5. Run BIOS and UEFI QEMU tests for session startup, Gate Menu access, switching feedback, rollback, and screenshots.
   QEMU evidence is not a substitute for testing hardware-specific display or input behavior.
6. Update the license register and required notices before redistributing any DDE package or upstream asset.

Until these gates pass, DDE is not an install option and the web simulator is not evidence of desktop-session
support.
