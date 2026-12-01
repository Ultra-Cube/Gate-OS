# Installing and trying Gate-OS

## Status: pre-alpha, no release

**No Gate-OS release exists.** There is no signed ISO, no published download page, and no `SHA256SUMS` file signed by a project key. The only ISO available is the unsigned CI artifact described below.

What has been shown (CI run [46511309433](https://api.github.com/repos/Ultra-Cube/Gate-OS/actions/runs/46511309433/jobs), commit `9210068`; the first boot proof was run 46300700094):

- The ISO builds from the `iso/` live-build tree. The Gate Menu plasmoid is packaged into the image. Size was last recorded at about 1.8 GiB for `gate-os-0.0.6+ci.19-amd64.iso` (run 46437480171), inside the 3.0 GiB budget; not re-recorded for run 46511309433.
- It boots unattended in QEMU on BIOS and on UEFI, and reaches `GATEOS-CI-OK` after five earlier serial markers (BIOS 83 s, UEFI 88 s).
- The scripted installer installs it to a blank virtual disk, and the installed disk boots alone to `GATEOS-INSTALLED-OK` on BIOS (471 s) and UEFI (503 s), both under TCG ([INSTALL-TEST.md](INSTALL-TEST.md)).

What has **not** been shown:

- Installation through the Calamares GUI. The scripted proof uses `auto-install.sh`, which is gated by `gateos.autoinstall=1` and does not run Calamares. The Calamares configuration and post-install hook have never been run. Treat the live session as the only supported way to use the image; do not install it to a disk you care about.
- Boot on real hardware.
- Secure Boot (not supported).
- The Gate Menu in the live session. It is packaged into the ISO, but whether it renders or loads in plasmashell is unverified.
- A signed image, an ISO SBOM, or a hardware compatibility matrix.

Treat the image as a test build for virtual machines and for disposable USB sticks.

## Getting the ISO

1. Open the repository's Actions tab, workflow **build-iso**, and choose a green run on the branch you want. Run conclusions are readable without an account; downloading an artifact needs a GitHub login.
2. Download the artifact. It is a ZIP wrapper (stored without compression) that contains `gate-os-<version>-amd64.iso` and a matching `.sha256` file.
3. To build it yourself, follow [BUILDING.md](BUILDING.md). Builds need a Linux host with root, or a GitHub-hosted `ubuntu-24.04` runner.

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

Back to [README](../README.md).
