---
name: clean-room-ui-study
description: Capture visible UI at multiple widths, measure spacing/colors/fonts, and produce tokens and specs without copying assets or text.
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

# clean-room-ui-study

For Class A/C UI targets feeding Gate-OS design (incl. Gate Menu, `docs/ui-ux/gate-menu.md`).

## Procedure

1. Register target (Class C → clean-room; Class A → may read source for tokens).
2. Capture at desktop/tablet/narrow widths, light+dark if offered.
3. Measure: spacing scale, color usage, type scale, corner radii, elevation, motion durations/curves.
4. Record interaction patterns: navigation model, taskbar/dock behavior, focus order, empty states.
5. Emit `docs/re/findings/<target>-ui.md`: measured values → proposed Gate-OS tokens (our names, our values rounded to our scale), component spec, evidence pointers, confidence.

## Rules

- Never ship screenshots or copied text in the repo — evidence dir holds hashes/pointers only.
- "In the spirit of" is allowed; pixel-identical imitation of proprietary UI is not.
