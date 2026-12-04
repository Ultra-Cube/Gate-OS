"""Contract: Elisa music player launches via its .desktop entry."""
from _contract_base import desktop_file_exists, have, report, unverifiable

if not have("elisa") and not desktop_file_exists("org.kde.elisa.desktop"):
    unverifiable("media-elisa", "elisa not installed")
report("media-elisa", desktop_file_exists("org.kde.elisa.desktop"), "desktop entry present")
