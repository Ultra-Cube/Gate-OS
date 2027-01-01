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

"""Router: GET /drivers, GET /drivers/firmware, POST /drivers/apply."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel


class ApplyRequest(BaseModel):
    kind: str  # driver | firmware
    target: str
    confirm: bool = False
    allow_nonfree: bool = False


def build_router(require_auth) -> APIRouter:
    router = APIRouter(prefix="/drivers", tags=["Drivers"], dependencies=[Depends(require_auth)])

    from . import actions, detect

    @router.get("")
    def get_drivers() -> dict[str, Any]:
        return detect.collect_inventory(include_firmware=False).to_dict()

    @router.get("/firmware")
    def get_firmware() -> dict[str, Any]:
        inv = detect.collect_inventory(include_drivers=False, include_firmware=True)
        return {"firmware": [vars(u) for u in inv.firmware],
                "tools": [vars(t) for t in inv.tools]}

    @router.post("/apply")
    def apply(body: ApplyRequest) -> dict[str, Any]:
        from fastapi import HTTPException

        if body.kind == "driver":
            inv = detect.collect_inventory(include_firmware=False)
            res = actions.apply_driver(inv, body.target, body.allow_nonfree, body.confirm,
                                       actor="api")
        elif body.kind == "firmware":
            inv = detect.collect_inventory(include_drivers=False)
            res = actions.apply_firmware(inv, body.target, body.confirm, actor="api")
        else:
            raise HTTPException(status_code=422, detail="kind must be 'driver' or 'firmware'")
        return res.to_dict()

    return router
