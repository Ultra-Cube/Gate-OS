---
description: Compare a Gate-OS build against design tokens/mockups and report conformance.
agent: visual-qa-engineer
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

Run `visual-regression-and-tokens` comparison for the named state/build:

- Capture current screenshots for the target states (env × theme × direction).
- Perceptual-diff against baselines; report threshold used and its config location.
- Token conformance: flag rendered values bypassing design tokens.
- Output: pass/fail per state + diff artifacts + accessibility smoke result.
