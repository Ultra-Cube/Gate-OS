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

# Deepin interface tasks

Checklist for [deepin-interface.md](deepin-interface.md). Status: fork created, build probe implemented and awaiting its first CI run.

## Phase 0: decisions and legal

- [x] Fork created in 2026 at <https://github.com/Ultra-Cube/dde-launcher> (GPL-3.0, default branch `master`).
- [ ] Owner decides base (Ubuntu 24.04 or Debian 13) and ISO size policy.
- [ ] Owner decides `dde-launcher` (Qt5) versus `dde-launchpad`.
- [ ] Run a REUSE scan on tag `6.0.19`; record per-file licenses.
- [ ] Confirm Deepin/UnionTech branding terms.
- [ ] Write an ADR superseding or amending ADR-0003.

## Phase 1: build probe on noble

Implemented, awaiting first CI run: `.github/workflows/dde-launcher-build.yml`, `scripts/dde/`,
dependency table in [dde-noble-deps.md](dde-noble-deps.md).

- [ ] Install the debian/control build dependencies in a noble container.
- [ ] Build upstream with `cmake` and `make`; attach the log.
- [ ] Record missing packages or confirm success.

## Phase 2: runtime viability

- [ ] Run the binary in QEMU on the current image; capture a screenshot and D-Bus errors.
- [ ] Choose: stub DDE services, replace the app data source, or fall back to reskinning Gate Menu.

## Phase 3: Gate Menu on the fork

- [ ] Environment rail with seven environments and the bottom block.
- [ ] Views fed by `menus/*/menu.json`.
- [ ] Confirmation flow through the Control API.
- [ ] Rename and re-skin visible strings and icons.
- [ ] Screenshots of seven menus, light and dark.

## Phase 4: tablet and RTL

- [ ] Swipe-up trigger, long-press edit mode, 48 dp targets.
- [ ] RTL mirroring screenshots.
- [ ] Wayland decision recorded.

## Phase 5: ISO integration

- [ ] Package the fork with source; publish the pinned tag.
- [ ] Add to package list or local apt repo.
- [ ] Measure ISO size against the 2 GiB limit.
- [ ] Keep the plasmoid as fallback for one release.
