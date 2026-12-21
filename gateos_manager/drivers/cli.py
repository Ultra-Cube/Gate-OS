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

"""``gateos drivers list|check|apply``."""
from __future__ import annotations

import argparse
import json
import sys

from . import actions, detect


def add_subparser(sub) -> None:
    d = sub.add_parser("drivers", help="Detect hardware, driver candidates and firmware updates")
    ds = d.add_subparsers(dest="drivers_cmd", required=True)
    ls = ds.add_parser("list", help="List detected devices and driver candidates")
    ls.add_argument("--json", action="store_true", help="Machine-readable output")
    ck = ds.add_parser("check", help="Check for driver candidates and pending firmware updates")
    ck.add_argument("--json", action="store_true", help="Machine-readable output")
    ap = ds.add_parser("apply", help="Install a driver or firmware update (dry-run by default)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--driver", metavar="PACKAGE", help="Driver package from `drivers check`")
    g.add_argument("--firmware", metavar="DEVICE_ID", help="fwupd device id from `drivers check`")
    ap.add_argument("--allow-nonfree", action="store_true",
                    help="Opt in to a proprietary (non-free) driver")
    ap.add_argument("--yes", action="store_true", help="Confirm and actually apply")


def _print_inv(inv, devices: bool) -> None:
    if devices:
        print(f"Devices ({len(inv.devices)}):")
        for dv in inv.devices:
            drv = dv.kernel_driver or "-"
            print(f"  [{dv.bus}] {dv.address} {dv.vendor_id}:{dv.device_id} {dv.name} (driver: {drv})")
    print(f"Driver candidates ({len(inv.drivers)}):")
    for c in inv.drivers:
        flag = "NON-FREE, opt-in" if c.opt_in_required else "free"
        rec = ", recommended" if c.recommended else ""
        print(f"  {c.package} for {c.model or c.device_path} [{flag}{rec}]")
    print(f"Firmware updates ({len(inv.firmware)}):")
    for u in inv.firmware:
        print(f"  {u.device_id}: {u.device_name} {u.version_current} -> {u.version_new} ({u.remote})")
    for t in inv.tools:
        if t.status != "ok":
            print(f"  note: {t.tool} {t.status} {t.detail}".rstrip(), file=sys.stderr)


def run_command(args: argparse.Namespace, run_fn=None, sys_root: str = "/sys") -> int:
    kw = {"sys_root": sys_root}
    if run_fn is not None:
        kw["run_fn"] = run_fn
    cmd = args.drivers_cmd
    if cmd in ("list", "check"):
        inv = detect.collect_inventory(**kw)
        if args.json:
            print(json.dumps(inv.to_dict(), indent=2))
        else:
            _print_inv(inv, devices=cmd == "list")
        return 0
    inv = detect.collect_inventory(include_drivers=bool(args.driver),
                                   include_firmware=bool(args.firmware), **kw)
    rk = {"run_fn": run_fn} if run_fn is not None else {}
    if args.driver:
        res = actions.apply_driver(inv, args.driver, args.allow_nonfree, args.yes, **rk)
    else:
        res = actions.apply_firmware(inv, args.firmware, args.yes, **rk)
    tag = "DRY-RUN" if res.dry_run else ("DONE" if res.ok else "FAILED")
    print(f"{tag}: {res.action} {res.target}: {res.message}")
    if res.dry_run and res.allowed:
        print("  would run: " + " ".join(res.command))
        print("  re-run with --yes to apply.")
    return 0 if res.ok or (res.dry_run and res.allowed) else 1
