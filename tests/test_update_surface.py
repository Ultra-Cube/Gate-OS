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

# ruff: noqa: F811  (pytest fixtures imported from test_updates)
"""CLI (`gateos update ...`), control API (`/update/*`), units, schema and CI scripts."""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
from test_updates import Backend, env, publish_stable  # noqa: F401  (fixtures)
from update_helpers import BASE, MANIFEST_URL, entry, new_key, sign

from gateos_manager import updates
from gateos_manager.cli import main

ROOT = Path(__file__).resolve().parents[1]
UNITS = ROOT / 'iso/config/includes.chroot/usr/lib/systemd/system'


def run(capsys, *argv):
    code = main(['update', *argv])
    out = capsys.readouterr()
    return code, out.out, out.err


@pytest.fixture
def backend(monkeypatch):
    be = Backend()
    monkeypatch.setattr(updates, '_hook', lambda: Path('/usr/lib/gateos/update-apply'))
    monkeypatch.setattr(updates, '_run_hook', be)
    return be


@pytest.fixture(autouse=True)
def _installed_version(monkeypatch):
    monkeypatch.setattr(updates.updater, '__version__', '1.9.0')


# ------------------------------------------------------------------------ CLI


def test_cli_check_available_shows_links_and_signature(env, capsys):
    publish_stable(env)
    code, out, _ = run(capsys, 'check')
    assert code == 0
    assert 'Status:        available' in out and 'Compatible:    yes' in out
    assert 'Signature:     verified' in out
    assert f'Manifest:      {MANIFEST_URL}' in out
    assert 'Releases page: https://github.com/Ultra-Cube/Gate-OS/releases/tag/v2.0.0' in out


def test_cli_check_json_and_channel_and_manifest_override(env, capsys):
    e, net = entry('2.0.0-beta.1', key=env.key)
    env.files.update(net)
    env.publish({'stable': None, 'beta': e, 'nightly': None})
    code, out, _ = run(capsys, 'check', '--json', '--channel', 'beta', '--manifest-url', MANIFEST_URL)
    data = json.loads(out)
    assert code == 0 and data['status'] == 'available' and data['channel'] == 'beta'


def test_cli_check_offline_exit_code(env, capsys):
    env.files[MANIFEST_URL] = updates.OfflineError('no route')
    code, out, _ = run(capsys, 'check')
    assert code == 2 and 'Status:        offline' in out


def test_cli_check_rejected_exit_code(env, capsys):
    e, net = entry('2.0.0', key=env.key)
    env.publish({'stable': e, 'beta': None, 'nightly': None}, sig=False)
    code, out, _ = run(capsys, 'check')
    assert code == 1 and 'unsigned' in out.lower()


def test_cli_check_incompatible_shows_reason(env, capsys):
    publish_stable(env, minUpgradeFrom='1.9.5')
    code, out, _ = run(capsys, 'check')
    assert code == 0 and 'Compatible:    NO' in out and 'upgrade to 1.9.5 first' in out


def test_cli_status_before_and_after(env, capsys):
    code, out, _ = run(capsys, 'status')
    assert code == 0 and 'Last check: never' in out and 'Rollback available: no' in out
    publish_stable(env)
    main(['update', 'tick'])
    capsys.readouterr()
    run(capsys, 'download')
    code, out, _ = run(capsys, 'status')
    assert 'Update available: v2.0.0' in out and 'Staged: v2.0.0' in out
    assert 'Last check:' in out and '(v2.0.0)' in out
    code, out, _ = run(capsys, 'status', '--json')
    assert json.loads(out)['staged']['version'] == '2.0.0'


def test_cli_mode_show_set_and_invalid(env, capsys):
    assert run(capsys, 'mode')[1].strip() == 'mode=notify channel=stable'
    assert run(capsys, 'mode', 'auto', '--channel', 'beta')[1].strip() == 'mode=auto channel=beta'
    assert run(capsys, 'mode', '--json')[1].count('auto') == 1
    with pytest.raises(SystemExit):
        main(['update', 'mode', 'yolo'])


def test_cli_download_apply_dry_run_then_yes(env, backend, capsys):
    publish_stable(env)
    code, out, _ = run(capsys, 'download')
    assert code == 0 and 'Staged v2.0.0' in out
    code, out, _ = run(capsys, 'apply')
    assert code == 0 and 'Dry run' in out and backend.calls == []
    code, out, _ = run(capsys, 'apply', '--yes')
    assert code == 0 and 'Applied v2.0.0 (previous v1.9.0)' in out
    code, out, _ = run(capsys, 'rollback')
    assert 'Dry run' in out
    code, out, _ = run(capsys, 'rollback', '--yes')
    assert code == 0 and 'Rolled back to v1.9.0' in out


def test_cli_apply_without_stage_and_rollback_without_history(env, capsys):
    code, _, err = run(capsys, 'apply', '--yes')
    assert code == 1 and 'No staged update' in err
    code, _, err = run(capsys, 'rollback', '--yes')
    assert code == 1 and 'Nothing to roll back' in err
    code, out, _ = run(capsys, 'apply', '--json')
    assert code == 1 and 'error' in out


def test_cli_download_failure_exit_1(env, capsys):
    publish_stable(env, minUpgradeFrom='1.9.5')
    code, _, err = run(capsys, 'download')
    assert code == 1 and 'incompatible' in err


def test_cli_apply_failure_exit_1(env, backend, capsys):
    publish_stable(env)
    run(capsys, 'download')
    backend.apply_ok = False
    code, _, err = run(capsys, 'apply', '--yes')
    assert code == 1 and 'rolled back to 1.9.0' in err


def test_cli_choose_and_tick(env, capsys):
    publish_stable(env)
    code, out, _ = run(capsys, 'choose', 'v2.0.0', 'skip')
    assert code == 0 and 'skip for v2.0.0' in out
    code, out, _ = run(capsys, 'tick')
    assert code == 0 and 'checked' in out
    code, _, err = run(capsys, 'choose', 'nope', 'skip')
    assert code == 1 and 'Invalid version' in err


def test_cli_tick_exits_zero_offline_and_manual(env, capsys):
    env.files[MANIFEST_URL] = updates.OfflineError('down')
    code, out, _ = run(capsys, 'tick', '--json')
    assert code == 0 and json.loads(out)['status'] == 'offline'
    updates.set_mode('manual')
    code, out, _ = run(capsys, 'tick')
    assert code == 0 and 'skipped' in out


def test_cli_apply_at_boot(env, backend, capsys):
    code, out, _ = run(capsys, 'apply', '--at-boot', '--yes')
    assert code == 0 and 'skipped' in out and backend.calls == []
    publish_stable(env)
    updates.set_mode('auto')
    run(capsys, 'tick')
    code, out, _ = run(capsys, 'apply', '--at-boot', '--yes')
    assert code == 0 and 'applied' in out and backend.calls[0][0] == 'apply'


def test_legacy_commands_still_present():
    from gateos_manager.cli import _build_parser

    p = _build_parser()
    for argv in (['check-update'], ['apply-update', '--yes'], ['api'], ['gen-token']):
        assert p.parse_args(argv).cmd == argv[0]


# ------------------------------------------------------------------------ API


@pytest.fixture
def client(env, permissive_auth):
    from fastapi.testclient import TestClient

    from gateos_manager.api.server import app

    return TestClient(app)


def test_api_requires_auth(env, enforcing_auth):
    from fastapi.testclient import TestClient

    from gateos_manager.api.server import app

    c = TestClient(app)
    for method, path in (('get', '/update/status'), ('post', '/update/check'), ('put', '/update/mode')):
        assert getattr(c, method)(path).status_code == 401


def test_api_status_mode_choice(client):
    st = client.get('/update/status').json()
    assert st['mode'] == 'notify' and st['badge'] is False
    assert client.get('/update/mode').json() == {'mode': 'notify', 'channel': 'stable'}
    r = client.put('/update/mode', json={'mode': 'auto', 'channel': 'beta'})
    assert r.json() == {'mode': 'auto', 'channel': 'beta'}
    assert client.put('/update/mode', json={'mode': 'yolo'}).status_code == 409
    assert client.post('/update/choice', json={'version': 'v2.0.0', 'choice': 'later'}).json()['choice'] == 'later'
    assert client.post('/update/choice', json={'version': '2.0.0', 'choice': 'nope'}).status_code == 409


def test_api_check_download_apply_rollback(client, env, backend):
    publish_stable(env)
    r = client.post('/update/check')
    assert r.status_code == 200 and r.json()['status'] == 'available'
    assert client.post('/update/check', params={'channel': 'weekly'}).status_code == 422
    assert client.post('/update/check', params={'channel': 'beta'}).json()['status'] == 'no-release'
    assert client.post('/update/apply', json={'confirm': True}).status_code == 409  # nothing staged yet
    assert client.post('/update/download').json()['version'] == '2.0.0'
    assert client.post('/update/apply', json={}).status_code == 400
    assert client.post('/update/apply', json={'confirm': True}).json()['applied'] == '2.0.0'
    assert client.post('/update/rollback', json={}).status_code == 400
    assert client.post('/update/rollback', json={'confirm': True}).json()['rolled_back_to'] == '1.9.0'
    assert client.post('/update/rollback', json={'confirm': True}).status_code == 409


def test_api_download_conflict_when_nothing_available(client, env):
    publish_stable(env, '1.0.0')
    r = client.post('/update/download')
    assert r.status_code == 409 and 'up-to-date' in r.json()['detail']


# --------------------------------------------------- units, schema, CI scripts


def test_timer_and_service_defaults():
    timer = (UNITS / 'gateos-update-check.timer').read_text(encoding='utf-8')
    svc = (UNITS / 'gateos-update-check.service').read_text(encoding='utf-8')
    apply_ = (UNITS / 'gateos-update-apply.service').read_text(encoding='utf-8')
    assert 'OnUnitActiveSec=6h' in timer and 'Persistent=true' in timer and 'RandomizedDelaySec' in timer
    assert 'WantedBy=timers.target' in timer
    assert 'ExecStart=/opt/gateos-venv/bin/gateos update tick' in svc
    assert 'Type=oneshot' in svc and 'NoNewPrivileges=true' in svc
    assert 'GATEOS_UPDATE_MODE' not in svc  # the default comes from code (notify), not the unit
    assert 'update apply --at-boot' in apply_ and 'Before=gateos-api.service' in apply_
    for text in (timer, svc, apply_):
        assert '\r' not in text


def test_units_enabled_by_image_hook():
    hook = (ROOT / 'iso/config/hooks/0100-gateos-manager.chroot').read_text(encoding='utf-8')
    assert 'systemctl enable gateos-update-check.timer' in hook
    assert 'systemctl enable gateos-update-apply.service' in hook


def test_default_mode_is_notify_in_code():
    assert updates.DEFAULT_MODE == 'notify'


def test_schema_accepts_new_fields_and_old_manifest():
    jsonschema = pytest.importorskip('jsonschema')
    schema = json.loads((ROOT / 'schemas/releases-manifest.schema.json').read_text())
    old = json.loads((ROOT / 'tests/fixtures/releases-manifest.json').read_text())
    jsonschema.validate(old, schema)
    new = json.loads(json.dumps(old))
    new['expiresAt'] = '2027-01-01T00:00:00Z'
    ch = new['channels']['stable']
    ch.update(
        maxUpgradeFrom='1.9.9',
        blockedFrom=['1.4.0'],
        channel='stable',
        compat={'arch': ['amd64'], 'minPython': '3.10', 'api': 1, 'os': ['ubuntu-24.04']},
    )
    jsonschema.validate(new, schema)
    ch['compat']['bogus'] = 1
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(new, schema)


def _load(name):
    path = ROOT / 'scripts' / 'ci' / name
    spec = importlib.util.spec_from_file_location(name.replace('-', '_').removesuffix('.py'), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_gen_release_manifest_writes_expiry(tmp_path):
    assets = tmp_path / 'assets'
    assets.mkdir()
    (assets / 'gate-os-2.0.0-amd64.iso').write_bytes(b'iso')
    chans = tmp_path / 'channels.json'
    chans.write_text(json.dumps({'stable': {'version': '2.0.0'}}))
    from update_helpers import write_pub

    write_pub(tmp_path / 'k.pub', new_key())
    base = [
        sys.executable, str(ROOT / 'scripts/ci/gen-release-manifest.py'),
        '--assets-dir', str(assets), '--channels', str(chans),
        '--public-key', str(tmp_path / 'k.pub'), '--github-base', BASE + '/v2.0.0',
    ]
    out = tmp_path / 'm.json'
    subprocess.run([*base, '--out', str(out), '--valid-days', '10'], check=True, capture_output=True)
    data = json.loads(out.read_text())
    assert re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', data['expiresAt'])
    subprocess.run([*base, '--out', str(out), '--valid-days', '0'], check=True, capture_output=True)
    assert 'expiresAt' not in json.loads(out.read_text())


def test_build_manifest_channel_info_declares_compat():
    mod = _load('build-manifest-from-releases.py')
    info = mod.channel_info({'tag_name': 'v2.0.0', 'published_at': 'x', 'html_url': 'https://h'}, [])
    assert info['compat'] == {'arch': ['amd64'], 'api': 1}


def test_updater_verifies_what_ci_script_signs(tmp_path):
    """Round trip: CI signing code -> in-system verification."""
    mod = _load('build-manifest-from-releases.py')
    from cryptography.hazmat.primitives import serialization

    key = new_key()
    pem = key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    ).decode()
    m = tmp_path / 'releases-manifest.json'
    m.write_text(json.dumps({'schemaVersion': 1, 'generatedAt': 'x', 'channels': {}}) + '\n')
    mod.sign(m, pem)
    keys = [key.public_key()]
    vm = updates.verify_manifest(m.read_bytes(), (tmp_path / 'releases-manifest.json.sig').read_text(), keys=keys)
    assert vm.data['schemaVersion'] == 1
    assert sign(key, b'x')  # helper sanity
