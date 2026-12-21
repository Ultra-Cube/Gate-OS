---
name: iso-build-test-fix-loop
description: The continuous loop — build → boot test → collect evidence → classify failure → fix → re-test, with caps and escalation.
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

# iso-build-test-fix-loop

Maps Craft Anything's Study→Build→Check→Ready onto Gate-OS ISO phases I0–I9.

## Loop

1. **Build** ISO from clean checkout (live-build or equivalent); log + checksum artifact.
2. **Check** automated suite: QEMU boot BIOS+UEFI, installer run, first reboot → desktop, sidebar visible, `gateos-manager` active, env switch + rollback, resource snapshot, screenshots vs tokens, accessibility smoke, security checks (AppArmor, WS auth), license/SBOM.
3. **Triage**: collect logs/screenshots/journal/package diff; classify failure.
4. **Fix** smallest change; PR with evidence bundle (what failed, why, proof fixed).
5. **Re-run** failing check then full suite. Max 5 rounds → escalate with root-cause note.
6. **Improve** after green: record metrics in `docs/benchmarks/`, open improvement issues.

## Gates

- Never start phase I(n+1) until I(n) gate is green.
- Each green phase publishes `v2.0.0-alpha.N` pre-release: ISO + SHA256SUMS + signature + release notes with *measured* results.
- Nightly edge builds; failures auto-open issues with evidence bundles.
