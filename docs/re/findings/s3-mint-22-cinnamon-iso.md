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

# S3 — Reference Linux ISO: Linux Mint 22 "Wilma" Cinnamon 64-bit

- **Target:** `linuxmint-22-cinnamon-64bit.iso` from `mirrors.edge.kernel.org/linuxmint/stable/22/`
- **Class:** A — open source (GPL family). Read/analyze freely; respect copyleft for any reused code.
- **Mode:** deep (static ISO forensics; no boot).
- **Date:** 2026-11-27
- **Confidence:** high — checksum-verified artifact, all facts below measured from the ISO itself.

## Artifact identity

| Property | Value |
| --- | --- |
| File | `linuxmint-22-cinnamon-64bit.iso` |
| Size | 2,907,832,320 bytes (2.71 GiB) |
| SHA256 | `7a04b54830004e945c1eda6ed6ec8c57ff4b249de4b331bd021a849694f29b8f` — **verified against upstream `sha256sum.txt`** |
| Volume ID | `Linux Mint 22 Cinnamon 64-bit` |
| `.disk/info` | `Linux Mint 22 "Wilma" - Release amd64 20240721` |
| Base | Ubuntu 24.04 LTS "Noble" (`/dists/noble` on ISO) |
| Boot record | El Torito, MBR isohybrid, GPT-AAM, AP |

## Boot chain (measured)

- **BIOS:** `isolinux.bin` + `isolinux.cfg → live.cfg` — vesamenu splash, 100 (×0.1 s) timeout, default `live` label; kernel `/casper/vmlinuz` (14.9 MB), initrd `/casper/initrd.lz` (**72.9 MB** — large; includes casper + GPU firmware).
- **UEFI:** `boot/grub/efi.img` (5 MiB El Torito alt-boot, platform 0xEF) → `boot/grub/grub.cfg`.
- **GRUB entries (3 + UEFI extras):**
  1. `Start Linux Mint 22 Cinnamon 64-bit` — `boot=casper username=mint hostname=mint iso-scan/filename=${iso_path} quiet splash --`
  2. compatibility mode — adds `noapic noacpi nosplash irqpoll nomodeset`
  3. `OEM install (for manufacturers)` — adds `oem-config/enable=true only-ubiquity` (live OEM provisioning path)
  4. UEFI-only: `Boot from next volume`, `UEFI Firmware Settings` (`fwsetup`), `Memory test` (`memtest.efi`)
- **casper parameters in use:** `boot=casper`, `iso-scan/filename`, `username=mint`, `hostname=mint` — no `nopersistence`, no `toram`. Persistence is opt-in via boot flags, not default.

## Filesystem (measured)

| Item | Size |
| --- | --- |
| `casper/filesystem.squashfs` | 2,456,621,056 B (2.29 GiB), **xz** compression, 128 KiB blocks, SquashFS 4.0 |
| Uncompressed size (`filesystem.size`) | 7,620,567,040 B (7.09 GiB) |
| Inodes | 503,556 |
| `casper/initrd.lz` | 72,857,728 B |
| `casper/vmlinuz` | 14,964,848 B |
| `pool/` .debs | installer payload (ubiquity etc.) |

Compression choice: **xz** (better ratio, slower mount) — contrast with our builder's `mksquashfs -comp xz -Xbcj` (same family).

## Software stack (from `var/lib/dpkg/status` inside squashfs — 1,992 packages)

| Component | Version | Note |
| --- | --- | --- |
| Base | Ubuntu Noble 24.04 | `linux-image-generic 6.8.0-38.38` |
| Shell | Cinnamon **6.2.7+wilma** | mint-patched GNOME stack |
| Display manager | lightdm 1.30.0 | not GDM/SDDM |
| **Installer** | **Ubiquity 24.04.3+mint12** (`ubiquity-frontend-gtk`) | ⚠️ NOT Calamares |
| OEM path | `oem-config/enable=true only-ubiquity` boot flag | factory-reset provisioning |
| Mint apps | mintwelcome 2.5.9, mintupdate 6.1.5, mintmenu 6.1.8, mintdrivers 1.7.8, mintstick, mintbackup, mintreport | first-run + driver + backup suite |
| Apps | firefox 128 (mint build), thunderbird ESR, libreoffice 24.2, gnome-terminal, xed, xviewer, pix | curated, not vanilla Ubuntu set |
| Meta | mint-meta-cinnamon / mint-meta-core | flavor metapackages |

No Calamares anywhere in the package set — Mint ships Ubiquity (their GTK installer) plus a separate OEM mode.

## Implications for Gate-OS

1. **Size budget reality check:** a polished, complete Cinnamon live+installer ISO lands at **2.7 GiB** with 1,992 packages. This is the floor reference for our I1/I9 size gate — a "complete" Gate-OS ISO under ~3 GiB is competitive; document our budget relative to this number.
2. **Installer decision input:** Mint proves Ubiquity is viable long-term, but our S4 findings + ecosystem momentum favor **Calamares** — keep Calamares plan; note Mint's `only-ubiquity` OEM flag pattern as inspiration for an OEM/factory image variant later.
3. **Boot menu pattern to copy structurally (not text):** 3 entries — normal / compatibility (`nomodeset` etc.) / OEM-install — plus UEFI extras (next-boot, firmware setup, memtest). Our grub.cfg should ship the same trio + memtest; this is a *pattern*, wording is ours.
4. **casper flags:** `username=mint hostname=mint` baked into cmdline → live session auto-login. We should set `username=gateos` similarly; decide hostname policy.
5. **initrd is 73 MB** — casper + firmware blobs; expect our initrd to be similarly sized if we keep casper; live-build's initramfs may differ — measure at I1.
6. **Squashfs xz + 128 KiB blocks** matches our builder flags — compression choice validated; mount-time tradeoff accepted by a shipping distro.
7. **`iso-scan/filename=${iso_path}`** — required for casper to find the ISO when booted from USB written as ISO (dd). Keep this param.
8. **`.disk/` metadata** (`info`, `casper-uuid.txt`, `release_notes_url`, `base_installable`, `archive_trace`) — cheap branding/traceability surface; replicate for Gate-OS.
9. **Pool/.deb layout** — ubiquity installs from `/pool` debs; if we use Calamares this becomes a `packages.chroot`/pacman-style list instead; don't copy pool layout.

## Limitations

- Static forensics only — **no QEMU boot** performed (would take ~90 s+ TCG; deferred to I1 testing of our own ISO; Mint boot not required for decisions).
- Package list is dpkg-status based; recommends/seed selection not fully analyzed (mint-meta packages imply it).
- Cinnamon internals (applets, desklets) not enumerated — would need deeper `unsquashfs` of `/usr/share/cinnamon` — possible follow-up if needed for shell decisions (S10 already covers shell surfaces).
- Only Cinnamon flavor studied; Mint Xfaster/other flavors not compared.

## Evidence pointers

- ISO: `/work/mint-22-cinnamon.iso` in container `gateos-re` (2.9 GB, checksum-verified; **not committed to git** per §7)
- Extracted configs: `/work/iso-x/` (grub.cfg, isolinux, .disk) inside container
- dpkg status: `/work/rootfs/var/lib/dpkg/status` (targeted unsquashfs extract, 2 MB)
- SquashFS params: `unsquashfs -s` output captured in session log
- Upstream checksum: `sha256sum.txt` from linuxmint.org mirror (verified match)
