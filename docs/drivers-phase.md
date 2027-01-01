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

# Phase: device drivers and firmware

Status: implemented in code and unit tests; not tested on hardware.

## Goal

Give users one place to see which devices Gate-OS found, which driver each one
uses, which optional drivers exist, and which firmware updates are available,
using fwupd/LVFS, ubuntu-drivers-common, hwdata, pciutils and usbutils.

## Delivered

- Package `gateos_manager/drivers/` (runner, parsers, detection, policy,
  actions, CLI, API router).
- JSON schema `schemas/drivers-inventory.schema.json`.
- CLI `gateos drivers list|check|apply`.
- API `GET /drivers`, `GET /drivers/firmware`, `POST /drivers/apply`.
- Tests in `tests/test_drivers.py` with fixtures in `tests/fixtures/drivers/`.
- Design and policy: [drivers.md](drivers.md).

## Open items

| Item | Reason |
| --- | --- |
| Add `fwupd` and `ubuntu-drivers-common` to `iso/config/package-lists/gateos.list.chroot` | Installed size with dependencies was not measured, so the 5 MB budget is unconfirmed. `pciutils` and `usbutils` are already in `base.list.chroot`. |
| Verify on real hardware (NVIDIA, Intel/AMD GPU, Wi-Fi, a fwupd-supported laptop) | No hardware was available. |
| Check `fwupdmgr` flags against the fwupd version on the ISO | `--assume-yes`, `--no-reboot-check`, `--no-unreported-check` were not run. |
| Add `drivers.md` to the `mkdocs.yml` navigation | That file belongs to another owner. |
| Decide whether the audit log needs a tamper-evident store | Only the structured stdout log exists today. |
| Shell UI entry for drivers | Out of scope for this phase. |

## Exit criteria

1. A run on at least one physical machine with an NVIDIA GPU shows the
   candidate list, and a dry run and an opted-in install both behave as
   documented.
2. A run on a fwupd-supported device lists an update and applies it after
   `--yes`.
3. The ISO package-list test stays green (no non-free package in the ISO).
