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

"""Contract tests for the built-in provider runtime.

Covers gateos_manager.menu.providers_builtin: implemented providers must
return one of the five ProviderState values with JSON-safe data, and
unimplemented/declared providers must stay UNCONFIGURED — never raise.
"""
from __future__ import annotations

import time

import pytest

from gateos_manager.menu.providers import ProviderState
from gateos_manager.menu.providers_builtin import (
    _FETCHERS,
    _StaticProvider,
    build_registry,
)

VALID_STATES = {s.value for s in ProviderState}


def _menu_with(ids: list[str]) -> dict:
    return {
        "providers": [
            {"id": pid, "title": {"en": pid, "ar": pid}, "status": "builtin",
             "enabled": True, "privacyClass": "public"}
            for pid in ids
        ]
    }


def test_fetchers_cover_declared_builtin_ids():
    """Every id flipped to builtin in menus must have a fetcher."""
    expected = {
        "time-local", "local-calendar", "system-status", "sys-stats",
        "sys-ports", "security-ports", "git-status", "dev-recent",
        "container-status", "security-container",
        "media-mpris", "media-session", "android-session", "kodi-bridge",
        "security-net", "security-lab", "security-audit",
        "media-indexer", "design-recents", "tasks-local",
        "games-sources", "games-recent", "games-lastplayed",
        "games-continue", "weather-default", "media-server",
        "odoo-kpi", "business-today", "business-directory",
        "business-pipeline", "business-services", "business-alerts",
    }
    assert expected <= set(_FETCHERS)


def test_external_status_uses_builtin_fetcher():
    """kodi-bridge is declared status=external in media/menu.json but still
    resolves through the same registry/fetcher table."""
    assert "kodi-bridge" in _FETCHERS


@pytest.mark.parametrize("pid", [
    "media-mpris", "media-session", "android-session", "kodi-bridge",
    "security-net", "security-lab", "security-audit",
    "media-indexer", "design-recents", "tasks-local",
    "games-sources", "games-recent", "games-lastplayed",
])
def test_new_providers_never_raise(pid):
    """New local providers must always return a valid state — on a dev
    machine without gdbus/waydroid/kodi/sysfs they report UNCONFIGURED."""
    registry = build_registry("x", _menu_with([pid]))
    result = registry.fetch(pid, {})
    assert result.state in VALID_STATES


def test_clock_provider_returns_ok_with_time():
    registry = build_registry("everyday", _menu_with(["time-local"]))
    result = registry.fetch("time-local", {})
    assert result.state is ProviderState.OK
    assert result.data["time"]
    assert result.data["unix"] == pytest.approx(time.time(), abs=60)


def test_system_provider_reads_proc():
    registry = build_registry("gaming", _menu_with(["sys-stats"]))
    result = registry.fetch("sys-stats", {})
    # On any Linux CI runner /proc exists; on other platforms this may be
    # sparse but must still be a valid OK/ERROR result, never a raise.
    assert result.state in (ProviderState.OK, ProviderState.ERROR)
    if result.state is ProviderState.OK:
        assert "mem_total_bytes" in result.data


def test_ports_provider_returns_list():
    registry = build_registry("security", _menu_with(["security-ports"]))
    result = registry.fetch("security-ports", {})
    assert result.state in (ProviderState.OK, ProviderState.ERROR)
    if result.state is ProviderState.OK:
        assert isinstance(result.data["listening"], list)


def test_git_provider_unconfigured_without_repo(tmp_path):
    registry = build_registry("dev", _menu_with(["git-status"]))
    result = registry.fetch("git-status", {"repo": str(tmp_path)})
    assert result.state is ProviderState.UNCONFIGURED


def test_unknown_provider_is_unconfigured():
    registry = build_registry("everyday", _menu_with([]))
    result = registry.fetch("does-not-exist", {})
    assert result.state is ProviderState.UNCONFIGURED


def test_disabled_provider_is_unconfigured():
    doc = _menu_with(["time-local"])
    doc["providers"][0]["enabled"] = False
    registry = build_registry("everyday", doc)
    result = registry.fetch("time-local", {})
    assert result.state is ProviderState.UNCONFIGURED


def test_static_provider_always_unconfigured():
    p = _StaticProvider("weather-default", {"id": "weather-default"})
    result = p.fetch({})
    assert result.state is ProviderState.UNCONFIGURED


def test_binding_paths_resolve_against_payloads(tmp_path):
    """Live tiles resolve tile.binding as a dotted path into result.data —
    the fetchers must expose the documented subtrees (system.summary,
    git.summary, containers.running, calendar.today, media.now_playing,
    audit.recent) or the tiles render their placeholder forever."""

    def resolve(data, binding):
        cur = data
        for part in binding.split("."):
            if not isinstance(cur, dict) or part not in cur:
                return None
            cur = cur[part]
        return cur

    repo = tmp_path / "repo"
    repo.mkdir()
    import subprocess
    subprocess.run(["git", "init", "-q"], cwd=repo, check=False)
    (repo / "f.txt").write_text("x")
    subprocess.run(["git", "add", "f.txt"], cwd=repo, check=False)
    subprocess.run(
        ["git", "-c", "user.email=t@t", "-c", "user.name=t",
         "commit", "-qm", "init"], cwd=repo, check=False)

    checks = [
        ("sys-stats", "system.summary", {}),
        ("time-local", "calendar.today", {}),
        ("container-status", "containers.running", {}),
        ("git-status", "git.summary", {"repo": str(repo)}),
        ("media-session", "media.now_playing", {}),
        ("security-audit", "audit.recent", {}),
    ]
    for pid, binding, ctx in checks:
        registry = build_registry("x", _menu_with([pid]))
        result = registry.fetch(pid, ctx)
        if result.state is not ProviderState.OK:
            continue  # environmental (no journal/bus/repo) — shape untestable
        assert resolve(result.data, binding) is not None, (
            f"{pid}: binding {binding!r} does not resolve in {result.data!r}"
        )


def test_media_indexer_scans_configured_dirs(tmp_path, monkeypatch):
    media = tmp_path / "media"
    media.mkdir()
    (media / "clip one.mkv").write_bytes(b"x")
    (media / "song.flac").write_bytes(b"x")
    (media / "notes.txt").write_bytes(b"x")  # not a media ext
    monkeypatch.setenv("GATEOS_MEDIA_DIRS", str(media))
    registry = build_registry("media", _menu_with(["media-indexer"]))
    result = registry.fetch("media-indexer", {})
    assert result.state is ProviderState.OK
    labels = [i["label"] for i in result.data["items"]]
    assert "clip one" in labels and "song" in labels
    assert "notes" not in labels


def test_media_indexer_empty_dirs_ok(tmp_path, monkeypatch):
    monkeypatch.setenv("GATEOS_MEDIA_DIRS", str(tmp_path / "nope"))
    registry = build_registry("media", _menu_with(["media-indexer"]))
    result = registry.fetch("media-indexer", {})
    assert result.state is ProviderState.OK
    assert result.data["items"] == []


def test_tasks_local_reads_store(tmp_path, monkeypatch):
    import json as _json
    store = tmp_path / "tasks.json"
    store.write_text(_json.dumps({"tasks": [
        {"id": "1", "title": "a", "due": "2999-01-01"},
        {"id": "2", "title": "b", "done": True},
    ]}))
    monkeypatch.setenv("GATEOS_TASKS_FILE", str(store))
    registry = build_registry("everyday", _menu_with(["tasks-local"]))
    result = registry.fetch("tasks-local", {})
    assert result.state is ProviderState.OK
    assert result.data["tasks"]["upcoming"] == 1
    assert result.data["tasks"]["total"] == 1
    assert len(result.data["items"]) == 2


def test_tasks_local_unconfigured_without_store(tmp_path, monkeypatch):
    monkeypatch.setenv("GATEOS_TASKS_FILE", str(tmp_path / "missing.json"))
    registry = build_registry("everyday", _menu_with(["tasks-local"]))
    result = registry.fetch("tasks-local", {})
    assert result.state is ProviderState.UNCONFIGURED


def test_games_recent_reads_lutris_db(tmp_path, monkeypatch):
    import sqlite3
    home = tmp_path / "home"
    lutris = home / ".local" / "share" / "lutris"
    lutris.mkdir(parents=True)
    db = lutris / "pga.db"
    con = sqlite3.connect(db)
    con.execute(
        "CREATE TABLE games (name TEXT, runner TEXT, lastplayed INTEGER, playtime INTEGER)")
    con.execute(
        "INSERT INTO games VALUES ('Hades','legendary',1700000000,7200)")
    con.execute(
        "INSERT INTO games VALUES ('Old Game','lutris',0,100)")
    con.commit()
    con.close()
    monkeypatch.setenv("GATEOS_USER_HOME", str(home))
    registry = build_registry("gaming", _menu_with(["games-recent"]))
    result = registry.fetch("games-recent", {})
    assert result.state is ProviderState.OK
    assert [i["label"] for i in result.data["items"]] == ["Hades"]


def test_games_recent_unconfigured_without_lutris(tmp_path, monkeypatch):
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path / "empty-home"))
    registry = build_registry("gaming", _menu_with(["games-recent"]))
    result = registry.fetch("games-recent", {})
    assert result.state is ProviderState.UNCONFIGURED


def test_gvariant_str_unwraps_gdbus_scalars():
    from gateos_manager.menu.providers_builtin import _gvariant_str
    assert _gvariant_str("('Playing',)") == "Playing"
    assert _gvariant_str("('Paused',)") == "Paused"
    assert _gvariant_str("''") == ""


def test_all_results_have_valid_state_and_wire_shape():
    from gateos_manager.menu.providers import result_to_wire

    registry = build_registry(
        "everyday",
        _menu_with(["time-local", "sys-stats", "git-status"]),
    )
    for pid in ("time-local", "sys-stats", "git-status"):
        wire = result_to_wire(registry.fetch(pid, {"repo": "/nonexistent"}))
        assert wire["state"] in VALID_STATES
        assert set(wire) >= {"state", "data", "error", "fetched_at"}


# -- weather provider (network + consent) -------------------------------------


def _weather_doc() -> dict:
    return {"providers": [{
        "id": "weather-default",
        "title": {"en": "Weather", "ar": "الطقس"},
        "status": "builtin", "enabled": True,
        "privacyClass": "personal", "permissions": ["network"],
    }]}


def test_weather_blocked_until_consent(tmp_path, monkeypatch):
    monkeypatch.setenv("GATEOS_CONSENT_PATH", str(tmp_path / "c.json"))
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    registry = build_registry("everyday", _weather_doc())
    result = registry.fetch("weather-default", {})
    assert result.state is ProviderState.UNCONFIGURED
    assert "consent" in result.error


def test_weather_consent_persisted_and_loaded(tmp_path, monkeypatch):
    from gateos_manager.menu.providers_builtin import set_consent

    monkeypatch.setenv("GATEOS_CONSENT_PATH", str(tmp_path / "c.json"))
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    set_consent("everyday", "weather-default", True)
    # A fresh registry (new process simulation) picks the consent up.
    registry = build_registry("everyday", _weather_doc())
    result = registry.fetch("weather-default", {})
    # Past the consent gate; fails later on missing location config — the
    # important part is that "consent required" is gone.
    assert result.state is ProviderState.UNCONFIGURED
    assert "consent" not in result.error
    assert "location" in result.error


def test_weather_unconfigured_without_location(tmp_path, monkeypatch):
    monkeypatch.setenv("GATEOS_CONSENT_PATH", str(tmp_path / "c.json"))
    monkeypatch.setenv("GATEOS_WEATHER_CONFIG", str(tmp_path / "none.json"))
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    registry = build_registry("everyday", _weather_doc())
    registry.consent("weather-default")
    result = registry.fetch("weather-default", {})
    assert result.state is ProviderState.UNCONFIGURED
    assert "location" in result.error


def test_weather_fetch_maps_open_meteo_payload(tmp_path, monkeypatch):
    import io
    import json as _json
    import urllib.request

    from gateos_manager.menu import providers_builtin as pb

    monkeypatch.setenv("GATEOS_CONSENT_PATH", str(tmp_path / "c.json"))
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    (tmp_path / ".config/gateos").mkdir(parents=True)
    (tmp_path / ".config/gateos/weather.json").write_text(_json.dumps({
        "latitude": 52.37, "longitude": 4.90, "label": "Amsterdam"}))

    payload = {"current": {
        "temperature_2m": 7.2, "relative_humidity_2m": 81,
        "apparent_temperature": 4.1, "weather_code": 61,
        "wind_speed_10m": 22.0}}

    class _Resp(io.BytesIO):
        def __enter__(self):
            return self
        def __exit__(self, *a):
            return False

    monkeypatch.setattr(urllib.request, "urlopen",
                        lambda url, timeout=0: _Resp(_json.dumps(payload).encode()))
    registry = build_registry("everyday", _weather_doc())
    registry.consent("weather-default")
    result = registry.fetch("weather-default", {})
    assert result.state is ProviderState.OK
    assert result.data["temperature_c"] == 7.2
    assert result.data["condition"] == "Light rain"
    assert result.data["weather"]["summary"].startswith("7")
    assert result.data["items"]


# -- media-server provider (Jellyfin; network + consent) -----------------------


def _media_doc() -> dict:
    return {"providers": [{
        "id": "media-server",
        "title": {"en": "Media server", "ar": "خادم الوسائط"},
        "status": "builtin", "enabled": True,
        "privacyClass": "personal", "permissions": ["network"],
    }]}


def test_media_server_blocked_until_consent(tmp_path, monkeypatch):
    monkeypatch.setenv("GATEOS_CONSENT_PATH", str(tmp_path / "c.json"))
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    registry = build_registry("media", _media_doc())
    result = registry.fetch("media-server", {})
    assert result.state is ProviderState.UNCONFIGURED
    assert "consent" in result.error


def test_media_server_unconfigured_without_jellyfin_config(tmp_path, monkeypatch):
    monkeypatch.setenv("GATEOS_CONSENT_PATH", str(tmp_path / "c.json"))
    monkeypatch.setenv("GATEOS_JELLYFIN_CONFIG", str(tmp_path / "none.json"))
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    registry = build_registry("media", _media_doc())
    registry.consent("media-server")
    result = registry.fetch("media-server", {})
    assert result.state is ProviderState.UNCONFIGURED
    assert "Jellyfin" in result.error


def test_media_server_maps_jellyfin_payload(tmp_path, monkeypatch):
    import io
    import json as _json
    import urllib.request

    monkeypatch.setenv("GATEOS_CONSENT_PATH", str(tmp_path / "c.json"))
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    (tmp_path / ".config/gateos").mkdir(parents=True)
    (tmp_path / ".config/gateos/jellyfin.json").write_text(_json.dumps({
        "url": "http://jellyfin.local:8096", "api_key": "k"}))

    responses = {
        "/System/Info/Public": {"ServerName": "Home", "Version": "10.9.1"},
        "/Items": {"Items": [
            {"Id": "a1", "Name": "OK Computer", "AlbumArtist": "Radiohead",
             "ProductionYear": 1997},
            {"Id": "a2", "Name": "Random Access Memories",
             "AlbumArtist": "Daft Punk", "ProductionYear": 2013},
        ]},
    }

    class _Resp(io.BytesIO):
        def __enter__(self):
            return self
        def __exit__(self, *a):
            return False

    def fake_urlopen(req, timeout=0):
        path = urllib.request.urlparse(req.full_url).path
        # /Items query lives on the same path; distinguish by query.
        if "Items" in req.full_url:
            return _Resp(_json.dumps(responses["/Items"]).encode())
        return _Resp(_json.dumps(responses["/System/Info/Public"]).encode())

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    registry = build_registry("media", _media_doc())
    registry.consent("media-server")
    result = registry.fetch("media-server", {})
    assert result.state is ProviderState.OK
    assert result.data["server"]["name"] == "Home"
    assert len(result.data["items"]) == 2
    assert result.data["items"][0]["label"]["en"] == "OK Computer"
    assert "Radiohead" in result.data["items"][0]["sub"]["en"]


def test_games_continue_unconfigured_without_sources(tmp_path, monkeypatch):
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path / "empty"))
    registry = build_registry("gaming", _menu_with(["games-continue"]))
    result = registry.fetch("games-continue", {})
    assert result.state is ProviderState.UNCONFIGURED


def test_games_continue_lists_savestate_roms(tmp_path, monkeypatch):
    home = tmp_path / "home"
    states = home / ".config" / "retroarch" / "states"
    states.mkdir(parents=True)
    (states / "sonic.1.state").write_text("x")
    (states / "sonic.1.state.png").write_text("x")
    (states / "zelda.0.state").write_text("x")
    (states / "notes.txt").write_text("x")
    monkeypatch.setenv("GATEOS_USER_HOME", str(home))
    registry = build_registry("gaming", _menu_with(["games-continue"]))
    result = registry.fetch("games-continue", {})
    assert result.state is ProviderState.OK
    labels = [i["label"] for i in result.data["items"]]
    assert sorted(labels) == ["sonic", "zelda"]


# -- Odoo business providers (network + consent) -------------------------------


def _odoo_doc() -> dict:
    return {"providers": [{
        "id": pid, "title": {"en": pid, "ar": pid},
        "status": "builtin", "enabled": True,
        "privacyClass": "personal", "permissions": ["network"],
    } for pid in ("odoo-kpi", "business-today", "business-directory",
                  "business-pipeline", "business-services", "business-alerts")]}


def test_odoo_blocked_until_consent(tmp_path, monkeypatch):
    monkeypatch.setenv("GATEOS_CONSENT_PATH", str(tmp_path / "c.json"))
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    registry = build_registry("business", _odoo_doc())
    result = registry.fetch("odoo-kpi", {})
    assert result.state is ProviderState.UNCONFIGURED
    assert "consent" in result.error


def test_odoo_unconfigured_without_config(tmp_path, monkeypatch):
    monkeypatch.setenv("GATEOS_CONSENT_PATH", str(tmp_path / "c.json"))
    monkeypatch.setenv("GATEOS_ODOO_CONFIG", str(tmp_path / "none.json"))
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    registry = build_registry("business", _odoo_doc())
    registry.consent("odoo-kpi")
    result = registry.fetch("odoo-kpi", {})
    assert result.state is ProviderState.UNCONFIGURED
    assert "Odoo" in result.error


def _odoo_fake_urlopen(table):
    """table: {(service, method, model): result}. authenticate -> 7."""
    import io
    import json as _json
    import urllib.request

    class _Resp(io.BytesIO):
        def __enter__(self):
            return self
        def __exit__(self, *a):
            return False

    def fake(req, timeout=0):
        body = _json.loads(req.data.decode("utf-8"))
        params = body["params"]
        if params["service"] == "common":
            return _Resp(_json.dumps({"result": 7}).encode())
        model = params["args"][3]
        method = params["args"][4]
        key = (params["service"], method, model)
        return _Resp(_json.dumps({"result": table.get(key, [])}).encode())

    return fake


def test_odoo_kpi_bindings_and_counts(tmp_path, monkeypatch):
    import json as _json
    import urllib.request

    monkeypatch.setenv("GATEOS_CONSENT_PATH", str(tmp_path / "c.json"))
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    (tmp_path / ".config/gateos").mkdir(parents=True)
    (tmp_path / ".config/gateos/odoo.json").write_text(_json.dumps({
        "url": "http://odoo.local", "db": "gate", "login": "u",
        "api_key": "k"}))
    monkeypatch.setattr(urllib.request, "urlopen", _odoo_fake_urlopen({
        ("object", "search_count", "account.move"): 5,
        ("object", "search_count", "project.task"): 3,
    }))
    registry = build_registry("business", _odoo_doc())
    for pid in registry.providers:
        registry.consent(pid)
    result = registry.fetch("odoo-kpi", {})
    assert result.state is ProviderState.OK
    assert result.data["odoo"]["invoices"]["open"] == 5
    assert result.data["odoo"]["tasks"]["due"] == 3


def test_odoo_directory_items(tmp_path, monkeypatch):
    import json as _json
    import urllib.request

    monkeypatch.setenv("GATEOS_CONSENT_PATH", str(tmp_path / "c.json"))
    monkeypatch.setenv("GATEOS_USER_HOME", str(tmp_path))
    (tmp_path / ".config/gateos").mkdir(parents=True)
    (tmp_path / ".config/gateos/odoo.json").write_text(_json.dumps({
        "url": "http://odoo.local", "db": "gate", "login": "u",
        "api_key": "k"}))
    monkeypatch.setattr(urllib.request, "urlopen", _odoo_fake_urlopen({
        ("object", "search_read", "res.partner"): [
            {"name": "Acme", "function": "PM", "city": "Berlin",
             "email": "a@x"}],
    }))
    registry = build_registry("business", _odoo_doc())
    registry.consent("business-directory")
    result = registry.fetch("business-directory", {})
    assert result.state is ProviderState.OK
    assert result.data["items"][0]["label"]["en"] == "Acme"
    assert "PM" in result.data["items"][0]["sub"]
