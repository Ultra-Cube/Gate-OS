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

"""Static and stubbed checks for the dde-launcher noble build probe."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "dde-launcher-build.yml"
INSTALL = ROOT / "scripts" / "dde" / "install-build-deps.sh"
BUILD = ROOT / "scripts" / "dde" / "build-launcher.sh"
SCRIPTS = [INSTALL, BUILD]
def _git_bash() -> str | None:
    for cand in (r"C:\Program Files\Git\bin\bash.exe", r"C:\Program Files (x86)\Git\bin\bash.exe"):
        if os.path.exists(cand):
            return cand
    found = shutil.which("bash")
    if found and "system32" not in found.lower():
        return found
    return None
@pytest.mark.parametrize("path", [WORKFLOW, *SCRIPTS], ids=lambda p: p.name)
def test_exists_with_lf_endings(path: Path) -> None:
    assert path.is_file(), path
    assert b"\r" not in path.read_bytes(), f"{path.name} has CR characters"
@pytest.mark.parametrize("path", SCRIPTS, ids=lambda p: p.name)
def test_script_shebang_and_strict_mode(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env bash\n")
    assert "set -euo pipefail" in text
def test_workflow_is_read_only_and_pinned() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    assert re.search(r"^permissions:\n  contents: read\n", text, re.M)
    assert not re.search(r"(write|id-token)", text.split("jobs:")[0].split("permissions:")[1])
    for action in re.findall(r"uses:\s*(\S+)", text):
        assert action in {"actions/checkout@v7", "actions/upload-artifact@v7"}, action
    for trigger in ("workflow_dispatch", "pull_request", "schedule"):
        assert re.search(rf"^  {trigger}:", text, re.M), trigger
    assert "scripts/dde/**" in text
def test_workflow_references_fork_and_scripts() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "repository: Ultra-Cube/dde-launcher" in text
    assert "path: dde-launcher" in text
    assert "ubuntu-24.04" in text
    assert "scripts/dde/install-build-deps.sh" in text
    assert "scripts/dde/build-launcher.sh" in text
    assert "name: dde-launcher-noble-build" in text
def test_message_formats() -> None:
    install = INSTALL.read_text(encoding="utf-8")
    assert 'echo "GATEOS-DDE: missing-build-dep $pkg"' in install
    build = BUILD.read_text(encoding="utf-8")
    assert "GATEOS-DDE: build ok" in build
    assert "GATEOS-DDE: build failed" in build
    assert "-DCMAKE_BUILD_TYPE=Release" in build
    assert "dist/dde" in build
    assert "com|org" in build and "deepin" in build

def test_build_uses_legacy_dtk_target_compatibility() -> None:
    build = BUILD.read_text(encoding="utf-8")
    assert "CMAKE_PROJECT_INCLUDE=$DTK_COMPAT" in build
    assert "find_package(Dtk REQUIRED COMPONENTS Core Gui)" in build
    for target, library_variable in (
        ("Dtk::Core", "DtkCore_LIBRARIES"),
        ("Dtk::Gui", "DtkGui_LIBRARIES"),
    ):
        assert f"if(NOT TARGET {target})" in build
        assert f"add_library({target} INTERFACE IMPORTED)" in build
        assert library_variable in build

def test_scripts_bash_syntax() -> None:
    bash = _git_bash()
    if bash is None:
        pytest.skip("no usable bash")
    for path in SCRIPTS:
        res = subprocess.run([bash, "-n", path.as_posix()], capture_output=True, text=True)
        assert res.returncode == 0, res.stderr
def test_install_reports_missing_with_stubbed_apt(tmp_path: Path) -> None:
    bash = _git_bash()
    if bash is None:
        pytest.skip("no usable bash")
    cache = tmp_path / "apt-cache-stub"
    cache.write_text(
        '#!/usr/bin/env bash\n[ "$2" = "libdtkwidget-dev" ] && exit 100\nexit 0\n',
        encoding="utf-8", newline="\n")
    cache.chmod(0o755)
    apt = tmp_path / "apt-get-stub"
    apt.write_text('#!/usr/bin/env bash\necho "apt-get $*" >> "$STUB_LOG"\nexit 0\n',
                   encoding="utf-8", newline="\n")
    apt.chmod(0o755)
    log = tmp_path / "apt.log"
    env = dict(os.environ, GATEOS_APT_CACHE=cache.as_posix(), GATEOS_APT_GET=apt.as_posix(),
               GATEOS_SUDO="", STUB_LOG=log.as_posix())
    res = subprocess.run([bash, INSTALL.as_posix()], capture_output=True, text=True, env=env)
    assert res.returncode == 1, res.stdout + res.stderr
    lines = res.stdout.splitlines()
    assert "GATEOS-DDE: missing-build-dep libdtkwidget-dev" in lines
    assert sum(1 for x in lines if "missing-build-dep" in x) == 1
    installed = log.read_text(encoding="utf-8")
    assert "install -y" in installed
    assert "libdtkwidget-dev" not in installed
    assert "libdtkgui-dev" in installed
def test_install_succeeds_when_all_available(tmp_path: Path) -> None:
    bash = _git_bash()
    if bash is None:
        pytest.skip("no usable bash")
    stub = tmp_path / "ok-stub"
    stub.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8", newline="\n")
    stub.chmod(0o755)
    env = dict(os.environ, GATEOS_APT_CACHE=stub.as_posix(), GATEOS_APT_GET=stub.as_posix(),
               GATEOS_SUDO="")
    res = subprocess.run([bash, INSTALL.as_posix()], capture_output=True, text=True, env=env)
    assert res.returncode == 0, res.stdout + res.stderr
    assert "GATEOS-DDE: build deps ok" in res.stdout
