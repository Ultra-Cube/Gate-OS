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

"""Read endpoints fail closed, and the API reports the real version."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

import gateos_manager
from gateos_manager.api.server import app


@pytest.mark.parametrize('path', ['/environments', '/environments/dev', '/metrics'])
def test_read_endpoints_deny_without_a_credential_when_enforcing(path, enforcing_auth):
    client = TestClient(app)
    assert client.get(path).status_code == 401


@pytest.mark.parametrize('path', ['/environments', '/metrics'])
def test_read_endpoints_accept_the_configured_token(path, enforcing_auth, monkeypatch):
    monkeypatch.setenv('GATEOS_API_TOKEN', 'reader-token')
    client = TestClient(app)
    assert client.get(path, headers={'x-token': 'reader-token'}).status_code == 200
    assert client.get(path, headers={'x-token': 'wrong'}).status_code == 401


def test_read_endpoints_are_open_only_under_the_explicit_opt_out(permissive_auth):
    assert TestClient(app).get('/environments').status_code == 200


def test_api_reports_the_package_version():
    assert app.version == gateos_manager.__version__
    assert app.openapi()['info']['version'] == gateos_manager.__version__
