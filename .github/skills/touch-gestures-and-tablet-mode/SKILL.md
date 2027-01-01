---
name: touch-gestures-and-tablet-mode
description: "Implement tablet-first input for Gate Shell: gestures, tablet-mode detection, auto-rotation, on-screen keyboard, and 10-foot controller navigation."
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

## Procedure

Swipe up from bottom edge opens the menu; left/right edge swipe (mirrored in RTL) reveals rail; long-press enters edit mode; pull-down on the grid focuses search; two-finger swipe down opens notifications. Detect tablet mode via libinput tablet-mode switch / convertible hinge events with a manual toggle; auto-rotation via iio-sensor-proxy; show on-screen keyboard on text-field focus; apply fractional scaling/HiDPI and 10-foot ×1.5 scale in controller mode. Enforce ≥48 dp touch targets and visible focus rings; disable motion under reduced-motion.

## Pitfalls

Hover-only affordances, gesture conflicts with Plasma/KWin edge actions, keyboard appearing on non-text focus, polling sensors when idle.

## Verification

QEMU input-injection tests (touch/gamepad) where feasible; manual checklist on real tablet/2-in-1 and gamepad honestly marked tested/not-tested.
