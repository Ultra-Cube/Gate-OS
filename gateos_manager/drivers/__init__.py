"""Device driver and firmware detection, policy and updates (phase: drivers)."""
from __future__ import annotations

from .actions import ActionResult, apply_driver, apply_firmware
from .detect import collect_inventory
from .model import SCHEMA_VERSION, Device, DriverCandidate, FirmwareUpdate, Inventory

__all__ = [
    "SCHEMA_VERSION",
    "ActionResult",
    "Device",
    "DriverCandidate",
    "FirmwareUpdate",
    "Inventory",
    "apply_driver",
    "apply_firmware",
    "collect_inventory",
]
