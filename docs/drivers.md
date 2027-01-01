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

# Drivers and firmware

Gate-OS can inventory hardware, list driver candidates and report pending
firmware updates. It reuses upstream Linux projects and does not ship its own
driver database. Code: `gateos_manager/drivers/`.

## Commands

```text
gateos drivers list  [--json]     devices, driver candidates, firmware updates
gateos drivers check [--json]     driver candidates and firmware updates only
gateos drivers apply --driver PACKAGE [--allow-nonfree] [--yes]
gateos drivers apply --firmware DEVICE_ID [--yes]
```

`apply` is a dry run unless `--yes` is given. The dry run prints the command
that would be executed.

## Data sources

| Purpose | Tool or file | Upstream |
| --- | --- | --- |
| PCI inventory and bound kernel driver | `lspci -nn -k` (pciutils) | <https://mj.ucw.cz/sw/pciutils/> |
| USB inventory | `lsusb` (usbutils) | <https://github.com/gregkh/usbutils> |
| Vendor and device names | `pci.ids`, `usb.ids` (hwdata) | <https://github.com/vcrhonek/hwdata> |
| Proprietary driver candidates | `ubuntu-drivers devices` (ubuntu-drivers-common) | <https://launchpad.net/ubuntu/+source/ubuntu-drivers-common> |
| Firmware updates | `fwupdmgr get-updates --json` (fwupd) | <https://fwupd.org/> and <https://github.com/fwupd/fwupd> |
| Firmware catalogue | LVFS, queried by fwupd | <https://fwupd.org/lvfs/> |

Fallbacks: if `lspci` is missing, PCI devices are read from
`/sys/bus/pci/devices` (ids and bound driver only). Missing names are filled
from hwdata when `pci.ids` or `usb.ids` exist under `/usr/share/hwdata` or
`/usr/share/misc`.

## Design

- `runner.py` is the only code that starts processes. It takes a list of
  arguments, never uses a shell, applies a timeout, caps output at 4 MiB and
  accepts only five allow-listed tools. A missing tool, a timeout or an OS error
  comes back as a result with `status` set to `unavailable`, `timeout` or
  `error`. It never raises.
- `parsers.py` holds pure parsers. `detect.py` calls the runner and builds an
  `Inventory`. `policy.py` decides what is allowed. `actions.py` executes.
- `fwupdmgr get-updates` exits with code 2 when nothing is pending. That is
  treated as an empty list, not an error.
- The data model is in `model.py`. Its JSON form is described by
  `schemas/drivers-inventory.schema.json` (schema id `gateos.drivers-inventory.v1`).
- The tool status list in every inventory tells the caller which sources were
  unavailable, so an empty device list is distinguishable from a failed scan.

## Policy

1. Proprietary drivers are opt-in. A candidate whose license is `non-free` or
   `unknown` needs `--allow-nonfree` (API: `allow_nonfree: true`) on every
   apply. Nothing is installed by default or in the background.
2. Proprietary drivers are never bundled in the ISO. A test
   (`test_iso_package_lists_have_no_nonfree`) fails if a known non-free package
   name (for example `nvidia-*`, `broadcom-sta`, `bcmwl-*`) appears in
   `iso/config/package-lists/`.
3. Firmware updates always need explicit confirmation (`--yes`, API
   `confirm: true`). Each firmware entry carries `requires_confirmation: true`.
4. Only a driver package reported by `ubuntu-drivers` for this machine, or a
   device id reported by fwupd as having a pending update, can be applied.
   Package names and device ids are validated against a strict pattern before
   they reach a command line.
5. Every apply, including dry runs and refusals, writes a `drivers.audit` event
   through `gateos_manager.logging.structured` with the action, target, actor
   (`cli` or `api`) and outcome. That structured JSON log is the audit
   mechanism the repository has. No separate append-only audit store exists
   yet.

## API

All routes use the same `require_auth` dependency as the other state-exposing
routes, so they follow the security posture: with the default enforcing posture
and no configured credential, they return 401.

| Route | Purpose |
| --- | --- |
| `GET /drivers` | devices and driver candidates |
| `GET /drivers/firmware` | pending firmware updates |
| `POST /drivers/apply` | body `{"kind": "driver" or "firmware", "target": "...", "confirm": false, "allow_nonfree": false}` |

`POST /drivers/apply` is a dry run unless `confirm` is true.

## Not verified

- No test ran on real hardware. Tests use fixture output written in the
  documented formats of `lspci -nn -k`, `lsusb`, `ubuntu-drivers devices` and
  `fwupdmgr --json`. The fixtures were not captured from a physical machine, so
  parser behaviour on other tool versions or locales is unverified.
- Installing a driver (`apt-get install`) and applying firmware
  (`fwupdmgr update`) were never executed against a real system. The exact
  `fwupdmgr` flags should be checked against the fwupd version that ships on
  the ISO.
- The apply step needs root. The package does not escalate privileges.
- Firmware updates that need a reboot or a UEFI capsule are staged by fwupd;
  Gate-OS does not verify that they completed.
- Hardware support is not claimed. Gate-OS reports what the upstream tools
  report.
- `fwupd` and `ubuntu-drivers-common` are not added to the ISO package lists
  yet (see [the phase plan](drivers-phase.md)). `pciutils` and `usbutils` are
  already installed.
