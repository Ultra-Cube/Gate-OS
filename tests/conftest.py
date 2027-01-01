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

# Ensure project root is importable if editable install path resolution fails.
import os
import sys
from pathlib import Path

import pytest

root = Path(__file__).resolve().parents[1]
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

_AUTH_ENV = (
    'GATEOS_API_TOKEN',
    'GATEOS_API_TOKEN_FILE',
    'GATEOS_OIDC_ISSUER',
    'GATEOS_OIDC_CLIENT_ID',
    'GATEOS_SECURITY_ENFORCE',
)


@pytest.fixture
def permissive_auth(monkeypatch):
    """Run a test with API authentication deliberately disabled.

    Gate-OS fails closed by default: with no credential configured and the
    default enforcing posture, every request is denied. That is the whole point
    of the posture, so a test that wants the open behaviour has to ask for it
    explicitly — which also means nobody can mistake the open path for the
    default.
    """
    for name in _AUTH_ENV:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv('GATEOS_SECURITY_ENFORCE', '0')

    from gateos_manager.security import posture

    posture.reset_warnings()
    yield
    posture.reset_warnings()


@pytest.fixture
def enforcing_auth(monkeypatch):
    """Run a test under the shipped posture: enforcing, no credential set."""
    for name in _AUTH_ENV:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv('GATEOS_SECURITY_ENFORCE', '1')

    from gateos_manager.security import posture

    posture.reset_warnings()
    yield
    posture.reset_warnings()


@pytest.fixture(autouse=True)
def _isolate_posture_warnings():
    """Keep the warn-once memory from leaking between tests."""
    from gateos_manager.security import posture

    posture.reset_warnings()
    yield


def pytest_report_header(config):
    posture_env = os.getenv('GATEOS_SECURITY_ENFORCE', '<unset: enforcing>')
    return f'gate-os security posture: GATEOS_SECURITY_ENFORCE={posture_env}'


@pytest.fixture
def permissive_posture(monkeypatch):
    """Relax the security posture for a test that exercises a legacy path.

    Gate-OS enforces by default, so controls that used to be inert — update
    signature verification, plugin signatures, container isolation — now
    refuse rather than shrug. A test that wants the old lenient behaviour has
    to say so, which keeps the strict path as the one nobody can forget.
    """
    monkeypatch.setenv('GATEOS_SECURITY_ENFORCE', '0')

    from gateos_manager.security import posture

    posture.reset_warnings()
    yield
    posture.reset_warnings()
