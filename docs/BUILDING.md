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

# Building Gate-OS

Gate-OS images are built with **live-build** from the declarative tree in `iso/`.
This is the path decided in [ADR-0002](decisions/ADR-0002-i0-base-stack.md); the older
extract-and-repack script (`scripts/build-iso.sh`) is retired and kept only as a reference.

## Where builds actually run

| Environment | Supported | Why |
|---|---|---|
| GitHub Actions `ubuntu-24.04` | **Yes — this is the supported path** | Root, loop devices, ~65 GiB of scratch on `/mnt`, reproducible toolchain |
| A Linux VM or bare-metal Ubuntu 24.04 | Yes | Same as CI, needs root and ~20 GiB free |
| A privileged container on a Linux host | Usually | Needs `--privileged` and a working `/dev/loop*` |
| WSL2 | **No** | Loop devices and chroots are unreliable; `make iso` warns and continues at your own risk |
| macOS / Windows directly | No | live-build is Linux-only |

The `iso/preflight.sh` validation, by contrast, runs anywhere bash and coreutils exist —
including Git Bash on Windows. Run it before you push.

## Quick reference

```bash
# 1. Static validation. Seconds, no root, no network. Run this first, always.
bash iso/preflight.sh --verbose
make iso-check

# 2. Real build. Root, ~20 GiB scratch, 40-120 minutes.
sudo bash iso/build.sh --output dist/iso
sudo make iso

# 3. Prove it boots, unattended.
bash scripts/qemu-boot-test.sh dist/iso/gate-os-*.iso --bios
make qemu-boot ISO=dist/iso/gate-os-0.0.6-amd64.iso
```

### Prerequisites on Ubuntu 24.04

```bash
sudo apt-get install -y --no-install-recommends \
  live-build debootstrap \
  squashfs-tools xorriso genisoimage \
  isolinux syslinux-common syslinux-utils \
  mtools dosfstools \
  grub-pc-bin grub-efi-amd64-bin grub-common \
  librsvg2-bin cpio xz-utils

# For the boot proof:
sudo apt-get install -y --no-install-recommends qemu-system-x86 ovmf
```

Ubuntu noble ships **live-build 3.0~a57-1ubuntu49**, Ubuntu's fork of Debian's 3.0 alpha.
Its option set differs from Debian's current live-build, which is why `iso/auto/config`
probes every option against `lb config --help` before using it instead of assuming.

### `iso/build.sh` options

| Option | Effect |
|---|---|
| `--output DIR` | Where the ISO and its `.sha256` land. Default `dist/iso`. |
| `--build-dir DIR` | Scratch tree. Default `/tmp/gateos-lb-build`. CI uses `/mnt/gateos-lb-build`. |
| `--version V` | Version in the ISO name. Default: `pyproject.toml`. |
| `--with-firmware` | Adds `linux-firmware` (~1 GiB installed). Needed for broad hardware support, exceeds the 3.0 GiB squashfs budget. |
| `--no-markers` | Omits the boot-marker service. The ISO then cannot pass `qemu-boot-test.sh`. |
| `--check-only` | Preflight only. No root needed. |
| `--dry-run` | Stage the tree, run `lb config`, stop before `lb build`. |

Exit codes: `2` usage, `3` not root, `4` missing tool, `5` preflight failed,
`6` `lb config` failed, `7` `lb build` failed, `8` no bootable output.

## What the ISO contains

The live image is the base system plus the Plasma shell plus `gateos-manager`. Work
environments are **not** baked in: they arrive later as signed, digest-pinned packs
(ADR-0001 §5). That is what keeps the squashfs inside the 3.0 GiB budget from ADR-0002,
which the CI build enforces and reports in the job summary.

| Tree | Purpose |
|---|---|
| `iso/auto/config` | The `lb config` invocation. Option-probing, mirrors, casper initramfs, xz squashfs, serial console on the kernel cmdline. |
| `iso/config/package-lists/base.list.chroot` | Base system, boot chain tooling, graphics, pipewire. |
| `iso/config/package-lists/desktop.list.chroot` | Plasma Wayland session and the few applications the live session needs. |
| `iso/config/package-lists/gateos.list.chroot` | Python runtime, GTK bindings, podman. |
| `iso/config/package-lists/firmware.list.chroot.optional` | `linux-firmware`, enabled only by `--with-firmware`. |
| `iso/config/hooks/0100-gateos-manager.chroot` | Installs the manager into `/opt/gateos-venv`, seeds `/etc/gateos/environments`, enables the units. |
| `iso/config/hooks/0101-syslinux-compat.chroot` | Bridges noble's syslinux 6.x paths and `rsvg-convert` to what live-build 3.0 expects. |
| `iso/config/hooks/0100-isolinux-finalize.binary` | Writes the real boot menu with the discovered kernel version. Fails the build if there is no kernel. |
| `iso/config/includes.chroot/etc/casper.conf` | Live user identity (`gateos`). |
| `iso/config/includes.chroot/usr/lib/gateos/ci-markers.sh` | Emits the six boot markers to the serial console. |
| `iso/preflight.sh` | The static gate in front of every build. |

## The boot proof

`scripts/qemu-boot-test.sh` boots the ISO with no display, captures the serial console,
and asserts six markers in order. Each missing marker has its own exit code, so a CI
failure names the stage that broke without anyone opening a log.

| Marker | Meaning | Exit code when missing |
|---|---|---|
| `GATEOS-BOOT: kernel` | the kernel booted and the marker service ran | 10 |
| `GATEOS-BOOT: live-fs` | casper mounted the squashfs root | 11 |
| `GATEOS-BOOT: systemd` | systemd is PID 1 | 12 |
| `GATEOS-BOOT: session` | a Wayland or X11 compositor socket exists | 13 |
| `GATEOS-BOOT: gateos-api` | `gateos-api.service` became active | 14 |
| `GATEOS-CI-OK` | every stage above succeeded | 15 |
| screen content | after the markers, a screendump must be at least 20% lit (`scripts/ci/screen_stats.py`); a black desktop fails | 16 |

Other codes: `2` usage or missing prerequisite, `3` QEMU would not start, `30` kernel
panic, `31` live medium not found, `32` systemd emergency mode, `33` bootloader failure.

GitHub hosted runners have no nested virtualisation, so the guest runs under TCG and a
full Plasma boot takes 10-25 minutes. The harness scales its deadline accordingly
(`1800 s` under TCG, `600 s` with KVM).

## The CI pipeline

`.github/workflows/build-iso.yml` has these stages (a fourth, the install proof, is described under [Install proof](#install-proof)):

1. **preflight** — `iso/preflight.sh`, `bash -n`, `shellcheck -S error`. Roughly 30 seconds, and it gates everything else so a broken config never starts a two-hour runner.
2. **build** — frees runner disk space, installs the toolchain, builds on `/mnt`, verifies the checksum, enforces the squashfs budget, uploads the ISO with `compression-level: 0`.
3. **boot-test** — a BIOS job and a UEFI job (both gate the run), each downloading the ISO artifact and running the harness, uploading the serial log, the summary and a screenshot.

Trigger it manually from the Actions tab (`workflow_dispatch`) with `check_only`,
`dry_run`, `with_firmware` and `squashfs_budget_gib` inputs.

### UEFI

Ubuntu's live-build 3.0 fork has no `lb_binary_grub-efi` stage, so its own `iso-hybrid` output is BIOS-only. `iso/mkiso-hybrid.sh` therefore re-masters the finished `binary/` tree with xorriso and a standalone GRUB (`grub-mkstandalone`), adding a second El Torito entry and `EFI/BOOT/BOOTX64.EFI`. `iso/build.sh` calls it after `lb build`.

```bash
bash iso/mkiso-hybrid.sh --binary DIR --output FILE [--volume LABEL]
```

It needs `grub-mkstandalone` (grub-common), `grub-efi-amd64-bin`, `mtools`, `dosfstools`, `xorriso` and `isolinux` (for `isohdpfx.bin`). It refuses to finish unless xorriso reports both a BIOS and a UEFI entry, and it requires `casper/` and `isolinux/` in the input tree. Exit codes: `2` usage, `4` missing tool, `5` bad input tree, `6` GRUB build failed, `7` EFI image failed, `8` xorriso failed. Use `--no-uefi` on `iso/build.sh` to publish the BIOS-only image.

Evidence: CI runs 46300700094 and [46437480171](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46437480171/jobs) passed the unattended boot proof for both BIOS and UEFI. Secure Boot is **not** supported: the GRUB binary is unsigned.

### Install proof

A second job, **Install proof** (BIOS and UEFI matrix, `needs: build`), runs `scripts/ci/run-install-test.sh <iso> [bios|uefi|both]`, which calls `scripts/qemu-install-test.sh`. The harness boots the ISO's kernel and initrd directly with `gateos.autoinstall=1`, lets `/usr/lib/gateos/auto-install.sh` install onto a blank virtual disk, then boots that disk alone and checks for `GATEOS-INSTALLED-OK`. The full description, serial markers and exit codes `40` to `56` are in [INSTALL-TEST.md](INSTALL-TEST.md).

Status: **passing.** CI run [46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs) (commit `9210068`) passed on BIOS (471 s) and UEFI (503 s) under TCG: the six install markers (`start` to `done`), then the installed disk booted alone and reached `GATEOS-BOOT: systemd`, `GATEOS-BOOT: gateos-api` and `GATEOS-INSTALLED-OK`. Run [46515608649](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46515608649/jobs) (commit `7daa4d8`) passed again. The proof uses the scripted installer `auto-install.sh` (gated by `gateos.autoinstall=1`). It does not exercise the Calamares GUI, whose configuration under `iso/config/includes.chroot/etc/calamares/` has never been run.

### Signing

No automated signing job exists. Creating a release key and provisioning
`GATEOS_GPG_PRIVATE_KEY` is a human decision; the placeholder job in the workflow is
commented out until the release gate in [ROADMAP](ROADMAP.md) is approved. Until then the
only published artifacts are unsigned CI artifacts, and `docs/INSTALL.md` says so.

## Reproducibility

Byte-for-byte reproducibility is not claimed: `mksquashfs` and `xorriso` embed timestamps.
What the build does provide is **manifest reproducibility** — `*.iso.packages` records
every package and version in the image, and is uploaded with every build. Archive
snapshot pinning (`snapshot.ubuntu.com`) is tracked as a follow-up; until it lands, two
builds a week apart will differ because the Ubuntu archive moved underneath them.

## Retired path

`scripts/build-iso.sh` repacks the 6 GiB Ubuntu desktop ISO. ADR-0002 retired it because
it inherits GNOME's live session, brands by `sed`, and ships no installer. It is still in
the tree as a reference and may be removed once the live-build path has produced a signed
release.
