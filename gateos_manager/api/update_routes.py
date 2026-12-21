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

"""``/update/*`` control-API routes (thin wrappers over :mod:`gateos_manager.updates`)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from gateos_manager import updates
from gateos_manager.logging.structured import info


class ModeBody(BaseModel):
    mode: str | None = None
    channel: str | None = None


class ChoiceBody(BaseModel):
    version: str
    choice: str


class ConfirmBody(BaseModel):
    confirm: bool = False


def build_router(require_auth: Callable[..., None]) -> APIRouter:
    router = APIRouter(prefix='/update', tags=['Update'], dependencies=[Depends(require_auth)])

    def guard(fn: Callable[[], Any]) -> Any:
        try:
            return fn()
        except updates.updater.UpdateError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    @router.get('/status', summary='Update mode, last check, badge, staged update (no network)')
    def get_status() -> dict[str, Any]:
        return updates.status()

    @router.post('/check', summary='Fetch and verify the signed manifest now')
    def post_check(channel: str | None = None) -> dict[str, Any]:
        cfg = updates.load_config()
        if channel is not None:
            if channel not in updates.CHANNELS:
                raise HTTPException(status_code=422, detail=f'Unknown channel: {channel}')
            cfg.channel = channel
        return updates.check(cfg).to_dict()

    @router.post('/download', summary='Download, verify and stage the update')
    def post_download() -> dict[str, Any]:
        meta = guard(updates.download)
        info('update.staged', version=meta['version'])
        return meta

    @router.post('/apply', summary='Apply the staged update (confirm=true required)')
    def post_apply(body: ConfirmBody) -> dict[str, Any]:
        if not body.confirm:
            raise HTTPException(status_code=400, detail='confirm=true is required to apply an update')
        out = guard(updates.apply)
        info('update.applied', version=out['applied'])
        return out

    @router.post('/rollback', summary='Roll back to the previous version (confirm=true required)')
    def post_rollback(body: ConfirmBody) -> dict[str, Any]:
        if not body.confirm:
            raise HTTPException(status_code=400, detail='confirm=true is required to roll back')
        out = guard(updates.rollback)
        info('update.rolled_back', to=out['rolled_back_to'])
        return out

    @router.get('/mode', summary='Current update mode and channel')
    def get_mode() -> dict[str, str]:
        cfg = updates.load_config()
        return {'mode': cfg.mode, 'channel': cfg.channel}

    @router.put('/mode', summary='Set update mode (manual|notify|auto) and/or channel')
    def put_mode(body: ModeBody) -> dict[str, str]:
        cfg = guard(lambda: updates.set_mode(body.mode, channel=body.channel))
        info('update.mode', mode=cfg.mode, channel=cfg.channel)
        return {'mode': cfg.mode, 'channel': cfg.channel}

    @router.post('/choice', summary='Record accept / later / skip for one release')
    def post_choice(body: ChoiceBody) -> dict[str, Any]:
        return guard(lambda: updates.set_choice(body.version.lstrip('v'), body.choice))

    return router
