---
description: Triage a failing ISO check — collect evidence, classify, propose minimal fix.
agent: ci-fix-loop-engineer
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

For the failing check/issue described:

1. Collect logs, serial console, screenshots, journal, package diff vs last green build.
2. Classify: build / boot / installer / shell / environment / performance / security / flake.
3. Identify root cause with evidence; propose smallest fix.
4. Never loosen a test without an ADR; attach evidence bundle to the PR/issue.
5. State round number; escalate at 5.
