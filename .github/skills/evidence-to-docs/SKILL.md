---
name: evidence-to-docs
description: Turn evidence records into findings docs, ADRs, and README/doc updates with confidence labels.
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

# evidence-to-docs

## Findings doc template (`docs/re/findings/<target>.md`)

- Classification + register row link
- Mode used (clean-room/deep) and why
- Method (tools run, commands)
- Evidence pointers (hashes, paths — no large binaries)
- Confidence: high/medium/low + what would raise it
- Limitations and unverified claims
- **Implications for Gate-OS**: concrete decisions, tokens, config, tests

## Rules

- Every claim labeled: measured / observed / inferred / assumption.
- No doc statement without evidence or a "target/assumption" tag.
- ADRs for decisions (builder choice, base distro, shell tech); findings for observations.
- Redact secrets before committing; evidence dir holds pointers, not payloads.
