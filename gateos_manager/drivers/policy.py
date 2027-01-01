# ╔══════════════════════════════════════════════════════════════════════════╗
# ║                                                                          ║
# ║   ██████╗  █████╗ ████████╗███████╗     ██████╗ ███████╗                 ║
# ║  ██╔════╝ ██╔══██╗╚══██╔══╝██╔════╝    ██╔═══██╗██╔════╝                 ║
# ║  ██║  ███╗███████║   ██║   █████╗      ██║   ██║███████╗                 ║
# ║  ██║   ██║██╔══██║   ██║   ██╔══╝      ██║   ██║╚════██║                 ║
# ║  ╚██████╔╝██║  ██║   ██║   ███████╗    ╚██████╔╝███████║                 ║
# ║   ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝     ╚═════╝ ╚══════╝                 ║
# ║                                                                          ║
# ║ Project   : Gate OS — Modular Operating System                           ║
# ║ Developer : Ultra Cube Tech — ucubetech.com                              ║
# ║ Team      : Ultra Zone Team — ultra-zone.ucubetech.com                   ║
# ║ GitHub Org: github.com/Ultra-Cube                                        ║
# ║ Repository: github.com/Ultra-Cube/Gate-OS                                ║
# ║ Copyright : (c) Ultra Cube Tech — All rights reserved                    ║
# ║ [UCUBETECH-COPYRIGHT]                                                    ║
# ║                                                                          ║
# ╚══════════════════════════════════════════════════════════════════════════╝

"""Driver/firmware policy.

* Proprietary (non-free) drivers are opt-in per action and are never part of the ISO.
* Firmware updates are never silent: they need an explicit confirmation.
* Anything that changes the system is a dry run unless confirmed.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .model import LICENSE_FREE, DriverCandidate

PACKAGE_RE = re.compile(r"^[a-z0-9][a-z0-9+.\-]{0,99}$")
DEVICE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.\-:]{0,127}$")

# Package-name prefixes that must never appear in an ISO package list.
NONFREE_PREFIXES = (
    "nvidia-",
    "xserver-xorg-video-nvidia",
    "libnvidia-",
    "broadcom-sta",
    "bcmwl-",
    "fglrx",
    "amdgpu-pro",
    "amdgpu-install",
    "firmware-nonfree",
)


@dataclass(frozen=True)
class Decision:
    allowed: bool
    dry_run: bool
    reason: str


def is_nonfree(c: DriverCandidate) -> bool:
    return c.license != LICENSE_FREE


def decide_driver(c: DriverCandidate, allow_nonfree: bool, confirmed: bool) -> Decision:
    if not PACKAGE_RE.match(c.package):
        return Decision(False, True, "invalid package name")
    if is_nonfree(c) and not allow_nonfree:
        return Decision(
            False, True, "non-free driver: opt-in required (--allow-nonfree)"
        )
    if not confirmed:
        return Decision(True, True, "dry run: confirmation (--yes) not given")
    return Decision(True, False, "confirmed")


def decide_firmware(device_id: str, confirmed: bool) -> Decision:
    if not DEVICE_ID_RE.match(device_id):
        return Decision(False, True, "invalid device id")
    if not confirmed:
        return Decision(True, True, "dry run: firmware updates need explicit confirmation (--yes)")
    return Decision(True, False, "confirmed")


def iso_nonfree_violations(package_list_dir: str | Path) -> list[str]:
    """Return ``file: package`` for every non-free package listed in an ISO package list."""
    bad: list[str] = []
    for f in sorted(Path(package_list_dir).glob("*.list.chroot")):
        for raw in f.read_text(encoding="utf-8").splitlines():
            pkg = raw.split("#", 1)[0].strip()
            if pkg and pkg.startswith(NONFREE_PREFIXES):
                bad.append(f"{f.name}: {pkg}")
    return bad
