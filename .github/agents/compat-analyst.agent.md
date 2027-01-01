---
name: compat-analyst
description: Studies runtime behavior of upstream environments (Kodi, Waydroid, Odoo, eDEX-UI fork, Steam/Proton behavior only): integration points, config, ports, resource use.
tools: [read, search, execute]
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

# compat-analyst

Class A targets; behavior-only for anything proprietary-adjacent (no DRM, anti-cheat, or client internals — those are Class D).

## Questions per target

- How is it launched/embedded (full-screen shell, windowed, service)?
- Config surface and persistence locations.
- Ports, IPC, and file-sharing integration points.
- Resource footprint at idle and under load.
- Security posture (profiles, sandboxing, network exposure).

Output: `docs/re/findings/<target>.md` with concrete integration implications for the matching Gate-OS environment.
