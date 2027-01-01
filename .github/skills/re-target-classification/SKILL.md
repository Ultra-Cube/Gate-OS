---
name: re-target-classification
description: The A/B/C/D target rules, how to read EULAs/licenses, and how to log decisions in TARGET-REGISTER.md.
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

# re-target-classification

## Classes

| Class | Treatment |
| --- | --- |
| A — open source | Read source/docs; CA for runtime/visual baselines; respect license. |
| B — ours | Deep mode allowed. |
| C — closed, publicly viewable | Clean room only; no source/asset/text copying; recreate originally. |
| D — prohibited | Do not analyze. No circumvention, no shipping. |

## Procedure

1. Candidate target → check license/EULA text (repo LICENSE, site terms).
2. If ambiguous, treat as C; if EULA forbids analysis, treat as D.
3. Append row to `docs/re/TARGET-REGISTER.md`: id, class, license evidence link, mode allowed, approver (re-lead).
4. re-lead vetoes D-class work before any tool runs.

## Pitfalls

- "Publicly viewable" ≠ "free to copy" — Class C still forbids asset/text reuse.
- Game clients, DRM modules, anti-cheat, activation checks are always D.
