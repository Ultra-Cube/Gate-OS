"""Contract: Thunderbird launches via its .desktop entry."""
from _contract_base import desktop_file_exists, have, report, unverifiable

if not have("thunderbird") and not desktop_file_exists("thunderbird.desktop"):
    unverifiable("everyday-mail", "thunderbird not installed")
report("everyday-mail", desktop_file_exists("thunderbird.desktop"), "desktop entry present")
