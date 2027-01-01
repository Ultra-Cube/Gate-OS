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

"""The package, the API and pyproject.toml report one version."""
from __future__ import annotations

import re
from pathlib import Path

import gateos_manager


def _pyproject_version() -> str:
    text = Path('pyproject.toml').read_text(encoding='utf-8')
    match = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    assert match, 'pyproject.toml has no version'
    return match.group(1)


def test_fallback_matches_pyproject():
    assert gateos_manager._FALLBACK_VERSION == _pyproject_version()


def test_package_version_matches_pyproject():
    # Installed (editable or wheel) or source tree: either way, the same value.
    assert gateos_manager.__version__ == _pyproject_version()


def test_no_hard_coded_versions_remain_in_the_api():
    source = Path('gateos_manager/api/server.py').read_text(encoding='utf-8')
    assert 'version="0.0.3"' not in source
    assert '1.0.0-beta' not in Path('gateos_manager/__init__.py').read_text(encoding='utf-8')
