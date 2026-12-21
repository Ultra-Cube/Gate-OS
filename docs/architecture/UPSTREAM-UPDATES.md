<!--
╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║   ██████╗  █████╗ ████████╗███████╗     ██████╗ ███████╗                 ║
║  ██╔════╝ ██╔══██╗╚══██╔══╝██╔════╝    ██╔═══██╗██╔════╝                 ║
║  ██║  ███╗███████║   ██║   █████╗      ██║   ██║███████╗                 ║
║  ██║   ██║██╔══██║   ██║   ██╔══╝      ██║   ██║╚════██║                 ║
║  ╚██████╔╝██║  ██║   ██║   ███████╗    ╚██████╔╝███████║                 ║
║   ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝     ╚═════╝ ╚══════╝                 ║
║                                                                          ║
║ Project   : Gate OS — Modular Operating System                           ║
║ Developer : Ultra Cube Tech — ucubetech.com                              ║
║ Team      : Ultra Zone Team — ultra-zone.ucubetech.com                   ║
║ GitHub Org: github.com/Ultra-Cube                                        ║
║ Repository: github.com/Ultra-Cube/Gate-OS                                ║
║ Copyright : (c) Ultra Cube Tech — All rights reserved                    ║
║ [UCUBETECH-COPYRIGHT]                                                    ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝
-->

# Upstream update pipeline (PROMPT-1 §5.5)

**Status:** designed; automation is staged, not yet running in CI.

## Principles

- Upstream programs are installed only from official channels (apt, official
  Flatpak, pinned OCI digest) and **never modified** by Gate-OS.
- Every component in a v2 manifest declares `upstream.version_range` (or a
  digest), a `runMode`, `integration.surface`, `backgroundPolicy` and
  `contractTests`.
- Promotion path: **edge → soak → stable**. Rollback = previous digest/package.

## Pipeline stages

1. **Watch** — a bot (renovate-style) opens a PR when an upstream package or
   pinned digest has a newer version inside the declared `version_range`.
2. **Contract test** — CI runs `tests/contracts/*_smoke.py` plus the ISO smoke
   build against the new version. Contract = launch through the supported
   entry point, our owned artifacts (skin/add-on/profile/overlay) still load,
   key flows work.
3. **Edge** — green contract tests promote the pin to `edge`; soak period with
   real-boot checks.
4. **Stable** — after soak, the pin moves to `stable`; ISO builds pick it up.
5. **Security fast-track** — upstream security advisories bypass soak but still
   require contract tests.

## Ownership enforcement

`scripts/check-upstream-ownership.sh` runs in the live-build chroot and fails
the build if any staged Gate-OS file lands on a path owned by an upstream
package outside the Gate-OS-owned prefixes. This is the CI gate for U2.

## Manifest v2 example

See `examples/upstream/everyday.v2.yaml` and `media.v2.yaml` (unsigned drafts
pending maintainer signature and channel audit — marked UNVERIFIED).
