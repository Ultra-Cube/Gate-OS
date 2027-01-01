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

"""Tests for the releases-manifest.json contract (schemaVersion 1).

Covers:
  - fixture manifest validates against schemas/releases-manifest.schema.json
  - scripts/ci/gen-release-manifest.py asset classification
  - updater.check_for_update() manifest channel parsing (stable/beta/nightly,
    "no release yet" -> None, legacy GitHub fallback preserved)
  - updater.apply_update() manifest verification chain:
    payload sha256 via SHA256SUMS entry + Ed25519 sig over SHA256SUMS
"""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import urllib.error
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'tests' / 'fixtures' / 'releases-manifest.json'
SCHEMA = ROOT / 'schemas' / 'releases-manifest.schema.json'
GEN = ROOT / 'scripts' / 'ci' / 'gen-release-manifest.py'


def _load_gen():
    spec = importlib.util.spec_from_file_location('gen_release_manifest', GEN)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestSchema:
    def test_fixture_validates(self):
        jsonschema = pytest.importorskip('jsonschema')
        schema = json.loads(SCHEMA.read_text())
        data = json.loads(FIXTURE.read_text())
        jsonschema.validate(data, schema)

    def test_fixture_channels_shape(self):
        data = json.loads(FIXTURE.read_text())
        assert data['schemaVersion'] == 1
        assert set(data['channels']) == {'stable', 'beta', 'nightly'}
        assert data['channels']['stable']['version'] == '2.0.0'
        assert data['channels']['beta'] is None
        assert data['channels']['nightly'] is None


class TestGenerator:
    def test_classify(self):
        gen = _load_gen()
        assert gen.classify('gate-os-2.0.0-amd64.iso') == 'iso'
        assert gen.classify('SHA256SUMS') == 'checksums'
        assert gen.classify('SHA256SUMS.sig') == 'signature'
        assert gen.classify('x.iso.spdx.json') == 'sbom'
        assert gen.classify('releases-manifest.json') == 'manifest'
        assert gen.classify('random.bin') is None

    def test_build_asset_hashes_and_urls(self, tmp_path):
        gen = _load_gen()
        f = tmp_path / 'SHA256SUMS'
        f.write_bytes(b'abc  file.iso\n')
        asset = gen.build_asset(f, 'https://example.com/dl/v1', None)
        assert asset['kind'] == 'checksums'
        assert asset['sha256'] == hashlib.sha256(b'abc  file.iso\n').hexdigest()
        assert asset['size'] == len(b'abc  file.iso\n')
        assert asset['urls'] == [
            {'provider': 'github', 'url': 'https://example.com/dl/v1/SHA256SUMS'}
        ]

    def test_build_asset_mirror_urls(self, tmp_path):
        gen = _load_gen()
        f = tmp_path / 'x.iso'
        f.write_bytes(b'x')
        mirrors = {'x.iso': [{'provider': 'mirror', 'url': 'https://mirror/x.iso'}]}
        asset = gen.build_asset(f, 'https://gh/x.iso', mirrors)
        assert [u['provider'] for u in asset['urls']] == ['github', 'mirror']


def _manifest(version='9.9.9', channel='stable', channels=None):
    ch = (
        channels
        if channels is not None
        else {
            'stable': {
                'version': version,
                'codename': 'Test Gate',
                'releasedAt': '2026-12-04T00:00:00Z',
                'notesUrl': 'https://example.com/notes',
                'minUpgradeFrom': None,
                'securityFix': False,
                'tag': f'v{version}',
                'assets': [
                    {
                        'kind': 'iso',
                        'name': 'gate-os-9.9.9-amd64.iso',
                        'size': 10,
                        'sha256': '0' * 64,
                        'urls': [
                            {'provider': 'github', 'url': 'https://gh/iso'},
                            {'provider': 'mirror', 'url': 'https://mirror/iso'},
                        ],
                    },
                    {
                        'kind': 'checksums',
                        'name': 'SHA256SUMS',
                        'size': 5,
                        'sha256': '1' * 64,
                        'urls': [{'provider': 'github', 'url': 'https://gh/sums'}],
                    },
                    {
                        'kind': 'signature',
                        'name': 'SHA256SUMS.sig',
                        'size': 88,
                        'sha256': '2' * 64,
                        'urls': [{'provider': 'github', 'url': 'https://gh/sig'}],
                    },
                ],
            },
            'beta': None,
            'nightly': None,
        }
    )
    return {
        'schemaVersion': 1,
        'generatedAt': '2026-12-04T00:00:00Z',
        'channels': ch,
        'publicKeyFingerprint': 'sha256:' + '0' * 64,
    }


class TestCheckForUpdateManifest:
    def _patch_fetch(self, monkeypatch, payload):
        import gateos_manager.updater as upd

        monkeypatch.setattr(upd, '_fetch_json', lambda url, timeout: payload)
        monkeypatch.setenv('GATEOS_UPDATE_MANIFEST', 'https://feed/manifest.json')
        monkeypatch.delenv('GATEOS_UPDATE_FEED', raising=False)
        return upd

    def test_stable_channel_returns_release(self, monkeypatch):
        upd = self._patch_fetch(monkeypatch, _manifest())
        rel = upd.check_for_update()
        assert rel is not None
        assert rel.version == '9.9.9'
        assert rel.manifest_channel == 'stable'
        assert rel.download_url == 'https://gh/iso'
        assert rel.sha256_url == 'https://gh/sums'
        assert rel.sig_url == 'https://gh/sig'
        assert rel.asset_name == 'gate-os-9.9.9-amd64.iso'
        assert rel.signed_payload_name == 'SHA256SUMS'

    def test_empty_channel_is_no_release(self, monkeypatch):
        upd = self._patch_fetch(monkeypatch, _manifest())
        monkeypatch.setenv('GATEOS_UPDATE_CHANNEL', 'nightly')
        assert upd.check_for_update() is None

    def test_beta_channel_opt_in(self, monkeypatch):
        m = _manifest()
        m['channels']['beta'] = dict(m['channels']['stable'])
        m['channels']['beta']['version'] = '9.9.10-beta.1'
        upd = self._patch_fetch(monkeypatch, m)
        monkeypatch.setenv('GATEOS_UPDATE_CHANNEL', 'beta')
        rel = upd.check_for_update()
        assert rel is not None and rel.prerelease and rel.manifest_channel == 'beta'

    def test_not_newer_returns_none(self, monkeypatch):
        upd = self._patch_fetch(monkeypatch, _manifest(version='0.0.1'))
        assert upd.check_for_update() is None

    def test_unknown_channel_rejected(self, monkeypatch):
        upd = self._patch_fetch(monkeypatch, _manifest())
        monkeypatch.setenv('GATEOS_UPDATE_CHANNEL', 'canary')
        with pytest.raises(upd.UpdateError, match='Unknown update channel'):
            upd.check_for_update()

    def test_legacy_github_feed_still_works(self, monkeypatch):
        upd = self._patch_fetch(monkeypatch, _manifest())
        # Empty GATEOS_UPDATE_MANIFEST disables the manifest feed entirely.
        monkeypatch.setenv('GATEOS_UPDATE_MANIFEST', '')
        github = {
            'tag_name': 'v9.9.9',
            'prerelease': False,
            'body': 'notes',
            'assets': [
                {'name': 'gateos_9.9.9_amd64.deb', 'browser_download_url': 'https://gh/deb'},
                {
                    'name': 'gateos_9.9.9_amd64.deb.sha256',
                    'browser_download_url': 'https://gh/deb.sha256',
                },
                {
                    'name': 'gateos_9.9.9_amd64.deb.sig',
                    'browser_download_url': 'https://gh/deb.sig',
                },
            ],
        }
        monkeypatch.setattr(upd, '_fetch_json', lambda url, timeout: github)
        rel = upd.check_for_update()
        assert rel.manifest_channel is None
        assert rel.download_url == 'https://gh/deb'

    def test_manifest_feed_down_falls_back_to_github(self, monkeypatch):
        import gateos_manager.updater as upd

        calls = []

        def fake_fetch(url, timeout):
            calls.append(url)
            if 'manifest' in url:
                raise urllib.error.URLError('down')
            return {
                'tag_name': 'v9.9.9',
                'prerelease': False,
                'body': '',
                'assets': [{'name': 'a.deb', 'browser_download_url': 'https://gh/a.deb'}],
            }

        monkeypatch.setattr(upd, '_fetch_json', fake_fetch)
        monkeypatch.setenv('GATEOS_UPDATE_MANIFEST', 'https://feed/manifest.json')
        monkeypatch.delenv('GATEOS_UPDATE_FEED', raising=False)
        rel = upd.check_for_update()
        assert rel is not None and rel.download_url == 'https://gh/a.deb'


class _FakeResponse:
    def __init__(self, data: bytes):
        self._data = data

    def read(self):
        return self._data

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class TestApplyUpdateManifest:
    def test_manifest_chain_verifies(self, monkeypatch, tmp_path):
        """ISO sha256 checked via SHA256SUMS; sig verified over SHA256SUMS."""
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

        import gateos_manager.updater as upd

        priv = Ed25519PrivateKey.generate()
        pub = priv.public_key().public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        pub_path = tmp_path / 'signing.pub'
        pub_path.write_bytes(pub)

        payload = b'fake-iso-bytes'
        sums = f'{hashlib.sha256(payload).hexdigest()}  gate-os-9.9.9-amd64.iso\n'.encode()
        sig = base64.b64encode(priv.sign(sums)).decode()

        dest_dir = tmp_path / 'updates'
        monkeypatch.setattr(upd, '_DEFAULT_UPDATE_DIR', dest_dir)
        monkeypatch.setattr(upd, '_DEFAULT_UPDATE_PUBLIC_KEY', pub_path)
        monkeypatch.setattr(upd.posture, 'required', lambda k: True)

        def fake_urlretrieve(url, dest):
            Path(dest).write_bytes(payload)

        def fake_urlopen(url, timeout=5, **kw):
            if url == 'https://gh/sums':
                return _FakeResponse(sums)
            if url == 'https://gh/sig':
                return _FakeResponse(sig.encode())
            raise AssertionError(f'unexpected url {url}')

        monkeypatch.setattr('urllib.request.urlretrieve', fake_urlretrieve)
        monkeypatch.setattr('urllib.request.urlopen', fake_urlopen)

        rel = upd.ReleaseInfo(
            version='9.9.9',
            tag='v9.9.9',
            download_url='https://gh/iso',
            sha256_url='https://gh/sums',
            sig_url='https://gh/sig',
            prerelease=False,
            release_notes='',
            manifest_channel='stable',
            signed_payload_name='SHA256SUMS',
            asset_name='gate-os-9.9.9-amd64.iso',
        )
        upd.apply_update(rel)
        staged = dest_dir / 'gate-os-9.9.9-amd64.iso'
        assert staged.read_bytes() == payload
        assert (dest_dir / 'gate-os-9.9.9-amd64.iso.ready').exists()

    def test_manifest_bad_signature_rejected(self, monkeypatch, tmp_path):
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

        import gateos_manager.updater as upd

        priv = Ed25519PrivateKey.generate()
        other = Ed25519PrivateKey.generate()
        pub_path = tmp_path / 'signing.pub'
        pub_path.write_bytes(
            priv.public_key().public_bytes(
                serialization.Encoding.PEM,
                serialization.PublicFormat.SubjectPublicKeyInfo,
            )
        )

        payload = b'fake-iso-bytes'
        sums = f'{hashlib.sha256(payload).hexdigest()}  gate-os-9.9.9-amd64.iso\n'.encode()
        bad_sig = base64.b64encode(other.sign(sums)).decode()

        dest_dir = tmp_path / 'updates'
        monkeypatch.setattr(upd, '_DEFAULT_UPDATE_DIR', dest_dir)
        monkeypatch.setattr(upd, '_DEFAULT_UPDATE_PUBLIC_KEY', pub_path)
        monkeypatch.setattr(upd.posture, 'required', lambda k: True)
        monkeypatch.setattr(
            'urllib.request.urlretrieve', lambda url, dest: Path(dest).write_bytes(payload)
        )
        monkeypatch.setattr(
            'urllib.request.urlopen',
            lambda url, timeout=5, **kw: _FakeResponse(
                sums if url.endswith('sums') else bad_sig.encode()
            ),
        )

        rel = upd.ReleaseInfo(
            version='9.9.9',
            tag='v9.9.9',
            download_url='https://gh/iso',
            sha256_url='https://gh/sums',
            sig_url='https://gh/sig',
            prerelease=False,
            release_notes='',
            manifest_channel='stable',
            signed_payload_name='SHA256SUMS',
            asset_name='gate-os-9.9.9-amd64.iso',
        )
        with pytest.raises(upd.UpdateError, match='Ed25519'):
            upd.apply_update(rel)
        assert not (dest_dir / 'gate-os-9.9.9-amd64.iso').exists()
