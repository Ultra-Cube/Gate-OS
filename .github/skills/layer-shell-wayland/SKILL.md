---
name: layer-shell-wayland
description: "Use when building or evaluating standalone Wayland layer-shell surfaces for Gate Shell (menu overlay, taskbar, dock, notifications) on KWin."
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

## Procedure

Prototype a Qt6/QML client using `layer-shell-qt` (or the Plasma-free gatemenu module behind a thin shim) anchored as an overlay layer for the Gate Menu; keep plasmoid path as fallback. Handle anchoring, exclusive zones, keyboard focus, and dismissal explicitly — these are hand-written unlike plasmoid representations. Reuse Plasma's StatusNotifier tray, XDG portals, and input methods rather than reimplementing.

## Pitfalls

Assuming layer-shell availability on non-KWin compositors, leaking surfaces on crash, fighting plasmashell for the same screen edges.

## Verification

Surface maps/unmaps cleanly in QEMU; focus and dismissal tested; no regressions to the plasmoid path; screenshots captured.
