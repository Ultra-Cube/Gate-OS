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

"""Signed update detection, compatibility, staging, apply and rollback.

No real network: ``updates._http_get`` / ``_http_download`` are replaced by a
fake internet (``update_helpers.World``). Signatures are real Ed25519.
"""

from __future__ import annotations

import importlib
import json
import os
import shutil
import sys
from pathlib import Path

import pytest
from update_helpers import (
    BASE,
    ISO_BYTES,
    MANIFEST_URL,
    NOW,
    World,
    entry,
    fp,
    later,
    manifest_bytes,
    new_key,
    sign,
    write_pub,
)

from gateos_manager import updates

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def env(tmp_path, monkeypatch):
    # Other test modules importlib.reload() gateos_manager.updater, which makes a new
    # UpdateError class; re-bind the subclasses defined in updates.py to it.
    importlib.reload(updates)
    for name in (
        'GATEOS_UPDATE_MODE',
        'GATEOS_UPDATE_CHANNEL',
        'GATEOS_UPDATE_DISABLE',
        'GATEOS_UPDATE_APPLY_HOOK',
        'GATEOS_UPDATE_INHIBIT_DIR',
        'GATEOS_OS_RELEASE',
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv('GATEOS_UPDATE_STATE_DIR', str(tmp_path / 'state'))
    monkeypatch.setenv('GATEOS_UPDATE_DIR', str(tmp_path / 'cache'))
    monkeypatch.setenv('GATEOS_UPDATE_MANIFEST', MANIFEST_URL)
    monkeypatch.setenv('GATEOS_UPDATE_RELEASE_KEY', str(tmp_path / 'absent.pub'))
    monkeypatch.setenv('GATEOS_UPDATE_INHIBIT_DIR', str(tmp_path / 'inhibit.d'))
    key = new_key()
    write_pub(tmp_path / 'signing.pub', key)
    monkeypatch.setenv('GATEOS_UPDATE_PUBLIC_KEY', str(tmp_path / 'signing.pub'))
    world = World(key)
    monkeypatch.setattr(updates, '_http_get', world.get)
    monkeypatch.setattr(updates, '_http_download', world.download)
    world.tmp = tmp_path
    return world


def publish_stable(world, version='2.0.0', **over):
    e, net = entry(version, key=world.key, **over)
    world.files.update(net)
    world.publish({'stable': e, 'beta': None, 'nightly': None})
    return e


# ----------------------------------------------------------------- manifest


def test_verify_real_published_manifest_with_release_key():
    """The bytes on origin/release-manifest verify against docs/security/release-key.pub."""
    raw = (ROOT / 'tests/fixtures/live-beta-manifest.json').read_bytes()
    sig = (ROOT / 'tests/fixtures/live-beta-manifest.json.sig').read_text()
    keys = updates._load_public_keys([ROOT / 'docs/security/release-key.pub'])
    vm = updates.verify_manifest(raw, sig, keys=keys, now=NOW)
    assert vm.data['channels']['beta']['version'] == '2.0.0-alpha.2'
    assert vm.fingerprint.startswith('sha256:')


def test_live_manifest_rejected_by_wrong_key():
    raw = (ROOT / 'tests/fixtures/live-beta-manifest.json').read_bytes()
    sig = (ROOT / 'tests/fixtures/live-beta-manifest.json.sig').read_text()
    keys = updates._load_public_keys([ROOT / 'keys/signing.pub'])
    with pytest.raises(updates.ManifestRejected) as exc:
        updates.verify_manifest(raw, sig, keys=keys)
    assert exc.value.code == 'unknown-key'  # it names a different fingerprint


def test_image_ships_the_release_key_the_manifest_is_signed_with():
    shipped = (ROOT / 'iso/config/includes.chroot/etc/gateos/keys/release.pub').read_text()
    assert shipped.replace('\r\n', '\n') == (ROOT / 'docs/security/release-key.pub').read_text().replace('\r\n', '\n')


def test_verify_manifest_ok_with_comment_lines(env):
    raw = manifest_bytes(env.key)
    vm = updates.verify_manifest(raw, sign(env.key, raw))
    assert vm.fingerprint == fp(env.key)


@pytest.mark.parametrize('sig', [None, '', '   \n'])
def test_unsigned_rejected(env, sig):
    with pytest.raises(updates.ManifestRejected) as exc:
        updates.verify_manifest(manifest_bytes(env.key), sig)
    assert exc.value.code == 'unsigned'


def test_no_trusted_key_rejected(env, monkeypatch):
    monkeypatch.setenv('GATEOS_UPDATE_PUBLIC_KEY', str(env.tmp / 'nope.pub'))
    raw = manifest_bytes(env.key)
    with pytest.raises(updates.ManifestRejected) as exc:
        updates.verify_manifest(raw, sign(env.key, raw))
    assert exc.value.code == 'no-trusted-key'


def test_unknown_key_rejected(env):
    other = new_key()
    raw = manifest_bytes(other)
    with pytest.raises(updates.ManifestRejected) as exc:
        updates.verify_manifest(raw, sign(other, raw))
    assert exc.value.code == 'unknown-key'


def test_tampered_manifest_rejected(env):
    raw = manifest_bytes(env.key)
    sig = sign(env.key, raw)
    with pytest.raises(updates.ManifestRejected) as exc:
        updates.verify_manifest(raw.replace(b'2026-12-19', b'2026-12-18'), sig)
    assert exc.value.code == 'bad-signature'


def test_bad_base64_signature_rejected(env):
    with pytest.raises(updates.ManifestRejected) as exc:
        updates.verify_manifest(manifest_bytes(env.key), '!!!not base64!!!')
    assert exc.value.code == 'bad-signature'


def test_expired_manifest_rejected_and_boundary(env):
    raw = manifest_bytes(env.key, expires='2026-12-20T12:00:00Z')
    sig = sign(env.key, raw)
    with pytest.raises(updates.ManifestRejected) as exc:
        updates.verify_manifest(raw, sig, now=NOW)  # exactly at expiry
    assert exc.value.code == 'expired'
    ok = manifest_bytes(env.key, expires='2026-12-20T12:00:01Z')
    updates.verify_manifest(ok, sign(env.key, ok), now=NOW)


def test_expiry_can_be_skipped_for_staged_reverification(env):
    raw = manifest_bytes(env.key, expires='2020-01-01T00:00:00Z')
    updates.verify_manifest(raw, sign(env.key, raw), check_expiry=False)


def test_expires_at_must_be_timestamp(env):
    raw = manifest_bytes(env.key, expires='soon')
    with pytest.raises(updates.ManifestRejected) as exc:
        updates.verify_manifest(raw, sign(env.key, raw))
    assert exc.value.code == 'malformed'


@pytest.mark.parametrize('body', [b'not json', b'[1,2]', b'{"schemaVersion": 2, "channels": {}}', b'{"schemaVersion": 1}'])
def test_authentic_but_malformed_manifest_rejected(env, body):
    with pytest.raises(updates.ManifestRejected) as exc:
        updates.verify_manifest(body, sign(env.key, body))
    assert exc.value.code == 'malformed'


def test_fingerprint_must_match_signer(env):
    raw = manifest_bytes(env.key, publicKeyFingerprint='sha256:' + '0' * 64)
    with pytest.raises(updates.ManifestRejected) as exc:
        updates.verify_manifest(raw, sign(env.key, raw))
    assert exc.value.code == 'unknown-key'


def test_missing_fingerprint_tolerated_when_signature_verifies(env):
    raw = manifest_bytes(env.key, fingerprint=False)
    assert updates.verify_manifest(raw, sign(env.key, raw)).fingerprint == fp(env.key)


def test_non_ed25519_and_garbage_keys_ignored(env):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec

    ecpem = ec.generate_private_key(ec.SECP256R1()).public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    (env.tmp / 'ec.pub').write_bytes(ecpem)
    (env.tmp / 'junk.pub').write_text('-----BEGIN PUBLIC KEY-----\nnope\n-----END PUBLIC KEY-----\n')
    keys = updates._load_public_keys([env.tmp / 'ec.pub', env.tmp / 'junk.pub', env.tmp / 'signing.pub'])
    assert len(keys) == 1


# ------------------------------------------------------------- compatibility


def _compat(entry_, installed='1.5.0', channel='stable', **kw):
    return updates.evaluate_compat(entry_, channel, installed, **kw)


def test_compat_ok_lists_checks():
    c = _compat({'compat': {'arch': ['amd64'], 'minPython': '3.10', 'api': 1, 'os': ['ubuntu-24.04']}},
                arch='amd64', python=(3, 12), os_id='ubuntu-24.04')
    assert c.ok and {'channel', 'arch', 'python', 'api', 'os'} <= set(c.checks)


@pytest.mark.parametrize(
    ('entry_', 'installed', 'kw', 'needle'),
    [
        ({'channel': 'beta'}, '1.0.0', {}, 'built for channel beta'),
        ({'minUpgradeFrom': '1.3.0'}, '1.2.0', {}, 'upgrade to 1.3.0 first'),
        ({'minUpgradeFrom': 'garbage'}, '1.2.0', {}, 'not a valid version'),
        ({'maxUpgradeFrom': '1.9.0'}, '2.0.0-beta.1', {}, 'newer than the maximum'),
        ({'blockedFrom': ['1.4.0']}, '1.4.0', {}, 'blocked'),
        ({'compat': {'arch': ['arm64']}}, '1.0.0', {'arch': 'amd64'}, 'arm64'),
        ({'compat': {'minPython': '3.13'}}, '1.0.0', {'python': (3, 10)}, 'Python 3.13+'),
        ({'compat': {'minPython': 'x.y'}}, '1.0.0', {}, 'invalid'),
        ({'compat': {'api': 2}}, '1.0.0', {}, 'API v2'),
        ({'compat': {'api': 'two'}}, '1.0.0', {}, 'API'),
        ({'compat': {'os': ['debian-12']}}, '1.0.0', {'os_id': 'ubuntu-24.04'}, 'debian-12'),
        ({'compat': {'os': ['debian-12']}}, '1.0.0', {'os_id': None}, 'unreadable'),
        ({}, 'not-a-version', {}, 'not a valid version'),
    ],
)
def test_incompatible_reasons(entry_, installed, kw, needle, monkeypatch):
    if kw.get('os_id', 1) is None:
        monkeypatch.setattr(updates, 'host_os_id', lambda: None)
        kw = {}
    c = _compat(entry_, installed, **kw)
    assert not c.ok and needle in c.reason


def test_min_upgrade_boundary_and_prerelease_semantics():
    assert _compat({'minUpgradeFrom': '2.0.0-alpha.2'}, '2.0.0a2').ok
    assert not _compat({'minUpgradeFrom': '2.0.0-beta.1'}, '2.0.0a2').ok
    assert _compat({'minUpgradeFrom': None}, '0.0.1').ok


def test_host_probes(tmp_path, monkeypatch):
    rel = tmp_path / 'os-release'
    rel.write_text('NAME="Ubuntu"\nID=ubuntu\nVERSION_ID="24.04"\nbroken line\n')
    monkeypatch.setenv('GATEOS_OS_RELEASE', str(rel))
    assert updates.host_os_id() == 'ubuntu-24.04'
    rel.write_text('ID=arch\n')
    assert updates.host_os_id() is None
    monkeypatch.setenv('GATEOS_OS_RELEASE', str(tmp_path / 'missing'))
    assert updates.host_os_id() is None
    monkeypatch.setattr(updates.platform, 'machine', lambda: 'x86_64')
    assert updates.host_arch() == 'amd64'
    monkeypatch.setattr(updates.platform, 'machine', lambda: 'riscv64')
    assert updates.host_arch() == 'riscv64'


# -------------------------------------------------------------------- config


def test_config_defaults_to_notify_stable(env):
    cfg = updates.load_config()
    assert (cfg.mode, cfg.channel) == ('notify', 'stable')
    assert cfg.release_page_url.startswith('https://github.com/')


def test_config_env_and_file_precedence(env, monkeypatch):
    updates.set_mode('manual', channel='beta')
    cfg = updates.load_config()
    assert (cfg.mode, cfg.channel) == ('manual', 'beta')
    monkeypatch.setenv('GATEOS_UPDATE_MODE', 'auto')
    monkeypatch.setenv('GATEOS_UPDATE_CHANNEL', 'nightly')
    cfg = updates.load_config()
    assert (cfg.mode, cfg.channel) == ('auto', 'nightly')


def test_garbage_config_never_selects_auto(env, monkeypatch):
    d = env.tmp / 'state'
    d.mkdir()
    (d / 'config.json').write_text(json.dumps({'mode': 'yolo', 'channel': 'x', 'release_page_url': 'http://evil'}))
    cfg = updates.load_config()
    assert (cfg.mode, cfg.channel) == ('notify', 'stable')
    assert cfg.release_page_url == updates.RELEASES_PAGE_URL
    monkeypatch.setenv('GATEOS_UPDATE_MODE', 'bogus')
    assert updates.load_config().mode == 'notify'
    (d / 'config.json').write_text('{not json')
    assert updates.load_config().mode == 'notify'
    (d / 'config.json').write_text('[]')
    assert updates.load_config().mode == 'notify'


def test_set_mode_validates_and_keeps_other_fields(env):
    with pytest.raises(updates.updater.UpdateError):
        updates.set_mode('yolo')
    with pytest.raises(updates.updater.UpdateError):
        updates.set_mode(None, channel='weekly')
    updates.set_mode('auto')
    cfg = updates.set_mode(None, channel='beta')
    assert (cfg.mode, cfg.channel) == ('auto', 'beta')
    d = env.tmp / 'state'
    (d / 'config.json').write_text(json.dumps({'mode': 'zzz', 'release_page_url': 'https://example.org/r'}))
    cfg = updates.set_mode('manual')
    assert cfg.release_page_url == 'https://example.org/r'


def test_atomic_write_cleans_up_on_failure(tmp_path, monkeypatch):
    def boom(*a, **k):
        raise OSError('disk full')

    monkeypatch.setattr(updates.os, 'replace', boom)
    with pytest.raises(OSError):
        updates._atomic_write(tmp_path / 'x.json', '{}')
    assert list(tmp_path.iterdir()) == []


# --------------------------------------------------------------------- check


def test_check_available_and_recorded(env):
    publish_stable(env)
    res = updates.check(installed='1.9.0', now=NOW)
    assert res.status == 'available' and res.compatible is True
    assert res.latest == '2.0.0' and res.signature_verified
    assert res.manifest_url == MANIFEST_URL
    assert res.notes_url.endswith('/tag/v2.0.0')
    assert res.asset_name == 'gate-os-2.0.0-amd64.iso'
    assert updates.load_state()['lastCheck']['status'] == 'available'
    assert env.requests == [MANIFEST_URL, MANIFEST_URL + '.sig']


def test_check_uses_installed_package_version_by_default(env):
    publish_stable(env, '2.0.0')
    assert updates.check().installed == updates.updater.__version__


def test_check_prerelease_ordering_against_installed(env):
    e, net = entry('2.0.0-beta.1', key=env.key)
    env.files.update(net)
    env.publish({'stable': None, 'beta': e, 'nightly': None})
    cfg = updates.UpdateConfig(channel='beta', manifest_url=MANIFEST_URL)
    assert updates.check(cfg, installed='2.0.0a2').status == 'available'
    assert updates.check(cfg, installed='2.0.0-beta.1').status == 'up-to-date'
    res = updates.check(cfg, installed='2.0.0')
    assert res.status == 'up-to-date' and 'newer than channel' in res.reason


def test_check_up_to_date_and_no_release(env):
    publish_stable(env)
    assert updates.check(installed='2.0.0').status == 'up-to-date'
    res = updates.check(updates.UpdateConfig(channel='beta', manifest_url=MANIFEST_URL), installed='1.0.0')
    assert res.status == 'no-release' and 'beta' in res.reason


def test_check_incompatible_reports_reason(env):
    publish_stable(env, minUpgradeFrom='1.3.0')
    res = updates.check(installed='1.0.0')
    assert res.status == 'incompatible' and res.compatible is False
    assert 'upgrade to 1.3.0 first' in res.reason
    assert res.latest == '2.0.0'


def test_check_invalid_release_version(env):
    publish_stable(env, 'nightly-20261204')
    res = updates.check(installed='1.0.0')
    assert res.status == 'incompatible' and 'invalid' in res.reason


def test_check_unparsable_installed_is_incompatible(env):
    publish_stable(env)
    res = updates.check(installed='dev-build')
    assert res.status == 'incompatible' and 'Installed version' in res.reason


def test_check_offline(env):
    env.files[MANIFEST_URL] = updates.OfflineError('no route to host')
    res = updates.check(installed='1.0.0')
    assert res.status == 'offline' and 'Offline' in res.reason
    assert res.signature_verified is False
    assert updates.load_state()['lastCheck']['status'] == 'offline'


@pytest.mark.parametrize(
    ('setup', 'code'),
    [
        ('nosig', 'unsigned'),
        ('badsig', 'bad-signature'),
        ('unknown', 'unknown-key'),
        ('expired', 'expired'),
    ],
)
def test_check_rejects_untrusted_manifests(env, setup, code):
    e, net = entry('2.0.0', key=env.key)
    env.files.update(net)
    ch = {'stable': e, 'beta': None, 'nightly': None}
    if setup == 'nosig':
        env.publish(ch, sig=False)
    elif setup == 'badsig':
        env.publish(ch, key=new_key())
    elif setup == 'unknown':
        other = new_key()
        env.key, real = other, env.key
        env.publish(ch)
        env.key = real
    else:
        env.publish(ch, expires='2026-01-01T00:00:00Z')
    res = updates.check(installed='1.0.0', now=NOW)
    assert res.status == 'rejected' and res.error_code == code
    assert res.signature_verified is False and res.latest is None


def test_check_sig_forbidden_means_unsigned_but_500_is_error(env):
    publish_stable(env)
    env.files[MANIFEST_URL + '.sig'] = updates.HttpStatusError(403, 'x')
    assert updates.check(installed='1.0.0').error_code == 'unsigned'
    env.files[MANIFEST_URL + '.sig'] = updates.HttpStatusError(500, 'x')
    res = updates.check(installed='1.0.0')
    assert res.status == 'error' and '500' in res.reason


def test_check_manifest_404_is_error_not_offline(env):
    res = updates.check(installed='1.0.0')
    assert res.status == 'error' and '404' in res.reason


def test_check_without_manifest_url(env):
    res = updates.check(updates.UpdateConfig(manifest_url=''), installed='1.0.0')
    assert res.status == 'error' and 'No manifest URL' in res.reason


def test_check_disabled_makes_no_requests(env, monkeypatch):
    monkeypatch.setenv('GATEOS_UPDATE_DISABLE', '1')
    res = updates.check(installed='1.0.0')
    assert res.status == 'disabled' and env.requests == []
    assert not (env.tmp / 'state' / 'state.json').exists()
    with pytest.raises(updates.updater.UpdateError):
        updates.download()


def test_check_record_false_leaves_no_state(env):
    publish_stable(env)
    updates.check(installed='1.0.0', record=False)
    assert not (env.tmp / 'state' / 'state.json').exists()


def test_notes_url_fallbacks():
    cfg = updates.UpdateConfig()
    assert updates._notes_url({'notesUrl': 'javascript:alert(1)', 'tag': 'v1.0.0'}, cfg).endswith('/tag/v1.0.0')
    assert updates._notes_url({'notesUrl': 'x', 'tag': '../../etc'}, cfg) == cfg.release_page_url
    assert updates._notes_url({}, cfg) == cfg.release_page_url


# -------------------------------------------------- real HTTP layer (mocked)


class _Resp:
    def __init__(self, data):
        self._d, self._pos = data, 0

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self, n=-1):
        if n is None or n < 0:
            n = len(self._d)
        chunk = self._d[self._pos : self._pos + n]
        self._pos += n
        return chunk


def test_http_get_maps_errors(monkeypatch):
    import urllib.error

    real_get = updates.__dict__['_http_get']
    monkeypatch.setattr(updates.urllib.request, 'urlopen', lambda *a, **k: _Resp(b'abc'))
    assert real_get('https://x.test/a', max_bytes=10) == b'abc'
    with pytest.raises(updates.updater.UpdateError, match='too large'):
        real_get('https://x.test/a', max_bytes=2)
    with pytest.raises(updates.updater.UpdateError, match='non-HTTPS'):
        real_get('http://x.test/a', max_bytes=10)

    def http_err(*a, **k):
        raise urllib.error.HTTPError('https://x.test/a', 404, 'nf', {}, None)

    monkeypatch.setattr(updates.urllib.request, 'urlopen', http_err)
    with pytest.raises(updates.HttpStatusError) as exc:
        real_get('https://x.test/a', max_bytes=10)
    assert exc.value.status == 404
    for err in (urllib.error.URLError('dns'), TimeoutError('slow'), ConnectionResetError('rst')):
        monkeypatch.setattr(updates.urllib.request, 'urlopen', lambda *a, _e=err, **k: (_ for _ in ()).throw(_e))
        with pytest.raises(updates.OfflineError):
            real_get('https://x.test/a', max_bytes=10)


def test_http_download_streams_hashes_and_caps(tmp_path, monkeypatch):
    import hashlib
    import urllib.error

    data = b'x' * (2 * 1024 * 1024 + 5)
    real_dl = updates.__dict__['_http_download']
    monkeypatch.setattr(updates.urllib.request, 'urlopen', lambda *a, **k: _Resp(data))
    digest, size = real_dl('https://x.test/f', tmp_path / 'f', max_bytes=len(data))
    assert (digest, size) == (hashlib.sha256(data).hexdigest(), len(data))
    with pytest.raises(updates.updater.UpdateError, match='exceeds'):
        real_dl('https://x.test/f', tmp_path / 'g', max_bytes=10)
    with pytest.raises(updates.updater.UpdateError, match='non-HTTPS'):
        real_dl('file:///etc/passwd', tmp_path / 'h', max_bytes=10)

    def http_err(*a, **k):
        raise urllib.error.HTTPError('u', 503, 'x', {}, None)

    monkeypatch.setattr(updates.urllib.request, 'urlopen', http_err)
    with pytest.raises(updates.HttpStatusError):
        real_dl('https://x.test/f', tmp_path / 'i', max_bytes=10)

    def offline(*a, **k):
        raise urllib.error.URLError('down')

    monkeypatch.setattr(updates.urllib.request, 'urlopen', offline)
    with pytest.raises(updates.OfflineError):
        real_dl('https://x.test/f', tmp_path / 'j', max_bytes=10)


# ------------------------------------------------------------------ download


def staging(env):
    return env.tmp / 'cache' / 'staging'


def test_download_stages_verified_payload(env):
    publish_stable(env)
    meta = updates.download(installed='1.9.0', now=NOW)
    d = staging(env) / '2.0.0'
    assert meta['version'] == '2.0.0' and Path(meta['dir']) == d
    assert (d / 'gate-os-2.0.0-amd64.iso').read_bytes() == ISO_BYTES
    for name in ('SHA256SUMS', 'SHA256SUMS.sig', 'releases-manifest.json', 'releases-manifest.json.sig', 'stage.json'):
        assert (d / name).is_file()
    assert not list(staging(env).glob('*.partial'))
    st = updates.load_state()
    assert st['staged']['version'] == '2.0.0' and st['applyAtBoot'] is False
    # github before mirror, torrent never
    iso_urls = [u for u in env.requests if u.endswith('.iso')]
    assert iso_urls == [f'{BASE}/v2.0.0/gate-os-2.0.0-amd64.iso']
    vm, e = updates.verify_staged(meta)
    assert e['version'] == '2.0.0'


def test_download_is_idempotent_for_same_version(env):
    publish_stable(env)
    updates.download(installed='1.9.0')
    env.requests.clear()
    updates.download(installed='1.9.0')
    assert not [u for u in env.requests if u.endswith('.iso')]


@pytest.mark.parametrize(
    ('mutate', 'match'),
    [
        ('iso-corrupt', 'SHA-256'),
        ('iso-size', 'size'),
        ('sums-sig-bad', 'signature check failed'),
        ('sums-hash', 'SHA-256 mismatch'),
        ('sig-hash', 'SHA-256 mismatch'),
        ('iso-not-listed', 'not listed'),
        ('manifest-disagrees', 'disagree'),
        ('no-sig-asset', 'no installable signature'),
        ('bad-name', 'Unsafe asset name'),
        ('no-urls', 'No download URL'),
        ('iso-404', '404'),
        ('sums-404', '404'),
    ],
)
def test_download_failures_leave_nothing_behind(env, mutate, match):
    iso_name = 'gate-os-2.0.0-amd64.iso'
    e, net = entry('2.0.0', key=env.key)
    files = dict(net)
    url = lambda n: f'{BASE}/v2.0.0/{n}'  # noqa: E731
    if mutate == 'iso-corrupt':
        files[url(iso_name)] = b'evil' * 100
        e['assets'][0]['size'] = 400
    elif mutate == 'iso-size':
        e['assets'][0]['size'] = len(ISO_BYTES) + 1
        files[url(iso_name)] = ISO_BYTES
        files[f'https://mirror.test/{iso_name}'] = ISO_BYTES
    elif mutate == 'sums-sig-bad':
        bad = sign(new_key(), files[url('SHA256SUMS')]).encode()
        files[url('SHA256SUMS.sig')] = bad
        e['assets'][2]['sha256'] = __import__('hashlib').sha256(bad).hexdigest()
    elif mutate == 'sums-hash':
        files[url('SHA256SUMS')] = b'tampered'
        files['https://mirror.test/SHA256SUMS'] = b'tampered'
    elif mutate == 'sig-hash':
        files[url('SHA256SUMS.sig')] = b'tampered'
        files['https://mirror.test/SHA256SUMS.sig'] = b'tampered'
    elif mutate == 'iso-not-listed':
        e['assets'][0]['name'] = 'other-2.0.0-amd64.iso'
    elif mutate == 'manifest-disagrees':
        e['assets'][0]['sha256'] = 'a' * 64
    elif mutate == 'no-sig-asset':
        e['assets'] = e['assets'][:2]
    elif mutate == 'bad-name':
        e['assets'][0]['name'] = '../../etc/passwd'
    elif mutate == 'no-urls':
        e['assets'][1]['urls'] = [{'provider': 'torrent', 'url': 'magnet:?x'}]
    elif mutate == 'iso-404':
        files.pop(url(iso_name))
        files.pop(f'https://mirror.test/{iso_name}')
    elif mutate == 'sums-404':
        files.pop(url('SHA256SUMS'))
        files.pop('https://mirror.test/SHA256SUMS')
    env.files.update(files)
    env.publish({'stable': e, 'beta': None, 'nightly': None})
    with pytest.raises(updates.updater.UpdateError, match=match):
        updates.download(installed='1.9.0', now=NOW)
    assert not (staging(env) / '2.0.0').exists()
    assert not list(staging(env).glob('*.partial'))
    assert 'staged' not in updates.load_state()


def test_download_falls_back_to_mirror(env):
    publish_stable(env)
    env.files[f'{BASE}/v2.0.0/gate-os-2.0.0-amd64.iso'] = updates.OfflineError('reset')
    meta = updates.download(installed='1.9.0')
    assert (Path(meta['dir']) / meta['payload']).read_bytes() == ISO_BYTES
    assert any(u.startswith('https://mirror.test/') and u.endswith('.iso') for u in env.requests)


def test_download_refuses_unavailable_or_incompatible(env):
    publish_stable(env, minUpgradeFrom='1.5.0')
    with pytest.raises(updates.updater.UpdateError, match='incompatible'):
        updates.download(installed='1.0.0')
    with pytest.raises(updates.updater.UpdateError, match='up-to-date'):
        updates.download(installed='2.0.0')


def test_download_refuses_untrusted_manifest(env):
    e, net = entry('2.0.0', key=env.key)
    env.files.update(net)
    env.publish({'stable': e, 'beta': None, 'nightly': None}, sig=False)
    with pytest.raises(updates.ManifestRejected):
        updates.download(installed='1.0.0')
    assert not staging(env).exists() or not any(staging(env).iterdir())


def test_download_checks_disk_space(env, monkeypatch):
    publish_stable(env)
    monkeypatch.setattr(updates.shutil, 'disk_usage', lambda p: shutil._ntuple_diskusage(10, 9, 1))
    with pytest.raises(updates.updater.UpdateError, match='disk space'):
        updates.download(installed='1.0.0')


def test_download_replaces_stale_stage_of_other_version(env):
    publish_stable(env, '2.0.0')
    updates.download(installed='1.0.0')
    publish_stable(env, '2.1.0')
    meta = updates.download(installed='1.0.0')
    assert meta['version'] == '2.1.0'
    assert updates.staged_info()['version'] == '2.1.0'


# --------------------------------------------------------------- verify_staged


@pytest.fixture
def staged(env):
    publish_stable(env)
    return updates.download(installed='1.9.0')


def test_verify_staged_detects_payload_tamper(env, staged):
    p = Path(staged['dir']) / staged['payload']
    p.write_bytes(p.read_bytes() + b'x')
    with pytest.raises(updates.updater.UpdateError, match='SHA-256'):
        updates.verify_staged(staged)


def test_verify_staged_detects_swapped_checksums(env, staged):
    d = Path(staged['dir'])
    forged = f'{"0" * 64}  {staged["payload"]}\n'.encode()
    (d / 'SHA256SUMS').write_bytes(forged)
    with pytest.raises(updates.updater.UpdateError, match='(?i)signature'):
        updates.verify_staged(staged)


def test_verify_staged_detects_manifest_tamper(env, staged):
    d = Path(staged['dir'])
    (d / 'releases-manifest.json').write_bytes(b'{"schemaVersion":1,"channels":{}}')
    with pytest.raises(updates.updater.UpdateError):
        updates.verify_staged(staged)


def test_verify_staged_version_mismatch(env, staged):
    with pytest.raises(updates.updater.UpdateError, match='does not match'):
        updates.verify_staged({**staged, 'version': '9.9.9'})


def test_verify_staged_path_and_name_validation(env, staged):
    with pytest.raises(updates.updater.UpdateError, match='outside'):
        updates.verify_staged({**staged, 'dir': str(env.tmp)})
    with pytest.raises(updates.updater.UpdateError, match='unsafe'):
        updates.verify_staged({**staged, 'payload': '../x'})
    shutil.rmtree(staged['dir'])
    with pytest.raises(updates.updater.UpdateError, match='missing'):
        updates.verify_staged(staged)


def test_verify_staged_incomplete(env, staged):
    (Path(staged['dir']) / 'SHA256SUMS.sig').unlink()
    with pytest.raises(updates.updater.UpdateError, match='incomplete'):
        updates.verify_staged(staged)


# ------------------------------------------------------------- apply/rollback


class Backend:
    '''Stand-in for the apply hook: records calls, returns scripted results.'''

    def __init__(self, apply_ok=True, rollback_ok=True):
        self.calls: list[tuple] = []
        self.apply_ok, self.rollback_ok = apply_ok, rollback_ok

    def __call__(self, hook, *args, timeout=3600):
        self.calls.append(args)
        if args[0] == 'apply':
            return self.apply_ok, '' if self.apply_ok else 'apply-err'
        return self.rollback_ok, '' if self.rollback_ok else 'rb-err'

    @property
    def log(self):
        return '\n'.join(' '.join(c) for c in self.calls)


def hook_script(tmp_path, monkeypatch, *, apply_rc=0, rollback_rc=0):
    be = Backend(apply_ok=apply_rc == 0, rollback_ok=rollback_rc == 0)
    monkeypatch.setattr(updates, '_hook', lambda: Path('/usr/lib/gateos/update-apply'))
    monkeypatch.setattr(updates, '_run_hook', be)
    return be


posix_only = pytest.mark.skipif(sys.platform == 'win32', reason='shell backend')


def test_hook_must_be_an_executable_file(env, monkeypatch):
    h = env.tmp / 'update-apply'
    monkeypatch.setenv('GATEOS_UPDATE_APPLY_HOOK', str(h))
    with pytest.raises(updates.updater.UpdateError, match='No update apply backend'):
        updates._hook()
    h.write_text('#!/bin/sh\n')
    h.chmod(0o755)
    if sys.platform != 'win32':
        h.chmod(0o644)
        with pytest.raises(updates.updater.UpdateError):
            updates._hook()
        h.chmod(0o755)
    assert updates._hook() == h


def test_apply_success_commits_history_and_cleans_up(env, staged, monkeypatch):
    log = hook_script(env.tmp, monkeypatch)
    out = updates.apply(installed='1.9.0')
    assert out == {'applied': '2.0.0', 'previous': '1.9.0', 'reboot_required': True}
    assert log.log.startswith('apply --version 2.0.0 --payload ')
    assert '--previous 1.9.0' in log.log
    st = updates.load_state()
    assert 'staged' not in st and st['history'][-1]['previous'] == '1.9.0'
    assert not Path(staged['dir']).exists()
    assert not (env.tmp / 'state' / 'journal.json').exists()
    assert updates.status()['can_rollback'] is True


def test_apply_failure_rolls_back_and_keeps_stage(env, staged, monkeypatch):
    log = hook_script(env.tmp, monkeypatch, apply_rc=3)
    with pytest.raises(updates.updater.UpdateError, match='rolled back to 1.9.0'):
        updates.apply(installed='1.9.0')
    assert 'rollback --to 1.9.0' in log.log
    st = updates.load_state()
    assert st['staged']['version'] == '2.0.0' and 'history' not in st
    assert st['lastError']['rolledBack'] is True and 'apply-err' in st['lastError']['detail']
    assert not (env.tmp / 'state' / 'journal.json').exists()


def test_apply_failure_and_rollback_failure_keeps_journal(env, staged, monkeypatch):
    hook_script(env.tmp, monkeypatch, apply_rc=3, rollback_rc=4)
    with pytest.raises(updates.updater.UpdateError, match='ROLLBACK ALSO FAILED'):
        updates.apply(installed='1.9.0')
    assert (env.tmp / 'state' / 'journal.json').exists()
    with pytest.raises(updates.updater.UpdateError, match='interrupted'):
        updates.apply(installed='1.9.0')
    # rollback uses the journal's "from" and clears it
    hook_script(env.tmp, monkeypatch)
    out = updates.rollback(now=NOW)
    assert out['rolled_back_to'] == '1.9.0'
    assert not (env.tmp / 'state' / 'journal.json').exists()


def test_apply_without_backend_changes_nothing(env, staged, monkeypatch):
    monkeypatch.setenv('GATEOS_UPDATE_APPLY_HOOK', str(env.tmp / 'missing'))
    with pytest.raises(updates.updater.UpdateError, match='No update apply backend'):
        updates.apply(installed='1.9.0')
    assert updates.staged_info()['version'] == '2.0.0'
    assert not (env.tmp / 'state' / 'journal.json').exists()


def test_apply_requires_staged_update(env):
    with pytest.raises(updates.updater.UpdateError, match='No staged update'):
        updates.apply(installed='1.0.0')


def test_apply_reverifies_payload(env, staged, monkeypatch):
    monkeypatch.setenv('GATEOS_UPDATE_APPLY_HOOK', str(env.tmp / 'missing'))
    p = Path(staged['dir']) / staged['payload']
    p.write_bytes(b'swapped after staging')
    with pytest.raises(updates.updater.UpdateError, match='SHA-256'):
        updates.apply(installed='1.9.0')


def test_apply_rejects_not_newer_and_incompatible(env, staged, monkeypatch):
    monkeypatch.setenv('GATEOS_UPDATE_APPLY_HOOK', str(env.tmp / 'missing'))
    with pytest.raises(updates.updater.UpdateError, match='not newer'):
        updates.apply(installed='2.0.0')
    with pytest.raises(updates.updater.UpdateError, match='not newer'):
        updates.apply(installed='garbage')
    monkeypatch.setattr(updates, 'host_arch', lambda: 'arm64')
    with pytest.raises(updates.updater.UpdateError, match='not compatible'):
        updates.apply(installed='1.9.0')


def test_apply_incompatible_min_version(env):
    publish_stable(env, minUpgradeFrom='1.5.0')
    # Stage while "installed" satisfies it, then claim an older system at apply time.
    updates.download(installed='1.6.0')
    with pytest.raises(updates.updater.UpdateError, match='not compatible'):
        updates.apply(installed='1.0.0')


def test_run_hook_real_subprocess_and_errors(tmp_path):
    ok, _ = updates._run_hook(Path(sys.executable), '--version')
    assert ok
    ok, out = updates._run_hook(Path(sys.executable), '-c', 'import sys; sys.stderr.write("bad"); sys.exit(2)')
    assert not ok and out == 'bad'
    ok, out = updates._run_hook(tmp_path / 'does-not-exist')
    assert not ok and out
    ok, out = updates._run_hook(Path(sys.executable), '-c', 'import time; time.sleep(5)', timeout=1)
    assert not ok


def test_rollback_from_history_and_errors(env, staged, monkeypatch):
    hook_script(env.tmp, monkeypatch)
    updates.apply(installed='1.9.0')
    out = updates.rollback(now=NOW)
    assert out['rolled_back_to'] == '1.9.0' and out['at'] == '2026-12-20T12:00:00Z'
    assert updates.load_state()['history'] == []
    with pytest.raises(updates.updater.UpdateError, match='Nothing to roll back'):
        updates.rollback()


def test_rollback_backend_failure_keeps_history(env, staged, monkeypatch):
    hook_script(env.tmp, monkeypatch)
    updates.apply(installed='1.9.0')
    hook_script(env.tmp, monkeypatch, rollback_rc=9)
    with pytest.raises(updates.updater.UpdateError, match='Rollback failed'):
        updates.rollback()
    assert len(updates.load_state()['history']) == 1


def test_rollback_refuses_corrupt_history(env, monkeypatch):
    updates.save_state({'history': [{'version': '2.0.0', 'previous': '../../x'}]})
    with pytest.raises(updates.updater.UpdateError, match='invalid'):
        updates.rollback()


@pytest.mark.skipif(updates.fcntl is None, reason='POSIX locking')
def test_operations_are_serialised(env):
    with (
        updates._locked(),
        pytest.raises(updates.updater.UpdateError, match='Another update operation'),
        updates._locked(),
    ):
        pass  # pragma: no cover
    with updates._locked():
        pass


# -------------------------------------------------------- choices, tick, boot


def test_choices_validation_and_expiry(env):
    with pytest.raises(updates.updater.UpdateError):
        updates.set_choice('2.0.0', 'maybe')
    with pytest.raises(updates.updater.UpdateError):
        updates.set_choice('nope', 'skip')
    item = updates.set_choice('2.0.0', 'later', now=NOW)
    assert item['until'] == later(hours=24)
    st = updates.load_state()
    assert updates._choice(st, '2.0.0', NOW) == 'later'
    assert updates._choice(st, '2.0.0', NOW.replace(day=22)) is None
    assert updates._choice(st, '9.9.9', NOW) is None
    updates.set_choice('2.0.0', 'accept', now=NOW)
    assert updates._choice(updates.load_state(), '2.0.0', NOW) == 'accept'
    st['choices']['3.0.0'] = 'junk'
    assert updates._choice(st, '3.0.0', NOW) is None


def test_tick_manual_does_nothing(env):
    updates.set_mode('manual')
    out = updates.tick(now=NOW)
    assert out['action'] == 'skipped' and env.requests == []


def test_tick_notify_sets_badge_and_downloads_nothing(env):
    publish_stable(env)
    updates.set_mode('notify')
    out = updates.tick(installed='1.9.0', now=NOW)
    assert out['status'] == 'available' and out['notification']['version'] == '2.0.0'
    assert not [u for u in env.requests if u.endswith('.iso')]
    assert not staging(env).exists()
    st = updates.status()
    assert st['badge'] is True and st['notification']['notesUrl'].endswith('v2.0.0')
    assert json.loads((env.tmp / 'state' / 'notification.json').read_text())['version'] == '2.0.0'
    # a second tick keeps the original "since"
    first = st['notification']['since']
    updates.tick(installed='1.9.0', now=NOW.replace(hour=18))
    assert updates.status()['notification']['since'] == first


def test_tick_clears_badge_when_up_to_date(env):
    publish_stable(env)
    updates.tick(installed='1.9.0', now=NOW)
    assert updates.status()['badge']
    updates.tick(installed='2.0.0', now=NOW)
    assert not updates.status()['badge']
    assert not (env.tmp / 'state' / 'notification.json').exists()


def test_tick_offline_is_harmless_and_keeps_badge(env):
    publish_stable(env)
    updates.tick(installed='1.9.0', now=NOW)
    env.files[MANIFEST_URL] = updates.OfflineError('down')
    out = updates.tick(installed='1.9.0', now=NOW)
    assert out == {'action': 'checked', 'mode': 'notify', 'status': 'offline'}
    assert updates.status()['badge']


def test_tick_skip_and_later_suppress(env):
    publish_stable(env)
    updates.set_choice('2.0.0', 'skip', now=NOW)
    out = updates.tick(installed='1.9.0', now=NOW)
    assert out['suppressed'] == 'skip' and not updates.status()['badge']
    updates.set_choice('2.0.0', 'later', now=NOW)
    assert updates.tick(installed='1.9.0', now=NOW)['suppressed'] == 'later'


def test_skip_removes_existing_badge(env):
    publish_stable(env)
    updates.tick(installed='1.9.0', now=NOW)
    updates.set_choice('2.0.0', 'skip')
    assert not updates.status()['badge']
    assert not (env.tmp / 'state' / 'notification.json').exists()


def test_tick_auto_stages_but_never_applies(env, monkeypatch):
    publish_stable(env)
    updates.set_mode('auto')
    calls = []
    monkeypatch.setattr(updates, '_run_hook', lambda *a, **k: calls.append(a) or (True, ''))
    out = updates.tick(installed='1.9.0', now=NOW)
    assert out['action'] == 'staged' and out['staged'] == '2.0.0'
    assert calls == []
    assert updates.status()['apply_at_boot'] is True
    assert (staging(env) / '2.0.0').is_dir()


def test_tick_auto_does_not_stage_incompatible(env):
    publish_stable(env, minUpgradeFrom='1.5.0')
    updates.set_mode('auto')
    out = updates.tick(installed='1.0.0', now=NOW)
    assert out['status'] == 'incompatible' and not staging(env).exists()


def test_tick_auto_reports_download_error(env):
    publish_stable(env)
    env.files[f'{BASE}/v2.0.0/gate-os-2.0.0-amd64.iso'] = b'corrupt'
    env.files['https://mirror.test/gate-os-2.0.0-amd64.iso'] = b'corrupt'
    updates.set_mode('auto')
    out = updates.tick(installed='1.9.0', now=NOW)
    assert 'download_error' in out and out['action'] == 'checked'
    assert not (staging(env) / '2.0.0').exists()


def test_tick_notify_and_manual_never_set_apply_at_boot(env):
    publish_stable(env)
    for mode in ('notify', 'manual'):
        updates.set_mode(mode)
        updates.tick(installed='1.9.0', now=NOW)
        assert updates.status()['apply_at_boot'] is False


def test_apply_at_boot_only_in_auto_with_staged_and_no_inhibitor(env, monkeypatch):
    publish_stable(env)
    hook_script(env.tmp, monkeypatch)
    updates.set_mode('notify')
    updates.download(installed='1.9.0')
    assert 'not auto' in updates.apply_at_boot(installed='1.9.0')['reason']
    updates.set_mode('auto')
    assert 'no update staged' in updates.apply_at_boot(installed='1.9.0')['reason']
    st = updates.load_state()
    st['applyAtBoot'] = True
    updates.save_state(st)
    inh = env.tmp / 'inhibit.d'
    inh.mkdir()
    (inh / 'gaming').write_text('x')
    assert 'inhibitor' in updates.apply_at_boot(installed='1.9.0')['reason']
    (inh / 'gaming').unlink()
    out = updates.apply_at_boot(installed='1.9.0')
    assert out['action'] == 'applied' and out['applied'] == '2.0.0'


def test_inhibited_false_when_dir_missing(env):
    assert updates.inhibited() is False


def test_status_shape(env):
    st = updates.status()
    assert st['mode'] == 'notify' and st['badge'] is False and st['can_rollback'] is False
    assert st['last_check'] is None and st['history'] == []
    assert os.path.basename(st['manifest_url']) == 'releases-manifest.json'


# ------------------------------------------- releases without installable assets


def _publish_entry(env, channel='stable', mutate=None, **over):
    e, net = entry('2.0.0', key=env.key, **over)
    if mutate:
        mutate(e)
    env.files.update(net)
    env.publish({'stable': e if channel == 'stable' else None, 'beta': e if channel == 'beta' else None, 'nightly': None})
    return updates.UpdateConfig(channel=channel, manifest_url=MANIFEST_URL)


@pytest.mark.parametrize(
    ('kind', 'needle'),
    [('iso', 'ISO image'), ('checksums', 'checksums file'), ('signature', 'signature')],
)
def test_check_skips_release_missing_required_asset(env, kind, needle):
    cfg = _publish_entry(env, mutate=lambda e: e.__setitem__('assets', [a for a in e['assets'] if a['kind'] != kind]))
    res = updates.check(cfg, installed='1.9.0', now=NOW)
    assert res.status == 'no-release' and res.compatible is None
    assert needle in res.reason and 'skipped' in res.reason


def test_check_skips_release_with_no_assets_or_empty_urls(env):
    cfg = _publish_entry(env, mutate=lambda e: e.__setitem__('assets', []))
    assert updates.check(cfg, installed='1.9.0', now=NOW).status == 'no-release'
    cfg = _publish_entry(env, mutate=lambda e: [a.__setitem__('urls', []) for a in e['assets']])
    assert updates.check(cfg, installed='1.9.0', now=NOW).status == 'no-release'


def test_check_prerelease_entry_skipped_on_stable_only(env):
    cfg = _publish_entry(env, prerelease=True)
    res = updates.check(cfg, installed='1.9.0', now=NOW)
    assert res.status == 'no-release' and 'prerelease' in res.reason
    beta = _publish_entry(env, channel='beta', prerelease=True)
    assert updates.check(beta, installed='1.9.0', now=NOW).status == 'available'


def test_up_to_date_is_reported_even_without_assets(env):
    cfg = _publish_entry(env, mutate=lambda e: e.__setitem__('assets', []))
    assert updates.check(cfg, installed='2.0.0', now=NOW).status == 'up-to-date'
