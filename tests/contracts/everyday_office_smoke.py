"""Contract: LibreOffice launches via its .desktop entry."""
from _contract_base import desktop_file_exists, have, report, unverifiable

if not have("libreoffice") and not any(desktop_file_exists(d) for d in (
        "libreoffice-writer.desktop", "libreoffice-startcenter.desktop")):
    unverifiable("everyday-office", "libreoffice not installed")
report("everyday-office", any(desktop_file_exists(d) for d in (
    "libreoffice-writer.desktop", "libreoffice-startcenter.desktop")), "desktop entry present")
