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

"""Static checks for the non-gating Gate Menu runtime probe."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
INC = ROOT / "iso" / "config" / "includes.chroot"
PROBE = INC / "usr" / "lib" / "gateos" / "gate-menu-probe.sh"
AUTOSTART = INC / "etc" / "xdg" / "autostart" / "gateos-gate-menu-probe.desktop"
RELAY = INC / "usr" / "lib" / "systemd" / "system" / "gateos-gate-menu-relay.service"
FILES = [PROBE, AUTOSTART, RELAY]


def _git_bash() -> str | None:
    for cand in (r"C:\Program Files\Git\bin\bash.exe", r"C:\Program Files (x86)\Git\bin\bash.exe"):
        if os.path.exists(cand):
            return cand
    found = shutil.which("bash")
    if found and "system32" not in found.lower():
        return found
    return None


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_exists_with_lf_endings(path: Path) -> None:
    assert path.is_file(), path
    assert b"\r" not in path.read_bytes(), f"{path.name} has CR characters"


def test_probe_bash_syntax() -> None:
    bash = _git_bash()
    if bash is None:
        pytest.skip("no usable bash")
    res = subprocess.run([bash, "-n", PROBE.as_posix()], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr


def test_autostart_exec_points_at_existing_script() -> None:
    m = re.search(r"^Exec=(\S+)", AUTOSTART.read_text(encoding="utf-8"), re.M)
    assert m, "no Exec= line"
    assert INC / m.group(1).lstrip("/") == PROBE
    assert PROBE.is_file()


def test_relay_unit_is_diagnostic_only() -> None:
    text = RELAY.read_text(encoding="utf-8")
    assert "gateos-gate-menu" in text
    assert "/dev/ttyS0" in text
    assert "ConditionPathExists=/dev/ttyS0" in text


def test_probe_emits_the_five_documented_line_kinds() -> None:
    text = PROBE.read_text(encoding="utf-8")
    kinds = re.findall(r'^\s*say "GATEOS-MENU: ([a-z-]+)', text, re.M)
    # qml-errors is said from two branches (with and without a first message).
    assert list(dict.fromkeys(kinds)) == [
        "installed", "plasmashell", "in-panel", "menus", "qml-errors", "shortcut",
    ]
    assert "GATEOS-BOOT" not in text and "GATEOS-CI-OK" not in text

def test_probe_never_exits_nonzero() -> None:
    text = PROBE.read_text(encoding="utf-8")
    codes = re.findall(r"^\s*exit\s+(\S+)", text, re.M)
    assert codes and all(c == "0" for c in codes), codes
    assert not re.search(r"\bset\s+-[a-z]*e", text)
    assert text.rstrip().endswith("exit 0")


@pytest.mark.skipif(_git_bash() is None, reason="no usable bash")
def test_probe_runs_and_emits_five_lines(tmp_path: Path) -> None:
    plasmoid = tmp_path / "io.gateos.menu"
    plasmoid.mkdir()
    (plasmoid / "metadata.json").write_text("{}", encoding="utf-8")
    menus = tmp_path / "menus" / "everyday"
    menus.mkdir(parents=True)
    (menus / "menu.json").write_text("{}", encoding="utf-8")
    serial = tmp_path / "serial.log"
    serial.write_text("", encoding="utf-8")
    env = dict(
        os.environ,
        GATEOS_MENU_PLASMOID_DIR=plasmoid.as_posix(),
        GATEOS_MENU_MENUS_DIR=(tmp_path / "menus").as_posix(),
        GATEOS_MENU_SERIAL=serial.as_posix(),
        GATEOS_MENU_WAIT="0",
    )
    res = subprocess.run(
        [_git_bash(), PROBE.as_posix()], capture_output=True, text=True, env=env, timeout=60
    )
    assert res.returncode == 0
    lines = [ln.strip() for ln in serial.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert [ln.split(" ")[1] for ln in lines] == [
        "installed", "plasmashell", "in-panel", "menus", "qml-errors", "shortcut",
    ]
    assert lines[0] == "GATEOS-MENU: installed yes"
    assert lines[3] == "GATEOS-MENU: menus 1"

def _run_probe_with_log(tmp_path: Path, log_text: str) -> list[str]:
    plasmoid = tmp_path / "io.gateos.menu"
    plasmoid.mkdir()
    (plasmoid / "metadata.json").write_text("{}", encoding="utf-8")
    log = tmp_path / "plasmashell.log"
    log.write_text(log_text, encoding="utf-8")
    serial = tmp_path / "serial.log"
    serial.write_text("", encoding="utf-8")
    env = dict(
        os.environ,
        GATEOS_MENU_PLASMOID_DIR=plasmoid.as_posix(),
        GATEOS_MENU_MENUS_DIR=(tmp_path / "menus").as_posix(),
        GATEOS_MENU_SERIAL=serial.as_posix(),
        GATEOS_MENU_WAIT="0",
        GATEOS_MENU_LOG_FILES=log.as_posix(),
    )
    res = subprocess.run(
        [_git_bash(), PROBE.as_posix()], capture_output=True, text=True, env=env, timeout=60
    )
    assert res.returncode == 0
    return [ln.strip() for ln in serial.read_text(encoding="utf-8").splitlines() if ln.strip()]


@pytest.mark.skipif(_git_bash() is None, reason="no usable bash")
def test_qml_errors_zero_when_log_is_clean(tmp_path: Path) -> None:
    lines = _run_probe_with_log(
        tmp_path,
        "kf.plasma.quick: Applet loaded\n"
        # Unrelated Plasma noise must not count.
        "file:///usr/share/plasma/plasmoids/org.kde.plasma.kickoff/contents/ui/main.qml:12: TypeError: x\n",
    )
    assert lines[-2] == "GATEOS-MENU: qml-errors 0"
    assert lines[-1] == "GATEOS-MENU: shortcut unknown"


@pytest.mark.skipif(_git_bash() is None, reason="no usable bash")
def test_qml_errors_counts_lines_naming_the_plasmoid(tmp_path: Path) -> None:
    lines = _run_probe_with_log(
        tmp_path,
        "file:///usr/share/plasma/plasmoids/io.gateos.menu/contents/ui/main.qml:7:1: "
        "module \"org.kde.plasma.plasmoid\" version 3.0 is not installed\n"
        "file:///usr/share/plasma/plasmoids/io.gateos.menu/contents/ui/gatemenu/MenuTile.qml:40: "
        "ReferenceError: palette is not defined\n",
    )
    last = lines[-2]
    assert last.startswith("GATEOS-MENU: qml-errors 2 ")
    assert "contents/ui/main.qml:7:1" in last
