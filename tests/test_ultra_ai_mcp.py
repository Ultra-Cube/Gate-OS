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

"""Tests for the ultra_ai_mcp offline stdio stub."""
from __future__ import annotations

import io
import json

import pytest

from ultra_ai_mcp import server


def _rpc(monkeypatch, capsys, requests: list[dict | str]) -> list[dict]:
    lines = [r if isinstance(r, str) else json.dumps(r) for r in requests]
    monkeypatch.setattr("sys.stdin", io.StringIO("\n".join(lines) + "\n"))
    server.main()
    return [json.loads(x) for x in capsys.readouterr().out.strip().splitlines()]


def _call(monkeypatch, capsys, name: str, arguments: dict | None = None) -> dict:
    params: dict = {"name": name}
    if arguments is not None:
        params["arguments"] = arguments
    (resp,) = _rpc(monkeypatch, capsys, [{"id": 1, "method": "tools/call", "params": params}])
    return json.loads(resp["result"]["content"][0]["text"])


def test_catalogue_lists_three_tools():
    assert [t["name"] for t in server.TOOLS] == ["describe_contract", "preview_ui_spec", "request_action"]
    for tool in server.TOOLS:
        assert tool["inputSchema"]["type"] == "object"


def test_text_helper_serialises_sorted_json():
    out = server._text({"b": 1, "a": 2})
    assert out == {"content": [{"type": "text", "text": '{"a": 2, "b": 1}'}]}


def test_initialize(monkeypatch, capsys):
    (resp,) = _rpc(monkeypatch, capsys, [{"id": 9, "method": "initialize"}])
    assert resp["id"] == 9
    assert resp["result"]["serverInfo"]["name"] == "ultra-ai-mcp"


def test_tools_list(monkeypatch, capsys):
    (resp,) = _rpc(monkeypatch, capsys, [{"id": 2, "method": "tools/list"}])
    assert resp["result"]["tools"] == server.TOOLS


def test_describe_contract_is_offline(monkeypatch, capsys):
    data = _call(monkeypatch, capsys, "describe_contract")
    assert data == {"mode": "offline", "native_components_only": True, "external_network": False}


def test_preview_ui_spec_returns_sorted_keys_only(monkeypatch, capsys):
    spec = {"title": "t", "tiles": [], "__import__": "os"}
    data = _call(monkeypatch, capsys, "preview_ui_spec", {"spec": spec})
    assert data == {"status": "preview-only", "keys": ["__import__", "tiles", "title"]}


def test_preview_ui_spec_empty_spec(monkeypatch, capsys):
    assert _call(monkeypatch, capsys, "preview_ui_spec", {})["keys"] == []


def test_request_action_never_executes_without_confirm(monkeypatch, capsys):
    called = []
    monkeypatch.setattr("subprocess.run", lambda *a, **k: called.append(a))
    data = _call(monkeypatch, capsys, "request_action", {"action": "switch:gaming"})
    assert data == {"status": "requires_gateos_policy", "action": "switch:gaming", "confirmed": False}
    assert called == []


def test_request_action_confirm_still_defers_to_policy(monkeypatch, capsys):
    data = _call(monkeypatch, capsys, "request_action", {"action": "switch:gaming", "confirm": True})
    assert data["confirmed"] is True
    assert data["status"] == "requires_gateos_policy"


def test_unknown_tool(monkeypatch, capsys):
    assert _call(monkeypatch, capsys, "exec_shell", {}) == {"error": "unknown tool: exec_shell"}


def test_notification_gets_no_reply(monkeypatch, capsys):
    assert _rpc(monkeypatch, capsys, [{"method": "notifications/initialized"}]) == []


def test_unknown_method(monkeypatch, capsys):
    (resp,) = _rpc(monkeypatch, capsys, [{"id": 3, "method": "nope"}])
    assert resp["result"]["error"]["code"] == -32601


def test_invalid_json_does_not_stop_loop(monkeypatch, capsys):
    resp = _rpc(monkeypatch, capsys, ["{bad", {"id": 4, "method": "tools/list"}])
    assert resp[0]["error"]["code"] == -32600
    assert resp[1]["id"] == 4


def test_non_mapping_spec_is_rejected_without_crashing_the_loop(monkeypatch, capsys):
    """A non-object spec yields a -32602 error and the server keeps reading."""
    bad = {"id": 5, "method": "tools/call", "params": {"name": "preview_ui_spec", "arguments": {"spec": 5}}}
    good = {"id": 6, "method": "tools/list"}
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(bad) + "\n" + json.dumps(good) + "\n"))
    server.main()
    lines = [json.loads(x) for x in capsys.readouterr().out.splitlines() if x.strip()]
    assert lines[0]["id"] == 5 and lines[0]["error"]["code"] == -32602
    assert lines[1]["id"] == 6 and "tools" in lines[1]["result"]
