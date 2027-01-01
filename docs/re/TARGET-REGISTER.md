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

# RE Target Register

Every study target is classified **before** any tool touches it. Classes per program spec §2.1.
Deep mode allowed only for A/B; clean room is the default.

| ID | Target | Class | License/EULA evidence | Mode | Status |
| --- | --- | --- | --- | --- | --- |
| T-VERIFY-1 | `https://example.com` | A (public test page, no content claims) | IANA example domain | clean-room | **verified** (web-site-open; see tool-verification.md) |
| T-VERIFY-2 | self-compiled ELF fixture (`return 42`) | B (ours) | ours | deep | **verified** (target-open, functions-list, disassemble) |
| T-VERIFY-3 | self-made squashfs fixture | B (ours) | ours | deep | **done — unsupported format**; squashfs falls back to `unsquashfs`/`7z` |
| S1 | Open-source OS-simulator web projects | A | per-repo LICENSE (OrbitOS MIT, AcidOS MIT, RonOS GPL-3) | read source | **findings written** (findings/s1-web-os-simulators.md) |
| S2 | Closed web OS simulators (UX refs) | C | proprietary, publicly viewable | **clean-room only** | **findings written** (findings/s2-closed-web-os-sims.md; meqly.com + windows93.net both captured clean-room) |
| S3 | Reference Linux ISOs (Ubuntu LTS flavors, Fedora/Bazzite-class, Mint…) | A | distro licenses (GPL etc.; read source, respect copyleft) | deep allowed | **findings written** (findings/s3-mint-22-cinnamon-iso.md; Mint 22 Cinnamon, checksum-verified) |
| S4 | Calamares branding/config examples | A | calamares/* GPL-3.0, examples CC0 | read source | **findings written** (findings/s4-calamares-branding.md) |
| S5 | Kodi skins + external-app launching | A | GPL-2.0 | read source + runtime | not started |
| S6 | eDEX-UI maintained fork | A | GPL-3.0 | read source + runtime | not started |
| S7 | Waydroid images/config | A | Apache-2.0/GPL mix per component | read source + runtime | not started |
| S8 | Odoo Community | A | LGPL-3 | read source + runtime | not started |
| S9 | Gate-OS v1 builder output, earlier Live page | B | ours | deep | **findings written** (findings/s9-gateos-v1-builder.md; "Live page" not in this repo — needs pointer) |
| S10 | Plasma/GNOME/COSMIC shell customization surfaces | A | per-project licenses | read docs/source | **findings written** (findings/s10-shell-customization.md) |

## Class D — prohibited (never analyzed)

Windows/macOS/HarmonyOS/Android-vendor OS images or binaries; Play Services internals;
DRM/Widevine modules; anti-cheat systems; license/activation checks; proprietary game clients.

## Log

- 2026-11-26 — register created during Part A setup; verification targets T-VERIFY-1..3 defined.
