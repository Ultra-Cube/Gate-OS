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

# S10 — Plasma / GNOME / COSMIC shell customization surfaces

- **Classification:** A (documentation/source reading; no binaries analyzed)
- **Mode:** read docs (KDE developer docs, GNOME/Pop!_OS docs, COSMIC coverage)
- **Confidence:** high for documented mechanisms; medium for COSMIC details (community sources)
- **Evidence:** docs.kde.org (Plasma 5.27/6 theming), develop.kde.org/docs/plasma,
  pop-os.github.io GNOME extensions docs, fosslinux/linuxjunkies COSMIC guides.

## KDE Plasma — the most themeable shell

- **Global Theme (Look-and-Feel, LNF)** bundles: desktop layout (panels/widgets),
  color scheme, application style, Plasma style, window decoration, icons, cursors,
  task switcher, splash, login/lock screens, wallpaper — applied selectively per component.
- **KPackage** packaging: `manifest.json` with `"KPackageStructure": "Plasma/LookAndFeel"`
  required (Plasma 6); no symlinks; themes live in
  `/usr/share/plasma/look-and-feel/` or `~/.local/share/plasma/look-and-feel/`.
- **Plasma Style** = `desktoptheme/<name>/` with `metadata.json`, `plasmarc`,
  `colors` (INI color scheme), SVG elements under `widgets/`, `dialogs/`, `icons/`,
  `wallpapers/`; missing SVGs fall back to Breeze.
- **Color schemes**: plain INI in `/usr/share/color-schemes/`; applying copies values
  into `~/.config/kdeglobals` and syncs GTK via `kde-gtk-config`.
- **Widgets/plasmoids**: QML, installed per-user or system; panel layout itself is a
  themeable "desktop layout" component — i.e. **our environment sidebars could ship as
  LNF packages or plasmoid sets without forking Plasma**.
- Plasma 6 porting notes: strict kpackage, no symlinks, breaking changes documented.

## GNOME — extension-driven, less themeable

- Shell features come as **GNOME Shell extensions** (JS, run inside the shell process —
  fragile across updates); managed via Extensions app / Extension Manager.
- Theming via `user-theme@gnome` extension + GTK/Shell themes from gnome-look;
  Pop!_OS docs warn custom themes can destabilize the desktop.
- COSMIC components on Pop!_OS are themselves packaged as extensions (Cosmic Dock,
  Workspaces, Pop Shell…) — GNOME is being used as a host for a different DE's UI.
- Implication: **GNOME is a poor base for Gate-OS's per-environment sidebars** —
  everything is an extension; no first-class "layout package" story.

## COSMIC (System76/Pop!_OS) — modular but young

- Compositor-implemented **tiling + floating per workspace** (no extension needed);
  applets are separate small apps inside panels; panels/docks positionable per display.
- Appearance: accent color, corner radius, dark/light/auto; settings export/import
  in RON format. Less granular than Plasma (no per-app window rules).
- Applet model ≈ constrained extensions — fewer breakages, less flexibility.

## Implications for Gate-OS shell decision (I0 ADR input)

1. **KDE Plasma is the strongest base** for 7 switchable environment sidebars:
   LNF packages + plasmoids + color schemes give per-env look without forking;
   matches the "browse ≠ launch" model (sidebar = plasmoid/panel config, not a session).
2. GNOME would require writing everything as shell extensions — high maintenance,
   version-fragile. Deprioritize.
3. COSMIC interesting architecturally (applet model, per-workspace tiling) but
   Epoch-stage maturity; revisit post-beta as reference, not base.
4. Whatever shell: our `menu.json` + design tokens remain shell-agnostic —
   Plasma LNF/plasmoid is the likely v2 delivery, web "Live" page mirrors it.
5. License: Plasma is LGPL — linking/theming fine; we ship our own themes/plasmoids.

## Limitations

- Docs reflect Plasma 5.27/6 stable and community COSMIC coverage; COSMIC Epoch
  releases move fast — re-verify at I0 ADR time.
- No hands-on Plasma theming performed yet (needs a Plasma session — could be done
  in the QEMU phase or a KDE neon container later).
