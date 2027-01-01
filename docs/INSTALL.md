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

# Installing and trying Gate-OS

## Status: v2.0.0-alpha.2 developer pre-release

**[Download Gate-OS v2.0.0-alpha.2](https://github.com/Ultra-Cube/Gate-OS/releases/tag/v2.0.0-alpha.2)** — `gate-os-2.0.0-alpha.2-amd64.iso`, about 1.8 GiB. All releases: [Releases page](https://github.com/Ultra-Cube/Gate-OS/releases).

> **Do not use alpha.1 in a virtual machine without a GPU:** it shows a black screen after boot. alpha.2 fixes this.

This is a pre-release for developers who want to try Gate-OS and work on it. It is not for daily use. CI published it only after the image passed these checks under QEMU:

- Unattended boot on **BIOS and UEFI**: kernel, live filesystem, systemd, a Plasma Wayland session, and the Gate-OS control API (`gateos-api`).
- **Install to disk** on BIOS and UEFI with the scripted installer, followed by a boot of the installed disk on its own with `gateos-api` running ([INSTALL-TEST.md](INSTALL-TEST.md)).
- The **Gate Menu** plasmoid is in the panel with seven environment menus and no QML errors ([GATE-MENU-EVIDENCE.md](GATE-MENU-EVIDENCE.md)).
- The seven environment manifests are **signed**, and the image enforces their signatures.

Known limits of this pre-release:

- **Not GPG-signed.** No release key exists yet. `SHA256SUMS` detects a damaged download but does not prove who built the image.
- **Secure Boot is not supported** (the GRUB binary is unsigned). Disable it in the firmware settings.
- The **graphical Calamares installer** ("Install Gate-OS" on the desktop) has never run end to end. It is the path we most need reports on. Use a VM or a disk you can wipe.
- Only QEMU/OVMF has been tested. **Real hardware is untested**, and NVIDIA's proprietary driver is not included.
- The environment container images are placeholders. Switching environments applies the profile and services, but no real workload yet.

## Getting the ISO

1. **Release (recommended):** download `gate-os-2.0.0-alpha.2-amd64.iso` and `SHA256SUMS` from the [release page](https://github.com/Ultra-Cube/Gate-OS/releases/tag/v2.0.0-alpha.2). The page also has the SPDX SBOM (`*.spdx.json`) and the package list (`*.packages`).
2. **Latest development build:** open the Actions tab, workflow **Build Gate-OS ISO**, choose a green run and download the `gate-os-iso-*` artifact. Downloading an artifact needs a GitHub login.
3. **Build it yourself:** follow [BUILDING.md](BUILDING.md). This needs a Linux host with root or a GitHub-hosted `ubuntu-24.04` runner.

## Verify the checksum

The `.sha256` file is produced by the same build that produced the ISO, so it detects a damaged download. It does not prove who built the image, because no signature exists.

Linux or macOS:

```bash
sha256sum -c gate-os-*-amd64.iso.sha256
```

Windows PowerShell:

```powershell
Get-FileHash .\gate-os-<version>-amd64.iso -Algorithm SHA256
# Compare the Hash value with the text inside the .sha256 file.
```

Do not boot an image whose hash does not match.

## Try it in a virtual machine (recommended)

Give the VM at least 4 GiB of RAM and 2 CPU cores. A full Plasma boot is slow without hardware virtualization.

### QEMU, BIOS

```bash
qemu-system-x86_64 -m 4096 -smp 2 -enable-kvm \
  -cdrom gate-os-<version>-amd64.iso -boot d
```

Remove `-enable-kvm` if your host has no KVM; expect a much slower boot.

### QEMU, UEFI

Install `ovmf` first. The firmware path differs by distribution; on Ubuntu it is under `/usr/share/OVMF/`.

```bash
qemu-system-x86_64 -m 4096 -smp 2 -enable-kvm \
  -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd \
  -cdrom gate-os-<version>-amd64.iso -boot d
```

### Unattended boot check

`scripts/qemu-boot-test.sh` boots the ISO without a display and asserts six serial markers in order. See [BUILDING.md](BUILDING.md) for the marker list and exit codes.

### VirtualBox

1. New machine, type Linux, version Ubuntu (64-bit).
2. 4096 MB RAM or more, 2 CPUs.
3. Create a disk of 20 GB or more if you want persistent files (the live session does not need one).
4. In Settings, System, tick **Enable EFI** to test UEFI, or leave it off for BIOS.
5. In Storage, attach the ISO to the optical drive and start the machine.

## Write it to a USB stick

Everything on the target stick is erased. Identify the device first and never assume `/dev/sdX`.

### Linux: dd

```bash
lsblk -o NAME,SIZE,MODEL,TRAN
sudo dd if=gate-os-<version>-amd64.iso of=/dev/<your-usb-device> bs=4M status=progress conv=fsync
sync
```

The device is the whole disk (for example `/dev/sdb`), not a partition (`/dev/sdb1`).

### Windows: Rufus

1. Select the ISO and the USB device.
2. Choose **DD Image mode** when Rufus offers a choice. The ISO is a hybrid image.
3. Start and wait for completion.

### Any OS: balenaEtcher

1. Flash from file, select the ISO.
2. Select the target drive and flash.

## Boot modes

| Mode | Status |
|---|---|
| BIOS (legacy) | Boots in QEMU in CI. Not tried on real hardware. |
| UEFI | Boots in QEMU with OVMF in CI. Not tried on real hardware. |
| UEFI with Secure Boot | **Not supported.** The GRUB binary on the ISO is unsigned, so firmware with Secure Boot enabled will refuse it. Turn Secure Boot off in firmware setup to test, and turn it back on afterward. |

## Drivers and firmware

The default image does not include `linux-firmware`, which keeps it inside the 3.0 GiB size budget. Wi-Fi and some GPUs may therefore not work. Build with `--with-firmware` (see [BUILDING.md](BUILDING.md)) for broader hardware, at the cost of a larger image. Proprietary NVIDIA drivers are not redistributed.

## Troubleshooting

Collect before opening an issue: boot mode (BIOS or UEFI), VM or hardware model, GPU, the ISO file name and its SHA-256, and the serial log if you have one. Do not paste tokens or private logs. Unsupported hardware belongs in a hardware matrix entry, not in a claim of general compatibility.

| Symptom | Likely cause |
|---|---|
| Boots to a blank screen under QEMU | No KVM; wait several minutes, or add a serial console and read it. |
| UEFI firmware refuses to start the image | Secure Boot is on. See the table above. |
| `Unable to find a medium containing a live file system` | USB written in the wrong mode, or a damaged write. Re-flash in DD mode and verify the hash. |

Back to the [README](https://github.com/Ultra-Cube/Gate-OS/blob/main/README.md).
