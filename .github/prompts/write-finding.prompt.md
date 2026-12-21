---
description: Write a findings doc from collected evidence with confidence labels and Gate-OS implications.
agent: re-lead
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

Use the `evidence-to-docs` skill to produce `docs/re/findings/<target>.md`:

- Register row, mode, method, evidence pointers (hashes/paths).
- Confidence + limitations; every claim labeled measured/observed/inferred/assumption.
- Concrete implications: decisions, tokens, config, tests for Gate-OS.
- Redact secrets; no binaries in git.
