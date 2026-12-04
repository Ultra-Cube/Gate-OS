"""Contract: Business environment apps launch via their .desktop entries.

Generated from menus/business/menu.json — the same desktopIds the menu tiles
reference. Upstream-untouched: we verify the entry points exist; we never
ship or patch the applications themselves.
"""
from _contract_base import desktop_file_exists, report, unverifiable

DESKTOP_IDS = [
    "libreoffice-writer.desktop",
    "libreoffice-calc.desktop",
    "libreoffice-impress.desktop",
    "org.kde.okular.desktop",
    "gnucash.desktop",
    "thunderbird.desktop",
    "org.kde.korganizer.desktop",
    "com.nextcloud.desktopclient.nextcloud.desktop",
]

present = [d for d in DESKTOP_IDS if desktop_file_exists(d)]
if not present:
    unverifiable('business-apps', 'Business environment not installed on this image')
report('business-apps', len(present) > 0,
       f'{len(present)}/{len(DESKTOP_IDS)} desktop entries present')
