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

# S4 — Calamares branding/config examples

- **Classification:** A (open source; calamares/* GPL-3.0, examples CC0 where noted)
- **Mode:** read source (`calamares/calamares-extensions` shallow clone → `/work/calamares-ext`)
- **Confidence:** high (examples repo is the canonical reference)
- **Evidence:** `/work/calamares-ext/{branding,modules}/`

## What the examples repo provides

`branding/` ships 6 complete branding components, each a directory with `branding.desc`
(key-value descriptor) + QML + images:

| Branding | Notes for Gate-OS |
| --- | --- |
| `default` | baseline; slideshow = text+image slides |
| `default-mobile` | mobile variant |
| `fancy` | navigation buttons + slide counter |
| `image-slideshow` | single-image slideshow variant |
| `kaos_branding` | real-world distro branding (KaOS): translations, custom graphics, vertical nav bar + horizontal sidebar QML examples |
| `samegame` | proves **any QML** works as branding — full custom slide possible |

`modules/` contains module configs: `flatpakinfo`, `freebsddisk`, `mobile`, `os-freebsd`,
`os-nixos`, `refind`, `slowpython` — i.e. per-module `*.conf` examples for partitioning,
bootloader, package install, services.

## Key mechanics (from `branding.desc` documentation)

- `componentName`, welcome wording (`welcomeStyleCalamares`), window policy
  (`windowExpanding`: normal/fullscreen/noexpand; `windowSize` px/em; placement center/free).
- Slideshow is arbitrary QML → Gate-OS can brand with environment-themed slides
  (Everyday/Gaming/Dev…) without forking Calamares.
- `stylesheet.qss` per branding for global styling.
- Branding packaged separately from Calamares → keeps installer upstream-clean;
  our branding = data package, not a fork. **Recommended approach for I2.**

## Implications for Gate-OS installer (phase I2)

1. Build `gateos-branding` as a standalone Calamares branding component:
   `branding.desc` + logo SVG/PNG + 3–5 slide QML (reuse pattern from `kaos_branding`,
   original artwork only — no distro logos).
2. Module sequence for I2: welcome → language/locale → keyboard → partition →
   users → summary → install → finished; copy module `.conf` structure from
   `modules/` examples, write our own settings.
3. Post-install hooks: environment enablement (which of the 7 envs preinstalled),
   `gateos-manager` service enable, first-run wizard flag.
4. License: calamares-extensions is GPL-3.0 — we can read/copy *config patterns*;
   any copied QML/images need attribution review by license-compliance-auditor.
   Prefer writing our own branding.desc values + own QML.
5. `settings.conf` sequence/branding selection documented upstream — keep module
   list minimal for beta.

## Limitations

- Examples repo ≠ a shipping distro config; a real distro's full `settings.conf`
  (e.g. Linux Mint's) would complement this — candidate for a follow-up fetch if needed.
- No runtime Calamares test performed (no installer built yet — phase I2).
