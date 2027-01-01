---
name: upstream-adapter-pattern
description: "Write Gate-OS adapters and launch wrappers for upstream programs under the upstream-untouched rules (manifest v2, integration surfaces, contract tests)."
---
<!--
[UCUBETECH-COPYRIGHT] Gate OS · Ultra Cube Tech · ucubetech.com · github.com/Ultra-Cube/Gate-OS
-->

## Procedure

Follow §5 U1–U7: install only from official channels pinned by digest where possible; own only Gate-OS artifacts (manifest, adapter/launcher, .desktop overrides in user paths, XDG overlays, upstream-supported extensions, menu JSON); prefer integration surfaces in order CLI/URL → documented API → config/plugin dirs → .desktop/systemd drop-ins → isolated patch series with ADR (default: no patch); declare runMode (shell-host/service/on-demand/session); run components in per-env systemd slices with documented keep|freeze|stop policy; keep per-env XDG state; declare upstream.version_range and contract tests.

## Pitfalls

Writing into upstream-owned paths (CI must fail), freezing services that corrupt state, assuming undocumented APIs, bundling placeholder images as real.

## Verification

Ownership scan passes (`dpkg -S`/Flatpak); contract tests green on pinned and new upstream versions; update pipeline produces edge→stable PRs.
