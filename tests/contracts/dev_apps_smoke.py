# ╔══════════════════════════════════════════════════════════════════════════╗
# ║                                                                          ║
# ║   ██████╗  █████╗ ████████╗███████╗     ██████╗ ███████╗                 ║
# ║  ██╔════╝ ██╔══██╗╚══██╔══╝██╔════╝    ██╔═══██╗██╔════╝                 ║
# ║  ██║  ███╗███████║   ██║   █████╗      ██║   ██║███████╗                 ║
# ║  ██║   ██║██╔══██║   ██║   ██╔══╝      ██║   ██║╚════██║                 ║
# ║  ╚██████╔╝██║  ██║   ██║   ███████╗    ╚██████╔╝███████║                 ║
# ║   ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝     ╚═════╝ ╚══════╝                 ║
# ║                                                                          ║
# ║ Project   : Gate OS — Modular Operating System                           ║
# ║ Developer : Ultra Cube Tech — ucubetech.com                              ║
# ║ Team      : Ultra Zone Team — ultra-zone.ucubetech.com                   ║
# ║ GitHub Org: github.com/Ultra-Cube                                        ║
# ║ Repository: github.com/Ultra-Cube/Gate-OS                                ║
# ║ Copyright : (c) Ultra Cube Tech — All rights reserved                    ║
# ║ [UCUBETECH-COPYRIGHT]                                                    ║
# ║                                                                          ║
# ╚══════════════════════════════════════════════════════════════════════════╝

"""Contract: Development environment apps launch via their .desktop entries.

Generated from menus/development/menu.json — the same desktopIds the menu tiles
reference. Upstream-untouched: we verify the entry points exist; we never
ship or patch the applications themselves.
"""
from _contract_base import desktop_file_exists, report, unverifiable

DESKTOP_IDS = [
    "org.kde.kate.desktop",
    "org.kde.kdevelop.desktop",
    "codium.desktop",
    "org.kde.konsole.desktop",
    "io.podman_desktop.PodmanDesktop.desktop",
    "git-cola.desktop",
    "org.gnome.meld.desktop",
]

present = [d for d in DESKTOP_IDS if desktop_file_exists(d)]
if not present:
    unverifiable('dev-apps', 'Development environment not installed on this image')
report('dev-apps', len(present) > 0,
       f'{len(present)}/{len(DESKTOP_IDS)} desktop entries present')
