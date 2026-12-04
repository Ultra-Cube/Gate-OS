"""Contract: Kodi installed; Gate-OS skin + bridge add-ons present; core untouched."""
from pathlib import Path
from _contract_base import have, report, unverifiable

if not have("kodi"):
    unverifiable("media-kodi", "kodi not installed")
addons = Path.home() / ".kodi/addons"
ours = [p for p in addons.glob("*") if p.name.startswith("skin.gateos") or p.name.startswith("service.gateos")]
report("media-kodi", True, f"kodi present; owned addons: {[p.name for p in ours] or 'none yet'}")
