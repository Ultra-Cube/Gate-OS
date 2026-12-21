---
name: deep-inspect-owned-artifacts
description: Safe Deep-mode procedure for Class A/B targets only — source reading, binary inspection of our own builds, runtime baselines.
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

# deep-inspect-owned-artifacts

## Preconditions

- Target classified A or B in `docs/re/TARGET-REGISTER.md`. Deep mode on anything else is prohibited.
- Isolation container active; no secrets mounted.

## Procedure

1. Record mode=deep, target class, and reason in the register before running.
2. Prefer source/docs for Class A; reserve Ghidra/binary tooling for our own artifacts (Class B) or firmware-style targets.
3. Capture outputs as evidence records (hash + pointer, not binaries).
4. Write findings with confidence + limitations; flag anything unverifiable.

## Pitfalls

- Deep mode reads more than a visitor can see — do not let findings leak proprietary internals into shipped assets.
- Installing a target's dependencies runs code: sandbox it, `--ignore-scripts` for npm where possible.
