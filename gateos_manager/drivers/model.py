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

"""Typed data model for the drivers phase. Serialised form: schemas/drivers-inventory.schema.json."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

SCHEMA_VERSION = "gateos.drivers-inventory.v1"

LICENSE_FREE = "free"
LICENSE_NONFREE = "non-free"
LICENSE_UNKNOWN = "unknown"


@dataclass
class Device:
    bus: str  # pci | usb
    address: str  # 00:02.0 or "001:002"
    vendor_id: str  # 4 hex digits, lowercase
    device_id: str
    name: str = ""
    class_name: str = ""
    kernel_driver: str | None = None
    kernel_modules: list[str] = field(default_factory=list)
    source: str = ""  # lspci | lsusb | sysfs


@dataclass
class DriverCandidate:
    package: str
    device_path: str = ""
    vendor: str = ""
    model: str = ""
    license: str = LICENSE_UNKNOWN  # free | non-free | unknown
    recommended: bool = False
    builtin: bool = False
    origin: str = ""  # e.g. "distro"
    opt_in_required: bool = False  # True for every non-free candidate


@dataclass
class FirmwareUpdate:
    device_id: str
    device_name: str
    version_current: str = ""
    version_new: str = ""
    summary: str = ""
    vendor: str = ""
    remote: str = ""  # e.g. "lvfs"
    uri: str = ""
    urgency: str = ""
    requires_confirmation: bool = True  # always True; firmware is never silent


@dataclass
class ToolStatus:
    tool: str
    status: str  # ok | unavailable | timeout | error
    detail: str = ""


@dataclass
class Inventory:
    devices: list[Device] = field(default_factory=list)
    drivers: list[DriverCandidate] = field(default_factory=list)
    firmware: list[FirmwareUpdate] = field(default_factory=list)
    tools: list[ToolStatus] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        out = asdict(self)
        out["schema"] = SCHEMA_VERSION
        return out
