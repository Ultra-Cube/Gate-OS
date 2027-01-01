---
description: Forensic study of a reference Linux ISO (Class A) — boot chain, packages, installer, budgets.
agent: image-forensics-analyst
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

Run the `iso-forensics` skill on the named ISO:

- Verify target is Class A in the register (open-source distro ISO).
- Extract read-only in the isolated env; inspect ESP, GRUB/isolinux, initramfs, squashfs package set, systemd units, Calamares/Subiquity config.
- Produce `docs/re/findings/iso-<name>.md` with layout, package summary, size budget, and implications for Gate-OS I0–I9.
- Hashes/pointers only in evidence; no binaries in git.
