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

import os

from gateos_manager.containers.manager import ContainerManager
from gateos_manager.security.isolation import isolation_args
from gateos_manager.watch.reloader import _Handler  # type: ignore


def test_container_manager_dry_run_start_stop():
    os.environ['GATEOS_CONTAINER_DRY_RUN'] = '1'
    manifest = {
        'name': 'dev',
        'containers': [
            {'name': 'redis', 'image': 'redis:7', 'ports': ['6379:6379'], 'env': {'FOO': 'BAR'}},
            {'name': 'api', 'image': 'busybox', 'command': 'sleep 1'}
        ]
    }
    mgr = ContainerManager()
    started = mgr.start(manifest, correlation_id='test')
    assert len(started) == 2
    status = mgr.status(manifest)
    assert all(v == 'running' for v in status.values())
    stopped = mgr.stop(manifest, correlation_id='test')
    assert len(stopped) == 2
    status = mgr.status(manifest)
    assert all(v == 'stopped' for v in status.values())


def test_isolation_stub_enabled(monkeypatch):
    os.environ['GATEOS_CONTAINER_DRY_RUN'] = '1'
    os.environ['GATEOS_SECURITY_ENFORCE'] = '1'
    manifest = {'name': 'secure', 'containers': [{'name': 'app', 'image': 'alpine'}]}
    mgr = ContainerManager()
    mgr.start(manifest, correlation_id='sec')
    # isolation stub does not change state; just ensure running
    status = mgr.status(manifest)
    assert list(status.values()) == ['running']


def test_isolation_args_attach_runtime_policy(monkeypatch):
    monkeypatch.setenv('GATEOS_SECURITY_ENFORCE', '1')
    args = isolation_args({
        'readOnlyRootfs': True,
        'security': {
            'appArmorProfile': 'gateos-env-security',
            'seccompProfile': 'gateos-security',
            'isolationLevel': 'strict',
        },
    })
    assert '--read-only' in args
    assert 'apparmor=gateos-env-security' in args
    assert 'seccomp=gateos-security' in args
    assert '--network' in args and 'none' in args


def test_watch_handler_triggers_callback(tmp_path):
    triggered = []
    def cb():
        triggered.append(1)
    handler = _Handler(cb)
    # simulate yaml file modified event
    class E:
        is_directory = False
        src_path = str(tmp_path / 'env.yaml')
    handler.on_any_event(E())
    assert triggered == [1]
