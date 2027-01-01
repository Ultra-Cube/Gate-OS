---
name: qemu-and-openqa-testing
description: QEMU/KVM with OVMF (UEFI) and BIOS, serial-console assertions, QMP screenshots, openQA-style needles for UI assertions.
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

# qemu-and-openqa-testing

Run inside the isolated env (KVM if available, else TCG — record which).

## Boot matrix

- UEFI: `-bios OVMF_CODE.fd` (or `-drive if=pflash`); BIOS: default SeaBIOS.
- Serial console: `-serial file:console.log` (or unix socket) → assert boot milestones by log needles.
- Display: `-display none` + QMP `screendump` for screenshots; or VNC for manual checks.

## Assertions

- Serial needles: target runlevel reached, `gateos-manager` started, session type.
- UI needles (openQA-style): wait-for-text / wait-for-screen-needle per environment; treat needles as tunable, version them with the ISO.
- Installer test: automate Calamares via its CLI/config where possible; fall back to screenshot needles + manual checkpoint.

## Pitfalls

- Timing differs TCG vs KVM — set generous timeouts, assert on content not elapsed time.
- Keep VM snapshots per phase for fast re-tests; never snapshot with secrets inside.
