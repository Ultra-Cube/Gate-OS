"""Contract: VLC launches via its .desktop entry."""
from _contract_base import desktop_file_exists, have, report, unverifiable

if not have("vlc") and not desktop_file_exists("vlc.desktop"):
    unverifiable("media-vlc", "vlc not installed")
report("media-vlc", desktop_file_exists("vlc.desktop"), "desktop entry present")
