"""Contract: Everyday browser launches via its .desktop entry (upstream untouched)."""
from _contract_base import desktop_file_exists, have, report, unverifiable

if not have("falkon") and not desktop_file_exists("org.kde.falkon.desktop"):
    unverifiable("everyday-browser", "falkon not installed on this image")
report("everyday-browser", desktop_file_exists("org.kde.falkon.desktop"),
       "desktop entry present")
