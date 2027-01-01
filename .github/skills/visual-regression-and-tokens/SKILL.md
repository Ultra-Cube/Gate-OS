---
name: visual-regression-and-tokens
description: Screenshot baselines, perceptual diff thresholds (tunable, recorded), and token conformance checks for Gate-OS UI.
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

# visual-regression-and-tokens

## Baselines

- One baseline per state: environment × {light,dark} × {RTL,LTR} (see Gate Menu matrix M14).
- Baselines generated on the reference VM spec; record GPU/driver/scale in baseline metadata.

## Diffing

- Perceptual diff (e.g. pixelmatch/imagediff); threshold is a **tunable target** — store chosen value + rationale in test config, never silently loosen.
- On failure: attach baseline, current, diff heatmap to the issue.

## Token conformance

- Extract rendered colors/spacing/fonts from screenshots where feasible; assert they map to declared design tokens.
- Flag one-off values that bypass tokens.

## Accessibility

- Contrast checks per theme; keyboard/gamepad/touch traversal smoke per `visual-qa-engineer`.
