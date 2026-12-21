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

"""Apply driver / firmware changes. Dry run unless explicitly confirmed; every call is audited."""
from __future__ import annotations

from dataclasses import asdict, dataclass

from gateos_manager.logging import structured

from . import policy
from .detect import RunFn
from .model import Inventory
from .runner import run


@dataclass
class ActionResult:
    action: str  # driver | firmware
    target: str
    allowed: bool
    dry_run: bool
    executed: bool
    ok: bool
    message: str
    command: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


def _audit(res: ActionResult, actor: str) -> ActionResult:
    structured.info(
        "drivers.audit",
        action=res.action,
        target=res.target,
        allowed=res.allowed,
        dry_run=res.dry_run,
        executed=res.executed,
        ok=res.ok,
        actor=actor,
        message=res.message,
    )
    return res


def apply_driver(
    inv: Inventory,
    package: str,
    allow_nonfree: bool = False,
    confirmed: bool = False,
    run_fn: RunFn = run,
    actor: str = "cli",
) -> ActionResult:
    cmd = ["apt-get", "install", "-y", "--", package]
    cand = next((c for c in inv.drivers if c.package == package), None)
    if cand is None:
        return _audit(
            ActionResult("driver", package, False, True, False, False,
                         "not a detected driver candidate for this hardware", cmd),
            actor,
        )
    d = policy.decide_driver(cand, allow_nonfree, confirmed)
    if not d.allowed or d.dry_run:
        return _audit(
            ActionResult("driver", package, d.allowed, True, False, d.allowed, d.reason, cmd), actor
        )
    r = run_fn(cmd, timeout=900)
    ok = r.ok
    msg = "installed" if ok else (r.stderr.strip()[:300] or f"{r.status} (exit {r.returncode})")
    return _audit(ActionResult("driver", package, True, False, True, ok, msg, cmd), actor)


def apply_firmware(
    inv: Inventory,
    device_id: str,
    confirmed: bool = False,
    run_fn: RunFn = run,
    actor: str = "cli",
) -> ActionResult:
    cmd = ["fwupdmgr", "update", "--assume-yes", "--no-reboot-check", device_id]
    if not any(u.device_id == device_id for u in inv.firmware):
        return _audit(
            ActionResult("firmware", device_id, False, True, False, False,
                         "no pending firmware update for this device", cmd),
            actor,
        )
    d = policy.decide_firmware(device_id, confirmed)
    if not d.allowed or d.dry_run:
        return _audit(
            ActionResult("firmware", device_id, d.allowed, True, False, d.allowed, d.reason, cmd),
            actor,
        )
    r = run_fn(cmd, timeout=1800)
    ok = r.ok
    msg = "update staged (a reboot may be required)" if ok else (
        r.stderr.strip()[:300] or f"{r.status} (exit {r.returncode})"
    )
    return _audit(ActionResult("firmware", device_id, True, False, True, ok, msg, cmd), actor)
