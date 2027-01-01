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

"""Containers are confined by default; relaxations are per-container and explicit."""
from __future__ import annotations

from gateos_manager.security.isolation import isolation_args


def _pairs(args):
    return list(zip(args, args[1:]))


def test_enforcing_default_drops_capabilities_and_locks_the_root(monkeypatch):
    monkeypatch.delenv('GATEOS_SECURITY_ENFORCE', raising=False)
    monkeypatch.delenv('GATEOS_SECURITY_READONLY', raising=False)
    args = isolation_args({'image': 'example'})
    assert ('--security-opt', 'no-new-privileges:true') in _pairs(args)
    assert ('--cap-drop', 'ALL') in _pairs(args)
    assert '--read-only' in args
    assert ('--tmpfs', '/tmp:rw,noexec,nosuid,nodev') in _pairs(args)


def test_manifest_can_add_named_capabilities_back(monkeypatch):
    monkeypatch.delenv('GATEOS_SECURITY_ENFORCE', raising=False)
    args = isolation_args({'capAdd': ['net_bind_service', 'SYS_NICE']})
    assert ('--cap-add', 'NET_BIND_SERVICE') in _pairs(args)
    assert ('--cap-add', 'SYS_NICE') in _pairs(args)


def test_capability_names_are_validated(monkeypatch):
    monkeypatch.delenv('GATEOS_SECURITY_ENFORCE', raising=False)
    args = isolation_args({'capAdd': ['ALL; rm -rf /', '--privileged', 42]})
    assert '--cap-add' not in args


def test_manifest_can_keep_a_writable_root(monkeypatch):
    monkeypatch.delenv('GATEOS_SECURITY_ENFORCE', raising=False)
    args = isolation_args({'readOnlyRootfs': False})
    assert '--read-only' not in args
    assert ('--cap-drop', 'ALL') in _pairs(args)


def test_strict_isolation_removes_the_network(monkeypatch):
    monkeypatch.delenv('GATEOS_SECURITY_ENFORCE', raising=False)
    args = isolation_args({'security': {'isolationLevel': 'strict'}})
    assert ('--network', 'none') in _pairs(args)


def test_permissive_posture_attaches_nothing(permissive_posture):
    assert isolation_args({'image': 'example'}) == []
