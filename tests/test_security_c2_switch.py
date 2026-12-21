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

"""The switch path must refuse unsigned and unpinned manifests by default.

docs/review/CODE-REVIEW.md found GATEOS_REQUIRE_MANIFEST_SIGNATURES and
GATEOS_REQUIRE_DIGESTS set nowhere, so switch_environment() loaded any
manifest it was handed. Both checks now follow the security posture.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from gateos_manager.switch.orchestrator import SwitchError, switch_environment

SCHEMA = Path('docs/architecture/schemas/environment-manifest.schema.yaml')


@pytest.fixture
def manifests(tmp_path):
    d = tmp_path / 'manifests'
    d.mkdir()
    (d / 'dev.yaml').write_text(Path('examples/environments/dev.yaml').read_text())
    return d


def test_mutable_image_tag_is_refused_by_default(manifests, monkeypatch):
    monkeypatch.delenv('GATEOS_SECURITY_ENFORCE', raising=False)
    monkeypatch.delenv('GATEOS_REQUIRE_DIGESTS', raising=False)
    with pytest.raises(SwitchError) as excinfo:
        switch_environment('dev', SCHEMA, manifests_dir=manifests)
    message = str(excinfo.value)
    # The message has to be actionable: which image, and how to fix it.
    assert 'ghcr.io/ultra-cube/dev-suite:1.0.0' in message
    assert '@sha256:' in message


def test_unsigned_manifest_is_refused_by_default(manifests, monkeypatch):
    monkeypatch.delenv('GATEOS_SECURITY_ENFORCE', raising=False)
    monkeypatch.setenv('GATEOS_REQUIRE_DIGESTS', '0')
    monkeypatch.delenv('GATEOS_REQUIRE_MANIFEST_SIGNATURES', raising=False)
    with pytest.raises(SwitchError, match='signature required for dev.yaml'):
        switch_environment('dev', SCHEMA, manifests_dir=manifests)


def test_explicit_opt_out_allows_switching(manifests, monkeypatch):
    """The relaxed path exists for development; it just has to be asked for."""
    monkeypatch.setenv('GATEOS_SECURITY_ENFORCE', '0')
    monkeypatch.setenv('GATEOS_CONTAINER_DRY_RUN', '1')
    monkeypatch.setenv('GATEOS_PROFILE_DRY_RUN', '1')
    result = switch_environment('dev', SCHEMA, manifests_dir=manifests)
    assert result['status'] == 'success'


def test_a_single_control_can_be_relaxed_without_the_others(manifests, monkeypatch):
    monkeypatch.delenv('GATEOS_SECURITY_ENFORCE', raising=False)
    monkeypatch.setenv('GATEOS_REQUIRE_DIGESTS', '0')
    monkeypatch.setenv('GATEOS_REQUIRE_MANIFEST_SIGNATURES', '0')
    monkeypatch.setenv('GATEOS_CONTAINER_DRY_RUN', '1')
    monkeypatch.setenv('GATEOS_PROFILE_DRY_RUN', '1')
    assert switch_environment('dev', SCHEMA, manifests_dir=manifests)['status'] == 'success'
