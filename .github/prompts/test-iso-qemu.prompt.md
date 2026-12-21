---
name: test-iso-qemu
description: "Boot-test a Gate-OS ISO in QEMU/OVMF and capture reproducible evidence for live, install, reboot, and switching flows."
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

Use the `qemu-boot-testing` skill. Run BIOS and UEFI with bounded timeouts, retain serial/QMP/screenshot artifacts, test the acceptance path, and report failures without converting targets into claims.
