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

"""WebSocket token transport: subprotocol / x-token accepted, query opt-in only."""

from __future__ import annotations

import logging

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from gateos_manager.api.server import app

TOKEN = "s3cret-ws-token-value"


@pytest.fixture(autouse=True)
def _auth(monkeypatch):
    monkeypatch.setenv("GATEOS_API_TOKEN", TOKEN)
    monkeypatch.delenv("GATEOS_API_TOKEN_FILE", raising=False)
    monkeypatch.delenv("GATEOS_OIDC_ISSUER", raising=False)
    monkeypatch.delenv("GATEOS_WS_ALLOW_QUERY_TOKEN", raising=False)


def test_subprotocol_token_accepted_and_gateos_selected():
    client = TestClient(app)
    with client.websocket_connect(
        "/ws/status", subprotocols=["gateos.v1", f"token.{TOKEN}"]
    ) as ws:
        assert ws.accepted_subprotocol == "gateos.v1"
        assert ws.receive_json()["type"] == "status"


def test_x_token_header_accepted():
    client = TestClient(app)
    with client.websocket_connect("/ws/status", headers={"x-token": TOKEN}) as ws:
        assert ws.receive_json()["type"] == "status"


def test_bearer_header_accepted():
    client = TestClient(app)
    with client.websocket_connect(
        "/ws/status", headers={"Authorization": f"Bearer {TOKEN}"}
    ) as ws:
        assert ws.receive_json()["type"] == "status"


def test_query_token_rejected_by_default():
    client = TestClient(app)
    with pytest.raises(WebSocketDisconnect), client.websocket_connect(
        f"/ws/status?token={TOKEN}"
    ):
        pass


def test_query_token_accepted_with_flag(monkeypatch):
    monkeypatch.setenv("GATEOS_WS_ALLOW_QUERY_TOKEN", "1")
    client = TestClient(app)
    with client.websocket_connect(f"/ws/status?token={TOKEN}") as ws:
        assert ws.receive_json()["type"] == "status"


@pytest.mark.parametrize(
    "kwargs",
    [
        {"subprotocols": ["gateos.v1", "token.wrong"]},
        {"headers": {"x-token": "wrong"}},
    ],
)
def test_bad_token_rejected(kwargs):
    client = TestClient(app)
    with pytest.raises(WebSocketDisconnect), client.websocket_connect(
        "/ws/status", **kwargs
    ):
        pass


def test_bad_query_token_rejected_even_with_flag(monkeypatch):
    monkeypatch.setenv("GATEOS_WS_ALLOW_QUERY_TOKEN", "1")
    client = TestClient(app)
    with pytest.raises(WebSocketDisconnect), client.websocket_connect(
        "/ws/status?token=wrong"
    ):
        pass


def test_token_never_logged(monkeypatch, caplog):
    caplog.set_level(logging.DEBUG)
    client = TestClient(app)
    with client.websocket_connect(
        "/ws/status", subprotocols=["gateos.v1", f"token.{TOKEN}"]
    ):
        pass
    with pytest.raises(WebSocketDisconnect), client.websocket_connect(
        f"/ws/status?token={TOKEN}"
    ):
        pass
    monkeypatch.setenv("GATEOS_WS_ALLOW_QUERY_TOKEN", "1")
    with client.websocket_connect(f"/ws/status?token={TOKEN}"):
        pass
    assert TOKEN not in caplog.text
