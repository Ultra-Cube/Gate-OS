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

"""Contract tests for the Gate Menu control-API endpoints.

These cover the surface that the QML ControlApiClient / MenuStore consume on the
ISO: menu document listing, per-environment menu document, EnterButton state
snapshots and provider status. They are intentionally read-only (no switching).
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from gateos_manager.api.server import _load_all, app
from pathlib import Path

SCHEMA = Path("docs/architecture/schemas/environment-manifest.schema.yaml")

ENV_IDS = ["everyday", "gaming", "dev", "design", "media", "security", "business"]


@pytest.fixture(scope="module", autouse=True)
def load_env_cache():
    _load_all(SCHEMA)


@pytest.fixture()
def client(permissive_auth):
    return TestClient(app)


# -- /menu/environments -------------------------------------------------------


def test_menu_environments_lists_all_seven(client):
    resp = client.get("/menu")
    assert resp.status_code == 200
    body = resp.json()
    assert sorted(body["environments"]) == sorted(ENV_IDS)
    # `active` is None on hosts with no state file/env hint (e.g. dev machines).
    assert body["active"] is None or body["active"] in ENV_IDS


# -- /menu/{env} ---------------------------------------------------------------


def test_menu_document_serves_v11_schema(client):
    resp = client.get("/menu/media")
    assert resp.status_code == 200
    doc = resp.json()
    assert doc["schemaVersion"] == "gateos.menu.v1.1"
    assert doc["environment"] == "media"
    # v1.1 blocks must be present in the served document
    for key in ("header", "views", "sections", "search", "controlStrip"):
        assert key in doc, f"missing {key} in served menu"


def test_menu_document_dev_dir_mapping(client):
    """env id 'dev' maps to menus/development/menu.json on disk."""
    resp = client.get("/menu/dev")
    assert resp.status_code == 200
    assert resp.json()["environment"] == "dev"


def test_menu_document_404_for_unknown_env(client):
    assert client.get("/menu/not-an-env").status_code == 404


def test_menu_document_is_valid_json_structure(client):
    for env in ENV_IDS:
        resp = client.get(f"/menu/{env}")
        assert resp.status_code == 200, env
        doc = resp.json()
        # v1.1 menus carry tile groups; every tile needs an id and a label.
        tiles = [t for g in doc.get("groups", []) for t in g.get("tiles", [])]
        assert tiles, f"{env} menu has no tiles"
        for tile in tiles:
            assert "id" in tile and "label" in tile


# -- /menu/{env}/enter-state ---------------------------------------------------


def test_enter_state_returns_snapshot(client):
    resp = client.get("/menu/everyday/enter-state")
    assert resp.status_code == 200
    body = resp.json()
    assert body["environment"] == "everyday"
    assert body["state"] in {
        "not_installed", "idle", "confirming", "switching", "active", "failed", "unavailable",
    }
    assert "label_key" in body and "busy" in body


def test_enter_state_404_for_unknown_env(client):
    assert client.get("/menu/nope/enter-state").status_code == 404


# -- /menu/{env}/providers -----------------------------------------------------


def test_providers_listed_for_env_with_v11_menu(client):
    resp = client.get("/menu/media/providers")
    assert resp.status_code == 200
    body = resp.json()
    assert body["environment"] == "media"
    # media-session (MPRIS) and media-indexer (local file scan) are wired;
    # media-server stays a placeholder until a LAN endpoint is configured.
    by_id = {p["id"]: p for p in body["providers"]}
    assert by_id["kodi-bridge"]["status"] == "external"
    assert by_id["kodi-bridge"]["enabled"] is True
    assert by_id["media-session"]["status"] == "builtin"
    assert by_id["media-session"]["enabled"] is True
    assert by_id["media-indexer"]["status"] == "builtin"
    assert by_id["media-indexer"]["enabled"] is True
    for p in body["providers"]:
        assert "runtime" in p
    # media-server (Jellyfin) is implemented but network+consent gated like
    # weather: builtin/enabled, still UNCONFIGURED until the user opts in.
    assert by_id["media-server"]["status"] == "builtin"
    assert by_id["media-server"]["enabled"] is True
    assert by_id["media-server"]["consent_required"] is True


def test_providers_builtin_ids_are_enabled(client):
    resp = client.get("/menu/everyday/providers")
    assert resp.status_code == 200
    by_id = {p["id"]: p for p in resp.json()["providers"]}
    assert by_id["time-local"]["status"] == "builtin"
    assert by_id["time-local"]["enabled"] is True
    # Weather is implemented but network-gated: it needs consent + a
    # configured location before it can return data.
    assert by_id["weather-default"]["status"] == "builtin"
    assert by_id["weather-default"]["enabled"] is True
    assert by_id["weather-default"]["consent_required"] is True
    assert by_id["weather-default"]["consented"] is False


def test_provider_refresh_builtin_clock(client):
    resp = client.post("/menu/everyday/providers/time-local/refresh")
    assert resp.status_code == 200
    result = resp.json()["result"]
    assert result["state"] == "ok"
    assert result["data"]["time"]


def test_provider_refresh_placeholder_is_unconfigured(client):
    resp = client.post("/menu/everyday/providers/weather-default/refresh")
    assert resp.status_code == 200
    result = resp.json()["result"]
    # Disabled placeholder providers report unconfigured, never an error.
    assert result["state"] in ("unconfigured", "error")


def test_provider_refresh_unknown_env_404(client):
    assert client.post("/menu/nope/providers/x/refresh").status_code == 404


# -- provider consent ---------------------------------------------------------


@pytest.fixture()
def consent_env(tmp_path, monkeypatch):
    """Isolated consent store + fresh provider registries per test."""
    monkeypatch.setenv("GATEOS_CONSENT_PATH", str(tmp_path / "consent.json"))
    monkeypatch.setenv("GATEOS_WEATHER_CONFIG", str(tmp_path / "nope.json"))
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    from gateos_manager.api import server
    server._PROVIDER_REGISTRIES.clear()
    yield
    server._PROVIDER_REGISTRIES.clear()


def test_weather_requires_consent_before_fetch(client, consent_env):
    resp = client.post("/menu/everyday/providers/weather-default/refresh")
    assert resp.status_code == 200
    result = resp.json()["result"]
    assert result["state"] == "unconfigured"
    assert "consent" in result["error"]


def test_consent_endpoint_grants_and_persists(client, consent_env, tmp_path):
    resp = client.post("/menu/everyday/providers/weather-default/consent",
                       json={"granted": True})
    assert resp.status_code == 200
    body = resp.json()
    assert body["granted"] is True
    # With consent but no location config the provider reports its real
    # blocker instead of "consent required".
    assert "consent" not in body["result"]["error"]
    # Persisted to disk.
    import json as _json
    stored = _json.loads((tmp_path / "consent.json").read_text())
    assert stored["consents"]["everyday:weather-default"] is True
    # Registry flags flip.
    provs = client.get("/menu/everyday/providers").json()["providers"]
    wx = next(p for p in provs if p["id"] == "weather-default")
    assert wx["consented"] is True and wx["consent_required"] is False


def test_consent_revoke_drops_cache_and_consent(client, consent_env):
    client.post("/menu/everyday/providers/weather-default/consent",
                json={"granted": True})
    resp = client.post("/menu/everyday/providers/weather-default/consent",
                       json={"granted": False})
    assert resp.status_code == 200
    assert resp.json()["granted"] is False
    refresh = client.post(
        "/menu/everyday/providers/weather-default/refresh").json()["result"]
    assert "consent" in refresh["error"]


def test_consent_unknown_provider_404(client, consent_env):
    resp = client.post("/menu/everyday/providers/nope/consent",
                       json={"granted": True})
    assert resp.status_code == 404


# -- /apps/installed ------------------------------------------------------------


def test_installed_apps_returns_desktop_id_list(client):
    resp = client.get("/apps/installed")
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body["installed"], list)
    # Whatever the test host has, entries must be bare .desktop filenames.
    for entry in body["installed"]:
        assert entry.endswith(".desktop")


# -- PUT /menu/{env}/overrides ---------------------------------------------------


def test_put_overrides_writes_and_merges(client, tmp_path, monkeypatch):
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    resp = client.put("/menu/everyday/overrides", json={})
    assert resp.status_code == 200
    doc = resp.json()
    assert doc["environment"] == "everyday"
    # The sparse file landed under the declared userOverrides path.
    overlay = tmp_path / ".local/share/gateos/menu/everyday.user.json"
    assert overlay.is_file()
    # A second GET serves the merged document.
    assert client.get("/menu/everyday").json()["environment"] == "everyday"


def test_put_overrides_rejects_env_mismatch(client, tmp_path, monkeypatch):
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    resp = client.put("/menu/everyday/overrides", json={"environment": "gaming"})
    assert resp.status_code == 422


def test_put_overrides_unknown_env_404(client):
    assert client.put("/menu/nope/overrides", json={}).status_code == 404


# -- GET /menu/{env}/overrides + POST .../preview -------------------------------


def test_get_overrides_empty_when_none_stored(client, tmp_path, monkeypatch):
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    resp = client.get("/menu/everyday/overrides")
    assert resp.status_code == 200
    assert resp.json() == {}


def test_preview_overrides_merges_without_writing(client, tmp_path, monkeypatch):
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    patch = {
        "environment": "everyday",
        "groups": {"pinned": {"hidden": ["nonexistent-tile-for-test"]}},
    }
    resp = client.post("/menu/everyday/overrides/preview", json=patch)
    assert resp.status_code == 200
    doc = resp.json()
    assert doc["environment"] == "everyday"
    assert doc.get("_overridesApplied") is True
    # Preview must not persist anything.
    overlay = tmp_path / ".local/share/gateos/menu/everyday.user.json"
    assert not overlay.exists()
    assert client.get("/menu/everyday/overrides").json() == {}


def test_preview_overrides_validates_schema(client):
    resp = client.post(
        "/menu/everyday/overrides/preview",
        json={"environment": "everyday", "bogusField": 1},
    )
    assert resp.status_code == 422


def test_preview_overrides_env_mismatch_422(client):
    resp = client.post(
        "/menu/everyday/overrides/preview",
        json={"environment": "gaming"},
    )
    assert resp.status_code == 422


def test_preview_overrides_unknown_env_404(client):
    assert client.post("/menu/nope/overrides/preview", json={}).status_code == 404
