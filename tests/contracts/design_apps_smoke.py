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

"""Contract: Design environment apps launch via their .desktop entries.

Generated from menus/design/menu.json — the same desktopIds the menu tiles
reference. Upstream-untouched: we verify the entry points exist; we never
ship or patch the applications themselves.
"""
from _contract_base import desktop_file_exists, report, unverifiable

DESKTOP_IDS = [
    "gimp.desktop",
    "org.kde.krita.desktop",
    "org.inkscape.Inkscape.desktop",
    "darktable.desktop",
    "blender.desktop",
    "org.kde.kdenlive.desktop",
    "scribus.desktop",
]

present = [d for d in DESKTOP_IDS if desktop_file_exists(d)]
if not present:
    unverifiable('design-apps', 'Design environment not installed on this image')
report('design-apps', len(present) > 0,
       f'{len(present)}/{len(DESKTOP_IDS)} desktop entries present')
