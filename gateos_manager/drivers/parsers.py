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

"""Pure parsers for tool output. No I/O, so they are testable with fixtures."""
from __future__ import annotations

import json
import re
from typing import Any

from .model import (
    LICENSE_FREE,
    LICENSE_NONFREE,
    LICENSE_UNKNOWN,
    Device,
    DriverCandidate,
    FirmwareUpdate,
)

_LSPCI_HEAD = re.compile(
    r"^(?P<addr>[0-9a-fA-F:.]+)\s+(?P<cls>.+?)\s+\[[0-9a-fA-F]{4}\]:\s+"
    r"(?P<name>.*?)\s+\[(?P<vid>[0-9a-fA-F]{4}):(?P<did>[0-9a-fA-F]{4})\](?:\s+\(rev [^)]*\))?\s*$"
)
_LSUSB = re.compile(
    r"^Bus (?P<bus>\d+) Device (?P<dev>\d+): ID (?P<vid>[0-9a-fA-F]{4}):(?P<did>[0-9a-fA-F]{4})\s*(?P<name>.*)$"
)


def parse_lspci(text: str) -> list[Device]:
    """Parse ``lspci -nn -k`` output."""
    devices: list[Device] = []
    cur: Device | None = None
    for line in text.splitlines():
        if line and not line[0].isspace():
            m = _LSPCI_HEAD.match(line)
            cur = None
            if m:
                cur = Device(
                    bus="pci",
                    address=m["addr"],
                    vendor_id=m["vid"].lower(),
                    device_id=m["did"].lower(),
                    name=m["name"],
                    class_name=m["cls"],
                    source="lspci",
                )
                devices.append(cur)
        elif cur is not None:
            key, _, val = line.strip().partition(":")
            val = val.strip()
            if key == "Kernel driver in use" and val:
                cur.kernel_driver = val
            elif key == "Kernel modules" and val:
                cur.kernel_modules = [v.strip() for v in val.split(",") if v.strip()]
    return devices


def parse_lsusb(text: str) -> list[Device]:
    """Parse ``lsusb`` output."""
    out = []
    for line in text.splitlines():
        m = _LSUSB.match(line.strip())
        if m:
            out.append(
                Device(
                    bus="usb",
                    address=f"{m['bus']}:{m['dev']}",
                    vendor_id=m["vid"].lower(),
                    device_id=m["did"].lower(),
                    name=m["name"].strip(),
                    source="lsusb",
                )
            )
    return out


def parse_ubuntu_drivers(text: str) -> list[DriverCandidate]:
    """Parse ``ubuntu-drivers devices`` output."""
    out: list[DriverCandidate] = []
    path = vendor = model = ""
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("==") and line.endswith("=="):
            path = line.strip("= ").strip()
            vendor = model = ""
        elif line.startswith("vendor") and ":" in line:
            vendor = line.split(":", 1)[1].strip()
        elif line.startswith("model") and ":" in line:
            model = line.split(":", 1)[1].strip()
        elif line.startswith("driver") and ":" in line:
            body = line.split(":", 1)[1].strip()
            pkg, _, flags_text = body.partition(" - ")
            flags = flags_text.split()
            if "non-free" in flags:
                lic = LICENSE_NONFREE
            elif "free" in flags:
                lic = LICENSE_FREE
            else:
                lic = LICENSE_UNKNOWN
            out.append(
                DriverCandidate(
                    package=pkg.strip(),
                    device_path=path,
                    vendor=vendor,
                    model=model,
                    license=lic,
                    recommended="recommended" in flags,
                    builtin="builtin" in flags,
                    origin=flags[0] if flags and flags[0] in ("distro", "third-party") else "",
                    opt_in_required=lic != LICENSE_FREE,
                )
            )
    return out


def _load_json(text: str) -> dict[str, Any]:
    try:
        data = json.loads(text)
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def parse_fwupd_devices(text: str) -> list[dict[str, Any]]:
    """Return the raw ``Devices`` list from ``fwupdmgr get-devices --json``."""
    devs = _load_json(text).get("Devices", [])
    return [d for d in devs if isinstance(d, dict)] if isinstance(devs, list) else []


def parse_fwupd_updates(text: str) -> list[FirmwareUpdate]:
    """Parse ``fwupdmgr get-updates --json`` into one entry per device (newest release)."""
    out = []
    for dev in parse_fwupd_devices(text):
        releases = [r for r in dev.get("Releases", []) if isinstance(r, dict)]
        if not releases:
            continue
        rel = releases[0]
        out.append(
            FirmwareUpdate(
                device_id=str(dev.get("DeviceId", "")),
                device_name=str(dev.get("Name", "")),
                version_current=str(dev.get("Version", "")),
                version_new=str(rel.get("Version", "")),
                summary=str(rel.get("Summary", "")),
                vendor=str(rel.get("Vendor") or dev.get("Vendor", "")),
                remote=str(rel.get("RemoteId", "")),
                uri=str(rel.get("Uri", "")),
                urgency=str(rel.get("Urgency", "")),
            )
        )
    return out


def parse_ids(text: str) -> tuple[dict[str, str], dict[tuple[str, str], str]]:
    """Parse hwdata ``pci.ids`` / ``usb.ids`` into (vendors, devices)."""
    vendors: dict[str, str] = {}
    devices: dict[tuple[str, str], str] = {}
    vid = ""
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        if line.startswith("\t\t"):
            continue  # subsystem / interface lines
        if line.startswith("\t"):
            did, _, name = line.strip().partition("  ")
            if vid and len(did) == 4:
                devices[(vid, did.lower())] = name.strip()
        else:
            head, _, name = line.partition("  ")
            if len(head) == 4 and all(c in "0123456789abcdefABCDEF" for c in head):
                vid = head.lower()
                vendors[vid] = name.strip()
            else:
                vid = ""  # class sections (C xx ...) end the vendor list
    return vendors, devices
