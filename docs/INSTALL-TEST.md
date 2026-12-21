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

# Install test

`scripts/qemu-install-test.sh` installs Gate-OS from the ISO onto a blank
virtual disk under QEMU, then boots that disk alone and checks that the
installed system comes up. It needs no display and no human.

```text
scripts/qemu-install-test.sh [--bios|--uefi] [--keep-disk] <iso>
scripts/ci/run-install-test.sh <iso> [bios|uefi|both]
```

Requires `qemu-system-x86_64`, `qemu-img`, and one of `xorriso`, `bsdtar` or
`7z`. `--uefi` also needs the `ovmf` package. KVM is used when `/dev/kvm` is
usable, otherwise TCG with much longer deadlines.

## How it works

1. **Install phase.** The script creates a blank qcow2 disk (default 20G) and
   attaches it as a virtio disk with serial `GATEOSTEST`. It extracts
   `/casper/vmlinuz` and `/casper/initrd` from the ISO and boots them directly
   with the ISO as a CD and `gateos.autoinstall=1` on the kernel command line.
   (The ISO's boot menu has no such entry and must not get one.)
2. In the live session, `gateos-auto-install.service` runs
   `/usr/lib/gateos/auto-install.sh`. The unit has
   `ConditionKernelCommandLine=gateos.autoinstall=1`, and the script checks the
   command line again. On a normal boot nothing happens.
3. `auto-install.sh` refuses to run unless `/dev/vda` is behind a virtio
   controller, has serial `GATEOSTEST`, is between 8 and 64 GiB, has no
   partitions or signatures, and has nothing mounted. Then it:
   partitions (GPT; ESP + ext4 on UEFI, BIOS-boot + ext4 on BIOS), unpacks
   `/cdrom/casper/filesystem.squashfs`, writes fstab/hostname/user, installs
   GRUB for the detected firmware, runs `/usr/local/bin/gateos-post-install` in
   the chroot, adds an installed-system marker service, and powers off.
   Settings come from `/etc/gateos/auto-install.conf`.
4. **Boot phase.** QEMU starts again with the disk only: no ISO, no `-kernel`.
   The installed system's `gateos-installed-marker.service` prints
   `GATEOS-BOOT: systemd`, then `GATEOS-BOOT: gateos-api` once
   `gateos-api.service` is active, then `GATEOS-INSTALLED-OK`.

The live boot-marker service is removed by `gateos-post-install`, so the
installed system needs its own marker. That service and
`/usr/lib/gateos/installed-markers.sh` are written into the target by
`auto-install.sh`; a real Calamares install does not have them.

UEFI installs use `grub-install --removable --no-nvram`, so a blank OVMF
variable store can boot the disk without a boot entry. The install and boot
phases share one writable copy of the OVMF VARS file.

## Serial markers

Install phase: `GATEOS-INSTALL: start`, `partitioned`, `unpacked`,
`bootloader`, `post-install`, `done`. On failure the installer prints
`GATEOS-INSTALL: failed <stage>: <reason>` and powers off.

Boot phase: `GATEOS-BOOT: systemd`, `GATEOS-BOOT: gateos-api`,
`GATEOS-INSTALLED-OK`.

Markers are matched as an ordered subsequence of the serial log.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Installed, rebooted from disk, all three boot markers seen |
| 2 | Usage error or missing prerequisite |
| 3 | QEMU failed to start |
| 4 | Could not extract kernel/initrd from the ISO |
| 40 | `GATEOS-INSTALL: start` missing (auto-install never ran, or its guard refused) |
| 41 | `partitioned` missing |
| 42 | `unpacked` missing |
| 43 | `bootloader` missing |
| 44 | `post-install` missing |
| 45 | `done` missing |
| 46 | Installer printed `GATEOS-INSTALL: failed ...` |
| 47 | `done` seen but the guest did not power off within 180 s |
| 48 | Kernel panic during install |
| 49 | casper could not find the live medium during install |
| 50 | Installed system never reached `GATEOS-BOOT: systemd` |
| 51 | `GATEOS-BOOT: gateos-api` missing |
| 52 | `GATEOS-INSTALLED-OK` missing |
| 53 | Installed system: bootloader or firmware failure (no bootable device, GRUB rescue) |
| 54 | Installed system: kernel panic |
| 55 | Installed system: systemd emergency or rescue mode |
| 56 | Installed system: initramfs could not mount the root filesystem |

A timeout or early QEMU exit reports the code of the first missing marker.
Fatal patterns in the log (46, 48, 49, 53 to 56) win over a plain timeout.

## Artifacts

In `dist/qemu-install/` (or `--out`): `<iso>.<fw>.install.serial.log`,
`<iso>.<fw>.boot.serial.log`, per-phase `.qemu.log`, `.qmp.log` and
`.screen.png` (`.ppm` on QEMU older than 7.1), and `<iso>.<fw>.summary.txt`.
The qcow2 disk is deleted at exit unless `--keep-disk` is given.

## Enabling the service in the image

The build hook `iso/config/hooks/0100-gateos-manager.chroot` runs `systemctl enable gateos-auto-install.service` next to the `gateos-ci-marker.service` line. Enabling it is safe for release ISOs: the unit's `ConditionKernelCommandLine=gateos.autoinstall=1` makes it a no-op without that parameter.

## Exit code meaning

The script exits 0 only when the installed disk booted alone and printed all three boot markers. Any other code names the first stage that failed (table above). CI treats a non-zero exit as a failed job.

## Known limits

- This is not the Calamares GUI path. It does not load Calamares, its
  `settings.conf`, its modules, its branding or its partitioning. A mistake in
  those files will not be caught here.
- It proves that the unpacked squashfs, an ext4 root, GRUB, and
  `gateos-post-install` produce a bootable system with `gateos-api.service`
  active. It does not prove that Calamares produces the same layout.
- The test user has a locked password and the live autologin is removed by the
  post-install hook, so no login or desktop session is checked. The installed
  system's SDDM and Plasma session are not asserted.
- The serial console and a one-second GRUB menu are configured on the installed
  system (`/etc/default/grub.d/99-gateos-install.cfg`) so CI can see the boot.
  A real install does not get this.
- `gateos-post-install` purges `casper` with apt and rebuilds the initramfs.
  Without network in the guest the purge logs a warning and continues. QEMU
  user-mode networking is on by default, so the purge normally runs.
- The post-install hook sets `GATEOS_SECURITY_ENFORCE=1`. If `gateos-api`
  cannot start in enforce mode on a fresh install, this test fails with exit 51.
  That is the intended signal.
- UEFI Secure Boot is not tested. The disk is installed with the
  `--removable` fallback path, not an NVRAM boot entry.

## Status

**Passing.** CI run [46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs) (commit `9210068`), under TCG:

| Firmware | Duration | Install markers | Boot markers |
|---|---|---|---|
| BIOS | 471 s | `start`, `partitioned`, `unpacked`, `bootloader`, `post-install`, `done` | `GATEOS-BOOT: systemd`, `GATEOS-BOOT: gateos-api`, `GATEOS-INSTALLED-OK` |
| UEFI | 503 s | same | same |

CI run [46515608649](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46515608649/jobs) (commit `7daa4d8`) passed again.

## Not yet proven

- The Calamares GUI install path. This test uses the scripted installer (`auto-install.sh`, gated by `gateos.autoinstall=1`) and never runs Calamares.
- Real hardware, Secure Boot, and a login or desktop session on the installed system.
- Install on KVM. CI runs under TCG; the deadlines (5400 s install, 3000 s boot) are estimates that the observed 471 s and 503 s totals did not approach.
