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

"""Hardware, driver-candidate and firmware detection. Every tool failure degrades to data."""
from __future__ import annotations

import contextlib
import os
from collections.abc import Callable
from pathlib import Path

from . import parsers
from .model import Device, DriverCandidate, FirmwareUpdate, Inventory, ToolStatus
from .runner import CommandResult, run

RunFn = Callable[..., CommandResult]

PCI_IDS_PATHS = ("/usr/share/hwdata/pci.ids", "/usr/share/misc/pci.ids")
USB_IDS_PATHS = ("/usr/share/hwdata/usb.ids", "/usr/share/misc/usb.ids")


def _status(res: CommandResult) -> ToolStatus:
    tool = res.argv[0] if res.argv else "?"
    if res.status != "ok":
        return ToolStatus(tool, res.status, res.stderr.strip()[:200])
    if res.returncode != 0:
        return ToolStatus(tool, "error", f"exit {res.returncode}: {res.stderr.strip()[:200]}")
    return ToolStatus(tool, "ok")


def load_ids(paths: tuple[str, ...]) -> tuple[dict[str, str], dict[tuple[str, str], str]]:
    for p in paths:
        try:
            return parsers.parse_ids(Path(p).read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
    return {}, {}


def read_sysfs_pci(sys_root: str = "/sys") -> list[Device]:
    """Fallback PCI inventory from /sys/bus/pci/devices (ids and bound driver only)."""
    base = Path(sys_root) / "bus" / "pci" / "devices"
    out: list[Device] = []
    try:
        entries = sorted(base.iterdir())
    except OSError:
        return out
    for ent in entries:
        try:
            vid = (ent / "vendor").read_text().strip().removeprefix("0x").lower()
            did = (ent / "device").read_text().strip().removeprefix("0x").lower()
        except OSError:
            continue
        drv = None
        with contextlib.suppress(OSError):
            drv = os.path.basename(os.readlink(ent / "driver"))
        out.append(
            Device("pci", ent.name.removeprefix("0000:"), vid, did, kernel_driver=drv, source="sysfs")
        )
    return out


def _fill_names(devices: list[Device], pci_ids, usb_ids) -> None:
    for d in devices:
        if d.name:
            continue
        vendors, devs = pci_ids if d.bus == "pci" else usb_ids
        dev_name = devs.get((d.vendor_id, d.device_id), "")
        d.name = f"{vendors.get(d.vendor_id, d.vendor_id)} {dev_name}".strip()


def collect_devices(
    run_fn: RunFn = run, sys_root: str = "/sys", tools: list[ToolStatus] | None = None
) -> list[Device]:
    tools = tools if tools is not None else []
    devices: list[Device] = []
    pci = run_fn(["lspci", "-nn", "-k"])
    tools.append(_status(pci))
    if pci.ok:
        devices += parsers.parse_lspci(pci.stdout)
    else:
        devices += read_sysfs_pci(sys_root)
    usb = run_fn(["lsusb"])
    tools.append(_status(usb))
    if usb.ok:
        devices += parsers.parse_lsusb(usb.stdout)
    if any(not d.name for d in devices):
        _fill_names(devices, load_ids(PCI_IDS_PATHS), load_ids(USB_IDS_PATHS))
    return devices


def collect_drivers(
    run_fn: RunFn = run, tools: list[ToolStatus] | None = None
) -> list[DriverCandidate]:
    res = run_fn(["ubuntu-drivers", "devices"], timeout=60)
    if tools is not None:
        tools.append(_status(res))
    return parsers.parse_ubuntu_drivers(res.stdout) if res.ok else []


def collect_firmware(
    run_fn: RunFn = run, tools: list[ToolStatus] | None = None
) -> list[FirmwareUpdate]:
    """Firmware updates from fwupd (LVFS). ``get-updates`` exits 2 when nothing is pending."""
    res = run_fn(["fwupdmgr", "get-updates", "--json", "--no-unreported-check"], timeout=60)
    if tools is not None:
        if res.status == "ok" and res.returncode in (0, 2):
            tools.append(ToolStatus("fwupdmgr", "ok"))
        else:
            tools.append(_status(res))
    if res.status != "ok" or res.returncode not in (0, 2):
        return []
    return parsers.parse_fwupd_updates(res.stdout)


def collect_inventory(
    run_fn: RunFn = run,
    sys_root: str = "/sys",
    include_drivers: bool = True,
    include_firmware: bool = True,
) -> Inventory:
    inv = Inventory()
    inv.devices = collect_devices(run_fn, sys_root, inv.tools)
    if include_drivers:
        inv.drivers = collect_drivers(run_fn, inv.tools)
    if include_firmware:
        inv.firmware = collect_firmware(run_fn, inv.tools)
    return inv
