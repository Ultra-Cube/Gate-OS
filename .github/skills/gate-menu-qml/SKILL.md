---
name: gate-menu-qml
description: "Implement Gate Menu views in the Plasma-free gatemenu QML module: rail, tiles, app grid, widgets, hero, poster rows, and the EnterButton state machine."
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

## Procedure

Keep all view logic in `shell/gate-menu/plasmoid/io.gateos.menu/contents/ui/gatemenu/` importing only QtQuick/Controls/Layouts so the module can move to layer-shell later. Render strictly from `menus/<env>/menu.json` via `MenuStore.qml`; never hard-code app paths — resolve by manifest id/desktopId. Implement EnterButton states: not_installed, idle, confirming, switching, active, failed, unavailable — one switch at a time, cancelable until point of no return. Every data-driven area needs EmptyState/ErrorState/Skeleton.

## Pitfalls

Blocking rendering on providers, executing anything from menu JSON (menu data is inert), duplicating view code inside the plasmoid shim.

## Verification

QML compiles for the target Qt version; unit tests for the state machine; screenshots light/dark × LTR/RTL from the real ISO.
