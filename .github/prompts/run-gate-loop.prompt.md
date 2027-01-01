---
description: Run one iteration of the ISO build→test→fix gate loop for a given phase.
agent: ci-fix-loop-engineer
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

Execute `iso-build-test-fix-loop` for phase <I#>:

1. Build ISO from clean checkout; record artifact + SHA256 + log.
2. Run QEMU checks (BIOS+UEFI boot, installer, first-boot desktop, env switch, screenshots, security checks).
3. Triage failures with evidence bundle; classify.
4. Apply smallest fix or open issue; re-run checks.
5. Report pass/fail per gate; if green, record metrics and tag pre-release `v2.0.0-alpha.N`.

Caps: 5 rounds per issue, escalate with root-cause note.
