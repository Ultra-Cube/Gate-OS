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

# ADR-0002: I0 Base Stack — live-build, KDE Plasma Shell, Calamares

- **Status:** Proposed — pending CHECKPOINT (I0 gate review)
- **Date:** 2026-11-27
- **Owners:** Orchestrator, image-forensics-analyst, linux-systems-engineer, desktop-ui-engineer
- **Phase gate:** I0 — requires findings S3, S4, S10 (all complete, see `docs/re/findings/`)

## Context

Phase I0 must fix the base decisions before any ISO work: how the image is built,
which shell hosts the seven Gate environments, which installer ships, and the
kernel/session defaults. Evidence now exists:

- **S3 (Mint 22 Cinnamon forensics):** a polished complete ISO = 2.7 GiB, 1,992
  packages, casper boot chain, Ubiquity installer, xz squashfs, 3-entry boot menu.
- **S4 (Calamares branding):** branding belongs in a standalone package; module
  sequence and post-install hooks are well understood across distros.
- **S9 (v1 builder audit):** current `scripts/build-iso.sh` repacks the 6 GiB
  Ubuntu *desktop* ISO — inherits GNOME live session, `sed` branding, shallow
  QEMU check, no installer, no environment switching.
- **S10 (shell surfaces):** KDE Plasma offers Look-and-Feel packages + plasmoids
  without forking — the only mainstream shell that maps cleanly onto seven
  per-environment sidebars.

ADR-0001 already fixed: Ubuntu 24.04 LTS Noble base, amd64-first, Wayland target,
Calamares as candidate, heavy environments out of base image.

## Decision

1. **Build system: `live-build` (debimage/live ISO), not the v1 repack script.**
   - Retire `build-iso.sh`'s extract-and-repack approach for v2; keep it as a
     fallback reference only.
   - Rationale: purpose-built package lists (size budget), proper branding
     packages, reproducible configs in git, no 6 GiB upstream desktop download
     in CI, native Calamares integration path.
   - Base remains Ubuntu 24.04 LTS Noble (per ADR-0001); kernel flavor:
     `linux-image-generic` (6.8 HWE-track) — matches Mint 22's measured choice.
2. **Shell: KDE Plasma (Wayland session default).**
   - Gate Menu / environment sidebar implemented as Plasma **Look-and-Feel
     package + plasmoid(s)** — no Plasma fork.
   - `menu.json` remains the single source of truth consumed by both the real
     shell and the web "Live" simulator (M13 requirement).
   - X11 session kept as fallback option in the image for hardware that needs it.
3. **Installer: Calamares**, configured per S4 module sequence
   (welcome → locale → keyboard → partition → users → summary → install →
   finished + `gateos-post-install` shell hook). OEM/factory variant deferred
   (Mint's `oem-config` pattern noted as future option).
4. **Boot chain:** keep the casper-style 3-entry pattern measured in S3 —
   normal / compatibility (`nomodeset` etc.) / memory-test + UEFI extras
   (next-boot, firmware setup). Wording is ours.
5. **Size budget:** target ≤ 3.0 GiB installed-image squashfs for I1 (live
   session only, no environments baked); environments arrive as signed,
   digest-pinned opt-in packs (ADR-0001 §5). Mint's 2.7 GiB total ISO is the
   reference floor.

## Options considered

- **Keep repack script, swap base to netboot/minimal ISO:** rejected — still
  inherits Ubuntu's casper assumptions and branding hacks; live-build gives the
  same result with declarative config.
- **GNOME + extensions as shell:** rejected (S10) — extension model is
  single-shell, weaker panel/plasmoid ecosystem for seven sidebars.
- **COSMIC as shell:** rejected for I0 — promising but too young; revisit at I9.
- **GTK4/libadwaita custom shell:** kept as fallback if Plasma proves
  unsuitable in I3 screenshot gates; decision revisitable with evidence.
- **Ubiquity installer (Mint-style):** rejected — Calamares has broader distro
  adoption, better module model, and S4 produced concrete branding guidance.

## Consequences

- New `iso/` build config tree required (live-build `config/` tree: package
  lists, hooks, branding, Calamares settings) — replaces `scripts/build-iso.sh`
  for v2 (script retained until I1 gate passes).
- `docs/design/tokens.json` becomes the design-token source for Plasma theme +
  Live page (S9 addendum).
- I1 gate now testable: live-build ISO → QEMU BIOS+UEFI boot → serial assertions
  → screenshot needles (upgrade `qemu-boot-test.sh` beyond fatal-grep).
- Plasma dependency footprint must be measured at I1; if the live image exceeds
  budget, fallback is slimming package lists before reconsidering shell.
- Wayland default inherits Plasma's maturity; X11 fallback covers edge GPUs.

## Evidence

- `docs/re/findings/s3-mint-22-cinnamon-iso.md` — size/boot/package measurements
- `docs/re/findings/s4-calamares-branding.md` — installer config guidance
- `docs/re/findings/s9-gateos-v1-builder.md` — v1 builder gaps G1–G8
- `docs/re/findings/s10-shell-customization.md` — shell surface comparison
- `docs/decisions/ADR-0001-ubuntu-wayland-installer.md` — base OS boundary
