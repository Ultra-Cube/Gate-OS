---
name: web-simulator-recreate
description: Use craft-anything-cli rebuild for web targets (the Gate-OS "Live" OS-simulator page) — request wording, rounds, approvals, project folder, safe dependency installs.
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

# web-simulator-recreate

For recreating web targets like the Gate-OS "Live" simulator page.

## Procedure

1. Register target: Class A → may read source; Class C → `--clean-room` only.
2. Run `craft-anything-cli rebuild <url-or-"-"> "<request>"` in the isolated env with `--project-folder <scratch>`.
   - Write the request as a spec: layout regions, interactions, states — not "copy site X".
3. Review generated output like any PR: license/attribution check, no copied assets/text, no secrets.
4. Re-implement into the Gate-OS site repo through normal PRs — never paste generated output unreviewed.
5. Verify with visual-regression baselines (`visual-regression-and-tokens`).

## Safety

- Dependency installs run code: `--ignore-scripts` for npm where possible; never "always allow" package managers outside the sandbox.
- `--rounds` capped (default 5); escalate with diagnosis instead of looping.
