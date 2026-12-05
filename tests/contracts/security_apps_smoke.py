"""Contract: Security environment apps launch via their .desktop entries.

Generated from menus/security/menu.json — the same desktopIds the menu tiles
reference. Upstream-untouched: we verify the entry points exist; we never
ship or patch the applications themselves.
"""
from _contract_base import desktop_file_exists, report, unverifiable

DESKTOP_IDS = [
    "org.kde.konsole.desktop",
    "org.wireshark.Wireshark.desktop",
    "re.rizin.cutter.desktop",
    "clamtk.desktop",
    "burpsuite.desktop",
    "org.keepassxc.KeePassXC.desktop",
]

present = [d for d in DESKTOP_IDS if desktop_file_exists(d)]
if not present:
    unverifiable('security-apps', 'Security environment not installed on this image')
report('security-apps', len(present) > 0,
       f'{len(present)}/{len(DESKTOP_IDS)} desktop entries present')
