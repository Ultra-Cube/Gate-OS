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
"""Tests for the Gate Menu application launch service (GM-15)."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from gateos_manager.api.server import app
from gateos_manager.cli import main as cli_main
from gateos_manager.menu import launch

QML_DIR = Path("shell/gate-menu/plasmoid/io.gateos.menu/contents/ui")


@pytest.fixture()
def xdg(tmp_path, monkeypatch):
    home = tmp_path / "home"
    share = tmp_path / "share"
    for base in (home, share):
        (base / "applications").mkdir(parents=True)
    (home / "applications" / "user-app.desktop").write_text("[Desktop Entry]\n", encoding="utf-8")
    (share / "applications" / "org.kde.okular.desktop").write_text("[Desktop Entry]\n", encoding="utf-8")
    monkeypatch.setenv("XDG_DATA_HOME", str(home))
    monkeypatch.setenv("XDG_DATA_DIRS", str(share))
    monkeypatch.setenv("GATEOS_LAUNCH_DRYRUN", "1")
    return home, share


def _launchers(monkeypatch, available):
    monkeypatch.setattr(launch, "_which", lambda n: f"/usr/bin/{n}" if n in available else None)


def test_valid_id_resolves_from_data_dirs(xdg, monkeypatch):
    _launchers(monkeypatch, {"gio"})
    res = launch.launch_desktop_id("org.kde.okular.desktop")
    assert res["ok"] is True
    assert res["launcher"] == "gio"
    assert res["desktop_id"] == "org.kde.okular.desktop"
    assert res["error"] is None


def test_id_without_suffix_gets_suffix(xdg, monkeypatch):
    _launchers(monkeypatch, {"gio"})
    res = launch.launch_desktop_id("user-app")
    assert res["ok"] is True
    assert res["desktop_id"] == "user-app.desktop"


def test_data_home_wins_over_data_dirs(xdg, monkeypatch):
    home, share = xdg
    (share / "applications" / "user-app.desktop").write_text("x", encoding="utf-8")
    assert launch.resolve_desktop_file("user-app.desktop") == home / "applications" / "user-app.desktop"


@pytest.mark.parametrize(
    "bad",
    [
        "../etc/passwd.desktop",
        "a/b.desktop",
        "a\\b.desktop",
        "/usr/share/applications/org.kde.okular.desktop",
        "okular.desktop;rm -rf /",
        "ok ular.desktop",
        "okular.desktop && id",
        "$(id).desktop",
        ".hidden.desktop",
        "",
        "x" * 300 + ".desktop",
        None,
        42,
    ],
)
def test_malformed_ids_are_refused(xdg, monkeypatch, bad):
    _launchers(monkeypatch, {"gio"})
    res = launch.launch_desktop_id(bad)
    assert res["ok"] is False
    assert res["reason"] == "invalid"
    assert res["launcher"] is None


def test_unknown_id_is_not_found(xdg, monkeypatch):
    _launchers(monkeypatch, {"gio"})
    res = launch.launch_desktop_id("nope.desktop")
    assert res["ok"] is False
    assert res["reason"] == "not_found"


@pytest.mark.parametrize(
    ("available", "expected"),
    [
        ({"kioclient5", "gio", "gtk-launch"}, "kioclient5"),
        ({"gio", "gtk-launch"}, "gio"),
        ({"gtk-launch"}, "gtk-launch"),
    ],
)
def test_launcher_preference_order(xdg, monkeypatch, available, expected):
    _launchers(monkeypatch, available)
    assert launch.launch_desktop_id("user-app.desktop")["launcher"] == expected


def test_no_launcher_never_raises(xdg, monkeypatch):
    _launchers(monkeypatch, set())
    res = launch.launch_desktop_id("user-app.desktop")
    assert res["ok"] is False
    assert res["reason"] == "no_launcher"


def test_real_spawn_uses_fixed_argv_without_shell(xdg, monkeypatch):
    monkeypatch.delenv("GATEOS_LAUNCH_DRYRUN")
    _launchers(monkeypatch, {"kioclient5"})
    seen = {}

    def fake_popen(argv, **kw):
        seen["argv"] = argv
        seen["kw"] = kw

    monkeypatch.setattr(launch.subprocess, "Popen", fake_popen)
    res = launch.launch_desktop_id("user-app.desktop")
    assert res["ok"] is True
    assert res["reason"] == "started"
    assert seen["argv"][:2] == ["/usr/bin/kioclient5", "exec"]
    assert seen["argv"][2].endswith("user-app.desktop")
    assert isinstance(seen["argv"], list)
    assert seen["kw"].get("shell") is not True
    assert seen["kw"]["start_new_session"] is True


def test_gtk_launch_gets_id_not_path(xdg, monkeypatch):
    monkeypatch.delenv("GATEOS_LAUNCH_DRYRUN")
    _launchers(monkeypatch, {"gtk-launch"})
    seen = {}
    monkeypatch.setattr(launch.subprocess, "Popen", lambda argv, **kw: seen.setdefault("argv", argv))
    launch.launch_desktop_id("user-app.desktop")
    assert seen["argv"] == ["/usr/bin/gtk-launch", "user-app.desktop"]


def test_spawn_failure_never_raises(xdg, monkeypatch):
    monkeypatch.delenv("GATEOS_LAUNCH_DRYRUN")
    _launchers(monkeypatch, {"gio"})

    def boom(*a, **k):
        raise OSError("nope")

    monkeypatch.setattr(launch.subprocess, "Popen", boom)
    res = launch.launch_desktop_id("user-app.desktop")
    assert res["ok"] is False
    assert res["reason"] == "spawn_failed"


def test_relative_xdg_dirs_are_ignored(monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", "relative/home")
    monkeypatch.setenv("XDG_DATA_DIRS", "also/relative")
    assert all(p.is_absolute() for p in launch.application_dirs())


def test_audit_event_is_logged(xdg, monkeypatch):
    _launchers(monkeypatch, {"gio"})
    events = []
    monkeypatch.setattr(launch, "info", lambda msg, **f: events.append((msg, f)))
    launch.launch_desktop_id("user-app.desktop")
    assert events and events[0][0] == "menu.launch"
    assert events[0][1]["ok"] is True


# -- API ----------------------------------------------------------------------


def test_api_requires_auth(xdg):
    client = TestClient(app)
    r = client.post("/menu/launch", json={"desktop_id": "user-app.desktop"})
    assert r.status_code in (401, 403)


def test_api_400_404_200(xdg, monkeypatch, permissive_auth):
    _launchers(monkeypatch, {"gio"})
    client = TestClient(app)
    assert client.post("/menu/launch", json={"desktop_id": "../x.desktop"}).status_code == 400
    assert client.post("/menu/launch", json={"desktop_id": "nope.desktop"}).status_code == 404
    r = client.post("/menu/launch", json={"desktop_id": "user-app.desktop"})
    assert r.status_code == 200
    assert r.json()["ok"] is True
    assert r.json()["launcher"] == "gio"
    assert client.post("/menu/launch", json={}).status_code == 422


# -- CLI ----------------------------------------------------------------------


def test_cli_launch_ok(xdg, monkeypatch, capsys):
    _launchers(monkeypatch, {"gio"})
    assert cli_main(["menu", "launch", "user-app.desktop"]) == 0
    assert "user-app.desktop" in capsys.readouterr().out


def test_cli_launch_refused(xdg, monkeypatch, capsys):
    _launchers(monkeypatch, {"gio"})
    assert cli_main(["menu", "launch", "a/b.desktop"]) == 1
    assert "Launch failed" in capsys.readouterr().err


# -- QML static ---------------------------------------------------------------


def _handler_body() -> str:
    text = (QML_DIR / "main.qml").read_text(encoding="utf-8")
    m = re.search(r"onLaunchRequested:\s*function\s*\(desktopId\)\s*\{(.*?)\n\s{12}\}", text, re.S)
    assert m, "onLaunchRequested handler not found"
    return m.group(1)


def test_qml_handler_calls_launch_service_and_not_just_log():
    body = _handler_body()
    assert "launchDesktop(desktopId)" in body
    assert "TODO" not in body
    assert "console.log" not in body


def test_qml_client_validates_id_and_sends_no_command():
    text = (QML_DIR / "gatemenu" / "ControlApiClient.qml").read_text(encoding="utf-8")
    m = re.search(r"function launchDesktop\(desktopId\)\s*\{(.*?)\n    \}", text, re.S)
    assert m
    body = m.group(1)
    assert "[A-Za-z0-9][A-Za-z0-9._-]*" in body
    assert ".test(id)" in body
    assert "/menu/launch" in body
    assert "desktop_id" in body


def test_qml_has_no_executable_engine():
    for qml in QML_DIR.rglob("*.qml"):
        assert 'engine: "executable"' not in qml.read_text(encoding="utf-8")


def test_subprocess_module_is_not_shell(xdg):
    assert "shell=True" not in Path(launch.__file__).read_text(encoding="utf-8")
    assert subprocess is launch.subprocess
