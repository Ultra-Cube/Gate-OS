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

"""The KWin graphics generator picks software compositing only without a GPU."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

GEN = Path('iso/config/includes.chroot/usr/lib/systemd/user-environment-generators/60-gateos-graphics')


def _bash():
    git_bash = Path(r'C:\Program Files\Git\bin\bash.exe')
    if git_bash.exists():
        return str(git_bash)
    found = shutil.which('bash')
    return found if found and 'System32' not in found else None


def test_generator_is_lf_and_posix_sh():
    data = GEN.read_bytes()
    assert b'\r' not in data
    assert data.startswith(b'#!/bin/sh\n')


@pytest.mark.skipif(_bash() is None, reason='no usable bash')
def test_without_a_render_node_it_selects_qpainter():
    if any(Path('/dev/dri').glob('renderD*')):
        pytest.skip('this host has a GPU render node')
    env = {k: v for k, v in os.environ.items() if k != 'KWIN_COMPOSE'}
    out = subprocess.run([_bash(), GEN.as_posix()], capture_output=True, text=True, env=env, timeout=30)
    assert out.returncode == 0
    assert out.stdout.strip() == 'KWIN_COMPOSE=Q'


@pytest.mark.skipif(_bash() is None, reason='no usable bash')
def test_a_user_choice_is_never_overridden():
    env = dict(os.environ, KWIN_COMPOSE='O2')
    out = subprocess.run([_bash(), GEN.as_posix()], capture_output=True, text=True, env=env, timeout=30)
    assert out.returncode == 0
    assert out.stdout == ''
