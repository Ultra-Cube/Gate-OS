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

"""An update must not be staged for installation unverified.

docs/review/CODE-REVIEW.md found that GATEOS_UPDATE_REQUIRE_VERIFY appeared in
no unit file, no packaging script and no workflow, so the signature check was
never on. Verification now follows the security posture, which is enforcing
unless an operator turns it off. These tests pin that.
"""
from __future__ import annotations

import pytest

import gateos_manager.updater as _upd


def _update_error():
    # Other test modules importlib.reload() the updater, which creates a new
    # UpdateError class. Resolve it at call time so the identity always matches.
    return _upd.UpdateError


def _release(**overrides):
    fields = {
        'version': '2.0.0',
        'tag': 'v2.0.0',
        'download_url': 'https://example.invalid/gateos-2.0.0.deb',
        'sha256_url': '',
        'sig_url': '',
        'prerelease': False,
        'release_notes': '',
    }
    fields.update(overrides)
    return _upd.ReleaseInfo(**fields)


class TestEnforcingPosture:
    def test_refuses_an_update_with_no_checksum_manifest(self, monkeypatch, tmp_path):
        monkeypatch.setenv('GATEOS_SECURITY_ENFORCE', '1')
        monkeypatch.setattr(
            'gateos_manager.updater._DEFAULT_UPDATE_DIR', tmp_path, raising=False
        )
        with pytest.raises(_update_error(), match='SHA-256'):
            _upd.apply_update(_release(), dry_run=False)
        assert list(tmp_path.glob('*.ready')) == []
        assert list(tmp_path.glob('*.deb')) == []

    def test_refuses_an_update_with_no_signature(self, monkeypatch, tmp_path):
        monkeypatch.setenv('GATEOS_SECURITY_ENFORCE', '1')
        monkeypatch.setattr(
            'gateos_manager.updater._DEFAULT_UPDATE_DIR', tmp_path, raising=False
        )
        with pytest.raises(_update_error(), match='[Ss]ignature'):
            _upd.apply_update(
                _release(sha256_url='https://example.invalid/gateos.deb.sha256'),
                dry_run=False,
            )
        assert list(tmp_path.glob('*.ready')) == []

    def test_an_explicit_opt_out_is_required_to_skip_verification(self, monkeypatch):
        """The relaxed path still exists; it just cannot be reached by accident."""
        from gateos_manager.security import posture

        monkeypatch.delenv('GATEOS_SECURITY_ENFORCE', raising=False)
        monkeypatch.delenv('GATEOS_UPDATE_REQUIRE_VERIFY', raising=False)
        assert posture.required('GATEOS_UPDATE_REQUIRE_VERIFY') is True

        monkeypatch.setenv('GATEOS_SECURITY_ENFORCE', '0')
        assert posture.required('GATEOS_UPDATE_REQUIRE_VERIFY') is False

        # An explicit per-control switch still wins over the posture.
        monkeypatch.setenv('GATEOS_UPDATE_REQUIRE_VERIFY', '1')
        assert posture.required('GATEOS_UPDATE_REQUIRE_VERIFY') is True


class TestDropInTarget:
    def test_the_drop_in_names_the_unit_that_actually_exists(self):
        """`gateos-api.service` is the only unit the image installs.

        The updater used to write its drop-in to
        /etc/systemd/system/gateos-manager.service.d, a directory for a unit
        that exists nowhere in the repository, so the staged update was never
        applied by anything.
        """
        from pathlib import Path

        import gateos_manager.updater as updater

        source = Path(updater.__file__).read_text(encoding='utf-8')
        assert 'gateos-api.service.d' in source
        assert 'gateos-manager.service.d' not in source
