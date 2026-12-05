# Optional DDE session integration

**Status:** blocked pending a supported, signed Ubuntu 24.04 package source and a real-session proof of concept.

Gate-OS currently ships Plasma as its desktop. DDE remains an optional research direction; the project does not
currently install, ship, or claim support for a DDE session. The existing installer script deliberately refuses to
change the host until package provenance and session integration can be verified.

## Upstream project review

The repositories below are the upstream UI components identified for evaluation. Repository license metadata is
initial evidence only; a selected source revision, exact license text, notices, and redistribution terms must be
reviewed before any component is bundled.

| Upstream | Observed status | License metadata | Gate-OS status |
|---|---|---|---|
| [dde-desktop](https://github.com/linuxdeepin/dde-desktop) | Redirects to an archived repository; upstream says the code was merged into [dde-file-manager](https://github.com/linuxdeepin/dde-file-manager). | No current component release selected. | Do not treat as a current standalone project. |
| [dde-control-center](https://github.com/linuxdeepin/dde-control-center) | Public upstream source. | GPL-3.0 | Not bundled; no version or supported Ubuntu package source selected. |
| [dde-launcher](https://github.com/linuxdeepin/dde-launcher) | Public upstream source. | GPL-3.0 | Not bundled; no version or supported Ubuntu package source selected. |
| [dde-dock](https://github.com/linuxdeepin/dde-dock) | Public upstream source. | LGPL-3.0 | Not bundled; no version or supported Ubuntu package source selected. |
| [dde-kwin](https://github.com/linuxdeepin/dde-kwin) | Public upstream KWin integration source. | GPL-3.0-or-later | Not bundled; no version or supported Ubuntu package source selected. |

These source repositories do not establish that a complete DDE session is available from a supported Ubuntu Noble
archive. The [UbuntuDDE Stable PPA](https://launchpad.net/~ubuntudde-dev/+archive/ubuntu/stable) lists Noble
builds, but Launchpad labels the PPA unsupported and untrusted. Gate-OS must not enable it as an installer shortcut.
No other supported, signed Noble package source has been verified for this work.

## Current implementation boundary

- [ADR-0002](../decisions/ADR-0002-i0-base-stack.md) keeps Plasma as the current default desktop.
- `gateos_manager/ui/shell_adapter.py` provides generic callbacks for environment-list and switch events. It does
  not launch a DDE panel plugin.
- `DDEPanelPlugin` is a compatibility placeholder that forwards callbacks only. It intentionally does not import
  the unverified `dde_plugin_manager` module or claim that a DDE panel is available.
- `scripts/install-dde.sh` exits without running package or repository commands; `tests/test_dde_installer.py`
  verifies that it refuses the unverified source.
- The default ISO package list is unchanged; no DDE packages or session files are bundled.

## Requirements before a disposable DDE proof of concept

1. Select an official or otherwise supported Noble package source. Record its signing key fingerprint, repository
   metadata, pinned package versions, update policy, and source licenses.
2. Verify package names, session files, dependencies, and startup behavior on a disposable Ubuntu 24.04 image.
   Do not infer a working session from source-repository availability.
3. Implement a Gate-OS binding only against a documented, versioned DDE API or supported desktop integration
   surface. Do not guess plugin module names or silently ignore registration failures.
4. Keep Plasma available and the default. Demonstrate that failed DDE startup returns to Plasma without removing
   packages or modifying user data.
5. Run BIOS and UEFI QEMU tests for session startup, Gate Menu access, switching feedback, rollback, and screenshots.
   QEMU evidence is not a substitute for testing hardware-specific display or input behavior.
6. Update the license register and required notices before redistributing any DDE package or upstream asset.

Until these gates pass, DDE is not an install option and the web simulator is not evidence of desktop-session
support.
