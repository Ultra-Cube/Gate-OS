---
name: qemu-input-injection-and-screenshots
description: "Drive QEMU Gate-OS ISO tests with injected touch/keyboard/gamepad input and capture screenshot matrices for menu verification."
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

## Procedure

Extend `scripts/qemu-boot-test.sh` patterns: use QEMU `-device` additions (usb-tablet, virtio-keyboard, gamepad) or monitor `sendkey`/QMP input events to inject taps, swipes, D-pad, and keyboard navigation. Capture framebuffer screendumps (`screendump` HMP / QMP) at scripted steps into `docs/qa/screens/`. Generate the full matrix by script (7 envs × light/dark × LTR/RTL × resolutions × states) and commit the generator, not just outputs. Keep probes non-gating like `gateos-gate-menu-probe.sh`.

## Pitfalls

Flaky timing without serial-marker synchronization, screenshots of a black desktop counted as pass (the CI already fails on black desktop — keep that), unbounded waits.

## Verification

Screenshots exist per matrix cell or the cell is honestly marked untested; checklist in `docs/qa/menu-verification.md`.
