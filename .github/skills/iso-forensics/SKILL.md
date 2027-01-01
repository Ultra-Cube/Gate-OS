---
name: iso-forensics
description: Unpack ISO/squashfs, inspect boot chain, initramfs, package manifests, systemd units, installer config; diff two images; output size/package budgets.
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

# iso-forensics

Class A reference ISOs or our own builds (Class B). Read-only extraction in the isolated env.

## Procedure

1. `xorriso -osirrox on -indev <iso> -extract / <dir>` or `isoinfo -i <iso> -R -l` for listing.
2. Boot chain: ESP contents, GRUB/isolinux configs, kernel+initramfs versions.
3. `unsquashfs -ll` / extract `filesystem.squashfs`; diff package manifests (`*.list`, dpkg status).
4. Installer: Calamares/Subiquity config tree, branding, partitioning defaults, post-install hooks.
5. systemd units: enabled services, session type (Wayland/X11), autostart.
6. Output `docs/re/findings/iso-<name>.md`: layout, package set summary, size budget table, and a diff vs the Gate-OS build if applicable.

## Pitfalls

- Never commit extracted trees or binaries — record SHA256 + path pointers in `docs/re/evidence/`.
- Sizes vary by compression; compare uncompressed package footprints too.
