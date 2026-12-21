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

"""Tests for the gateos_mcp stdio stub: every tool and the JSON-RPC loop."""
from __future__ import annotations

import io
import json
from pathlib import Path

import pytest

from gateos_mcp import server

REPO_ROOT = Path(__file__).resolve().parent.parent


def _payload(result: dict) -> dict:
    assert result["content"][0]["type"] == "text"
    return json.loads(result["content"][0]["text"])


def _run_main(monkeypatch, capsys, requests: list[str]) -> list[dict]:
    monkeypatch.setattr("sys.stdin", io.StringIO("\n".join(requests) + "\n"))
    server.main()
    out = capsys.readouterr().out.strip().splitlines()
    return [json.loads(line) for line in out]


@pytest.fixture
def repo_cwd(monkeypatch):
    monkeypatch.chdir(REPO_ROOT)
    return REPO_ROOT


class TestToolCatalogue:
    def test_seven_tools_with_unique_names(self):
        names = [t["name"] for t in server.TOOLS]
        assert len(names) == 7
        assert len(set(names)) == 7

    def test_every_tool_has_object_schema(self):
        for tool in server.TOOLS:
            assert tool["description"]
            assert tool["inputSchema"]["type"] == "object"

    def test_required_arguments_declared(self):
        by_name = {t["name"]: t for t in server.TOOLS}
        assert by_name["describe_environment"]["inputSchema"]["required"] == ["name"]
        assert by_name["validate_manifest"]["inputSchema"]["required"] == ["path"]
        assert by_name["switch_environment"]["inputSchema"]["required"] == ["environment"]


class TestReadTools:
    def test_list_environments_matches_example_manifests(self, repo_cwd):
        data = _payload(server._call("list_environments", {}))
        expected = sorted(p.stem for p in (repo_cwd / "examples" / "environments").glob("*.yaml"))
        assert data["environments"] == expected
        assert "dev" in data["environments"]
        assert data["read_only"] is True

    def test_list_environments_empty_without_examples(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        data = _payload(server._call("list_environments", {}))
        assert data == {"environments": [], "read_only": True}

    def test_describe_existing_environment(self, repo_cwd):
        data = _payload(server._call("describe_environment", {"name": "dev"}))
        assert data["exists"] is True
        assert Path(data["path"]) == (repo_cwd / "examples" / "environments" / "dev.yaml").resolve()
        assert data["read_only"] is True

    def test_describe_missing_environment_reports_not_exists(self, repo_cwd):
        data = _payload(server._call("describe_environment", {"name": "no-such-env"}))
        assert data["exists"] is False

    @pytest.mark.parametrize("name", ["../../../etc/passwd", "../../../outside"])
    def test_describe_rejects_path_traversal(self, repo_cwd, name):
        data = _payload(server._call("describe_environment", {"name": name}))
        assert data == {"error": "path outside workspace"}

    def test_describe_requires_name(self, repo_cwd):
        with pytest.raises(KeyError):
            server._call("describe_environment", {})

    def test_validate_manifest_delegates_without_reading(self):
        data = _payload(server._call("validate_manifest", {"path": "/does/not/exist.yaml"}))
        assert data == {
            "path": "/does/not/exist.yaml",
            "status": "delegated_to_gateos_cli",
            "read_only": True,
        }

    def test_get_status(self):
        assert _payload(server._call("get_status", {})) == {"status": "local-dev", "read_only": True}

    def test_get_metrics_is_offline(self):
        assert _payload(server._call("get_metrics", {})) == {"status": "offline", "read_only": True}

    def test_unknown_tool(self):
        assert _payload(server._call("rm_rf", {})) == {"error": "unknown tool: rm_rf"}


class TestMutatingToolsRefuseByDefault:
    def test_switch_blocked_with_no_flags(self, monkeypatch):
        monkeypatch.delenv("GATEOS_MCP_READ_ONLY", raising=False)
        data = _payload(server._call("switch_environment", {"environment": "gaming"}))
        assert data["status"] == "blocked"
        assert data["environment"] == "gaming"

    def test_switch_blocked_by_default_even_with_dry_run(self, monkeypatch):
        monkeypatch.delenv("GATEOS_MCP_READ_ONLY", raising=False)
        data = _payload(server._call("switch_environment", {"environment": "gaming", "dry_run": True}))
        assert data["status"] == "blocked"

    def test_switch_blocked_with_confirm_alone(self, monkeypatch):
        monkeypatch.delenv("GATEOS_MCP_READ_ONLY", raising=False)
        data = _payload(server._call("switch_environment", {"environment": "gaming", "confirm": True}))
        assert data["status"] == "blocked"

    def test_switch_blocked_when_read_only_off_but_not_dry_run(self, monkeypatch):
        monkeypatch.setenv("GATEOS_MCP_READ_ONLY", "0")
        data = _payload(server._call("switch_environment", {"environment": "dev"}))
        assert data["status"] == "blocked"
        assert "dry_run" in data["reason"]

    def test_switch_dry_run_only_when_explicitly_unlocked(self, monkeypatch):
        monkeypatch.setenv("GATEOS_MCP_READ_ONLY", "0")
        data = _payload(server._call("switch_environment", {"environment": "dev", "dry_run": True}))
        assert data == {"status": "dry_run", "environment": "dev"}

    def test_switch_never_reports_live_execution(self, monkeypatch):
        monkeypatch.setenv("GATEOS_MCP_READ_ONLY", "0")
        for args in ({"environment": "x"}, {"environment": "x", "dry_run": True},
                     {"environment": "x", "dry_run": True, "confirm": True}):
            assert _payload(server._call("switch_environment", args))["status"] in {"blocked", "dry_run"}

    def test_run_tests_blocked_without_confirm(self):
        data = _payload(server._call("run_tests", {}))
        assert data == {"status": "blocked", "command": "make test"}

    def test_run_tests_blocked_with_false_confirm(self):
        assert _payload(server._call("run_tests", {"confirm": False}))["status"] == "blocked"

    def test_run_tests_confirm_only_returns_manual_command(self, monkeypatch):
        called = []
        monkeypatch.setattr("subprocess.run", lambda *a, **k: called.append(a))
        data = _payload(server._call("run_tests", {"confirm": True}))
        assert data["status"] == "manual-command-required"
        assert called == []


class TestJsonRpcLoop:
    def test_initialize(self, monkeypatch, capsys):
        (resp,) = _run_main(monkeypatch, capsys, [json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize"})])
        assert resp["id"] == 1
        assert resp["result"]["serverInfo"]["name"] == "gateos-mcp"
        assert resp["result"]["protocolVersion"] == "2025-03-26"

    def test_tools_list(self, monkeypatch, capsys):
        (resp,) = _run_main(monkeypatch, capsys, [json.dumps({"id": 2, "method": "tools/list"})])
        assert resp["result"]["tools"] == server.TOOLS

    def test_tools_call_roundtrip(self, monkeypatch, capsys):
        req = {"id": 3, "method": "tools/call", "params": {"name": "get_status", "arguments": {}}}
        (resp,) = _run_main(monkeypatch, capsys, [json.dumps(req)])
        assert _payload(resp["result"]) == {"status": "local-dev", "read_only": True}

    def test_tools_call_without_params_is_unknown_tool(self, monkeypatch, capsys):
        (resp,) = _run_main(monkeypatch, capsys, [json.dumps({"id": 4, "method": "tools/call"})])
        assert _payload(resp["result"]) == {"error": "unknown tool: "}

    def test_initialized_notification_gets_no_reply(self, monkeypatch, capsys):
        assert _run_main(monkeypatch, capsys, [json.dumps({"method": "notifications/initialized"})]) == []

    def test_unknown_method(self, monkeypatch, capsys):
        (resp,) = _run_main(monkeypatch, capsys, [json.dumps({"id": 5, "method": "bogus"})])
        assert resp["result"]["error"]["code"] == -32601

    def test_invalid_json_returns_error_and_loop_continues(self, monkeypatch, capsys):
        resp = _run_main(monkeypatch, capsys, ["not json", json.dumps({"id": 6, "method": "tools/list"})])
        assert resp[0]["error"]["code"] == -32600
        assert resp[0]["id"] is None
        assert resp[1]["id"] == 6

    def test_missing_required_argument_returns_error(self, monkeypatch, capsys):
        req = {"id": 7, "method": "tools/call", "params": {"name": "describe_environment", "arguments": {}}}
        (resp,) = _run_main(monkeypatch, capsys, [json.dumps(req)])
        assert resp["error"]["code"] == -32600
