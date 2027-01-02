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

"""
gateos_manager.api.websocket
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
WebSocket endpoint for real-time Gate-OS status streaming.

Clients connect to ``ws://<host>:<port>/ws/status`` and receive JSON
messages whenever the active environment changes or a switch is in progress.

Message schema (JSON):
    {
        "type": "status",          // "status" | "switch_start" | "switch_done" | "error"
        "active_env": "gaming",    // currently active environment name (or null)
        "timestamp": "2026-...",   // ISO-8601 UTC
        "payload": { ... }         // optional extra data
    }

The module exposes:
    broadcast(message: dict)   — send a message to all connected clients
    router                     — FastAPI APIRouter to include in the main app
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from gateos_manager.api.auth import verify_oidc_token, verify_token

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Mobile / WebSocket"])

# ── Connection manager ─────────────────────────────────────────────────────


class ConnectionManager:
    """Tracks all active WebSocket connections and supports broadcast."""

    def __init__(self) -> None:
        self._connections: list[WebSocket] = []
        self._lock = asyncio.Lock()

    async def connect(self, ws: WebSocket, subprotocol: str | None = None) -> None:
        await ws.accept(subprotocol=subprotocol)
        async with self._lock:
            self._connections.append(ws)

    async def disconnect(self, ws: WebSocket) -> None:
        async with self._lock:
            self._connections = [c for c in self._connections if c is not ws]

    async def broadcast(self, message: dict[str, Any]) -> None:
        """Send *message* to all connected clients; drop dead connections."""
        text = json.dumps(message)
        dead: list[WebSocket] = []
        async with self._lock:
            targets = list(self._connections)
        for ws in targets:
            try:
                await ws.send_text(text)
            except Exception:
                dead.append(ws)
        for ws in dead:
            await self.disconnect(ws)

    @property
    def connection_count(self) -> int:
        return len(self._connections)


manager = ConnectionManager()


# ── Helper ─────────────────────────────────────────────────────────────────

def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _make_message(
    msg_type: str,
    active_env: str | None = None,
    payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "type": msg_type,
        "active_env": active_env,
        "timestamp": _now_iso(),
        "payload": payload or {},
    }


# Module-level convenience wrapper (sync-friendly via asyncio.run / create_task)
def broadcast_sync(message: dict[str, Any]) -> None:
    """Fire-and-forget broadcast from synchronous code.

    Creates a new event loop task if one is running, otherwise is a no-op.
    Safe to call from non-async contexts.
    """
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            loop.create_task(manager.broadcast(message))
    except RuntimeError:
        pass  # No event loop — skip broadcast


# ── Token extraction ───────────────────────────────────────────────────────

WS_SUBPROTOCOL = "gateos.v1"
_TOKEN_SUBPROTOCOL_PREFIX = "token."
_QUERY_FLAG = "GATEOS_WS_ALLOW_QUERY_TOKEN"


def _query_token_allowed() -> bool:
    return os.getenv(_QUERY_FLAG, "").strip() == "1"


def extract_ws_token(ws: WebSocket) -> tuple[str | None, str | None]:
    """Return ``(token, selected_subprotocol)`` for an upgrade request.

    Order: ``Sec-WebSocket-Protocol`` (``gateos.v1, token.<value>``),
    ``x-token`` header, ``Authorization: Bearer``. The ``?token=`` query
    parameter is honoured only when ``GATEOS_WS_ALLOW_QUERY_TOKEN=1``
    (deprecated: URLs end up in proxy and access logs).
    """
    offered = [p.strip() for p in ws.scope.get("subprotocols", []) if p.strip()]
    selected = WS_SUBPROTOCOL if WS_SUBPROTOCOL in offered else None
    for proto in offered:
        if proto.startswith(_TOKEN_SUBPROTOCOL_PREFIX):
            value = proto[len(_TOKEN_SUBPROTOCOL_PREFIX):]
            if value:
                return value, selected
    header_token = ws.headers.get("x-token", "").strip()
    if header_token:
        return header_token, selected
    auth_header = ws.headers.get("authorization", "")
    bearer = auth_header.removeprefix("Bearer ").removeprefix("bearer ").strip()
    if bearer:
        return bearer, selected
    if ws.query_params.get("token"):
        if _query_token_allowed():
            logger.warning(
                "WebSocket token passed in the query string (deprecated, "
                "GATEOS_WS_ALLOW_QUERY_TOKEN=1); use the Sec-WebSocket-Protocol "
                "subprotocol or the x-token header instead"
            )
            return ws.query_params.get("token"), selected
        logger.warning(
            "WebSocket ?token= query parameter ignored; set "
            "GATEOS_WS_ALLOW_QUERY_TOKEN=1 to re-enable (deprecated)"
        )
    return None, selected


# ── Endpoint ───────────────────────────────────────────────────────────────

@router.websocket("/ws/status")
async def ws_status(ws: WebSocket) -> None:
    """WebSocket endpoint — streams Gate-OS environment status to the client.

    Authentication: offer the subprotocols ``gateos.v1, token.<value>`` in
    ``Sec-WebSocket-Protocol`` (browsers), or send an ``x-token`` or
    ``Authorization: Bearer <token>`` header (other clients). The ``?token=``
    query parameter is rejected unless ``GATEOS_WS_ALLOW_QUERY_TOKEN=1``
    (deprecated). When a token is configured (GATEOS_API_TOKEN / OIDC), unauthenticated clients are
    rejected with code 4401.

    On connect: sends current connected-clients count.
    On any client message: echoes it back as a ``ping``/``pong`` pair.
    On disconnect: client is removed from the pool.
    """
    # Auth check before accepting the WebSocket upgrade
    presented, subprotocol = extract_ws_token(ws)
    if not (verify_oidc_token(presented) or verify_token(presented)):
        await ws.close(code=4401)
        return

    await manager.connect(ws, subprotocol)
    try:
        # Welcome message
        await ws.send_text(json.dumps(_make_message(
            "status",
            payload={"info": "connected", "clients": manager.connection_count},
        )))
        while True:
            # Keep connection alive; handle optional client messages
            data = await ws.receive_text()
            try:
                msg = json.loads(data)
            except json.JSONDecodeError:
                msg = {"raw": data}
            # Echo back as pong
            await ws.send_text(json.dumps(_make_message("pong", payload=msg)))
    except WebSocketDisconnect:
        pass
    finally:
        await manager.disconnect(ws)
