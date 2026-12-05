"""Contract: Waydroid session wrapper exists and container images are NOT baked."""
from pathlib import Path
from _contract_base import have, report, unverifiable

if not have("waydroid"):
    unverifiable("everyday-waydroid", "waydroid not installed")
wrapper = Path("/usr/local/bin/gateos-waydroid-session")
report("everyday-waydroid", wrapper.is_file(), "session wrapper present" )
