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

"""Gate Menu ISO packaging: staging script, chroot hook, Plasma 5.27 compatibility."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PLASMOID_ID = "io.gateos.menu"
PLASMOID_SRC = ROOT / "shell" / "gate-menu" / "plasmoid" / PLASMOID_ID
STAGE_SCRIPT = ROOT / "iso" / "stage-gate-menu.sh"
HOOK = ROOT / "iso" / "config" / "hooks" / "0110-gate-menu.chroot"
SKEL = ROOT / "iso" / "config" / "includes.chroot" / "etc" / "skel"
SEED = ROOT / "iso" / "config" / "includes.chroot" / "usr" / "share" / "gateos" / "gate-menu-seed.sh"
SESSION_ENV = SKEL / ".config" / "plasma-workspace" / "env" / "90-gateos-menu.sh"
DESKTOP = SKEL / ".config" / "autostart" / "gateos-gate-menu-seed.desktop"

# noble ships Plasma 5.27 on Qt 5.15: these are the highest module versions it has.
MAX_VERSION = {
    "QtQuick": (2, 15),
    "QtQuick.Controls": (2, 15),
    # Ships in qml-module-qtquick-controls2, the same package as QtQuick.Controls:
    # Qt's own Default style imports it for IconLabel. Needed because the
    # org.kde.desktop style paints a Button's label in its background, so a
    # button with a custom background needs an explicit IconLabel content item.
    "QtQuick.Controls.impl": (2, 15),
    "QtQuick.Layouts": (1, 15),
    "QtQuick.Window": (2, 15),
    "QtQml": (2, 15),
    "org.kde.plasma.plasmoid": (2, 0),
    "org.kde.plasma.core": (2, 0),
}
ALLOWED_UNVERSIONED = {"gatemenu"}  # relative directory import written as a string


def _find_bash() -> str | None:
    if os.name == "nt":
        git = Path(r"C:\Program Files\Git\bin\bash.exe")
        if git.exists():
            return str(git)
        found = shutil.which("bash")
        # System32\bash.exe is the WSL launcher, which does not understand C:/ paths.
        if found and "system32" not in found.lower():
            return found
        return None
    return shutil.which("bash")


BASH = _find_bash()
needs_bash = pytest.mark.skipif(BASH is None, reason="bash not available")


def _posix(p: Path) -> str:
    return p.as_posix()


@pytest.fixture(scope="module")
def staged(tmp_path_factory) -> Path:
    if BASH is None:
        pytest.skip("bash not available")
    dest = tmp_path_factory.mktemp("includes-chroot")
    result = subprocess.run(
        [BASH, _posix(STAGE_SCRIPT), _posix(ROOT), _posix(dest)],
        capture_output=True, text=True, timeout=120,
    )
    assert result.returncode == 0, result.stderr
    return dest


@needs_bash
def test_stage_builds_expected_tree(staged: Path) -> None:
    plasmoid = staged / "usr/share/plasma/plasmoids" / PLASMOID_ID
    assert (plasmoid / "metadata.json").is_file()
    assert (plasmoid / "contents/ui/main.qml").is_file()
    assert (plasmoid / "contents/ui/gatemenu/GateMenu.qml").is_file()
    menus = sorted(p.parent.name for p in (staged / "usr/share/gateos/menus").glob("*/menu.json"))
    assert menus == sorted(p.parent.name for p in (ROOT / "menus").glob("*/menu.json"))
    assert "everyday" in menus
    icons = {p.name for p in (staged / "usr/share/gateos/icons").glob("*.svg")}
    assert icons == {p.name for p in (ROOT / "assets/icons/svg").glob("*.svg")}
    assert "menu.svg" in icons
    # The shim resolves ../icons/menu.svg relative to contents/ui.
    assert (plasmoid / "contents/icons/menu.svg").is_file()


@needs_bash
def test_stage_is_repeatable(staged: Path, tmp_path: Path) -> None:
    result = subprocess.run(
        [BASH, _posix(STAGE_SCRIPT), _posix(ROOT), _posix(staged)],
        capture_output=True, text=True, timeout=120,
    )
    assert result.returncode == 0, result.stderr


@needs_bash
def test_stage_fails_clearly_when_source_missing(tmp_path: Path) -> None:
    fake_root = tmp_path / "repo"
    fake_root.mkdir()
    result = subprocess.run(
        [BASH, _posix(STAGE_SCRIPT), _posix(fake_root), _posix(tmp_path / "out")],
        capture_output=True, text=True, timeout=60,
    )
    assert result.returncode != 0
    assert "plasmoid source missing" in result.stderr


@needs_bash
def test_stage_requires_two_arguments() -> None:
    result = subprocess.run([BASH, _posix(STAGE_SCRIPT)], capture_output=True, text=True, timeout=30)
    assert result.returncode != 0
    assert "usage" in result.stderr


def test_metadata_is_plasma_5_compatible_json() -> None:
    meta = json.loads((PLASMOID_SRC / "metadata.json").read_text(encoding="utf-8"))
    assert meta["KPlugin"]["Id"] == PLASMOID_ID
    assert meta["KPackageStructure"] == "Plasma/Applet"
    assert meta["X-Plasma-API"] == "declarativeappletscript"
    # Plasma 6 would say "6.0"; noble's plasma 5.27 does not understand that.
    assert not str(meta["X-Plasma-API-Minimum-Version"]).startswith("6")
    assert (PLASMOID_SRC / "contents" / meta["X-Plasma-MainScript"]).is_file()


def _qml_files() -> list[Path]:
    return sorted(PLASMOID_SRC.rglob("*.qml"))


def test_qml_files_exist() -> None:
    assert len(_qml_files()) >= 9


def test_qml_imports_only_versions_the_iso_ships() -> None:
    pattern = re.compile(r"^\s*import\s+([A-Za-z_][\w.]*)(?:\s+(\d+)\.(\d+))?", re.MULTILINE)
    for qml in _qml_files():
        text = qml.read_text(encoding="utf-8")
        for module, major, minor in pattern.findall(text):
            if module not in MAX_VERSION:
                pytest.fail(f"{qml.name}: imports {module}, which the ISO does not provide")
            assert major, f"{qml.name}: 'import {module}' has no version (Plasma 5.27 needs one)"
            assert (int(major), int(minor)) <= MAX_VERSION[module], (
                f"{qml.name}: import {module} {major}.{minor} is newer than the ISO ships"
            )


def test_no_plasma_6_only_api_in_shim() -> None:
    main = (PLASMOID_SRC / "contents/ui/main.qml").read_text(encoding="utf-8")
    assert not re.search(r"^\s*PlasmoidItem\b", main, re.MULTILINE)
    assert "org.kde.plasma.plasmoid 2.0" in main


def test_menu_root_matches_staged_location() -> None:
    for name in ("GateMenu.qml", "MenuStore.qml"):
        text = (PLASMOID_SRC / "contents/ui/gatemenu" / name).read_text(encoding="utf-8")
        assert "file:///usr/share/gateos/menus/" in text


def _packaging_files() -> list[Path]:
    files = [STAGE_SCRIPT, HOOK, SEED, SESSION_ENV, DESKTOP]
    files += [p for p in PLASMOID_SRC.rglob("*") if p.is_file()]
    return files


def test_packaging_files_have_lf_endings() -> None:
    for path in _packaging_files():
        assert path.is_file(), path
        assert b"\r" not in path.read_bytes(), f"{path} has CR characters"


@needs_bash
def test_scripts_are_syntactically_valid() -> None:
    for path in (STAGE_SCRIPT, HOOK, SEED, SESSION_ENV):
        result = subprocess.run([BASH, "-n", _posix(path)], capture_output=True, text=True, timeout=30)
        assert result.returncode == 0, f"{path}: {result.stderr}"


def test_hook_is_posix_sh_and_fails_on_missing_plasmoid() -> None:
    text = HOOK.read_text(encoding="utf-8")
    assert text.startswith("#!/bin/sh\n")
    assert "set -eu" in text
    assert "bash" not in text.split("\n", 1)[0]
    assert f"PLASMOID_ID={PLASMOID_ID}" in text
    assert "QML_XHR_ALLOW_FILE_READ=1" in text
    assert "90-gateos-menu.conf" in text
    assert "GM-05" in text
    assert re.search(r"metadata\.json.*\|\| fail", text)
    assert re.search(r"main\.qml.*\|\| fail", text)


def test_seed_autostart_points_at_shipped_script() -> None:
    desktop = DESKTOP.read_text(encoding="utf-8")
    assert "Exec=/bin/sh /usr/share/gateos/gate-menu-seed.sh" in desktop
    assert PLASMOID_ID in SEED.read_text(encoding="utf-8")


def test_build_script_header() -> None:
    first = STAGE_SCRIPT.read_text(encoding="utf-8").splitlines()[0]
    assert first == "#!/usr/bin/env bash"
    assert "set -euo pipefail" in STAGE_SCRIPT.read_text(encoding="utf-8")