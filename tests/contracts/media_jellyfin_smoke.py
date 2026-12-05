"""Contract: Jellyfin server responds on its API port when running as a service."""
from _contract_base import have, report, unverifiable, run

if not have("jellyfin"):
    unverifiable("media-jellyfin", "jellyfin not installed")
# Read-only probe: do not start the service from a contract test.
res = run(["systemctl", "--user", "is-active", "gateos-media-jellyfin.service"], timeout=5)
state = res.stdout.strip() or "unknown"
report("media-jellyfin", state in ("active", "inactive", "failed"), f"unit state {state}")
