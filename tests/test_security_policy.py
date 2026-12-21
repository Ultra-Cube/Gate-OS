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

import pytest

from gateos_manager.security.policy import SecurityPolicyError, validate_security_manifest


def test_security_policy_valid_capabilities():
    manifest = {
        "kind": "Environment",
        "spec": {
            "profile": {"category": "security"},
            "containers": [
                {"name": "tool", "image": "x", "capabilities": ["netraw", "pcap"]}
            ],
        },
    }
    # Should not raise
    validate_security_manifest(manifest)


def test_security_policy_invalid_capabilities():
    manifest = {
        "kind": "Environment",
        "spec": {
            "profile": {"category": "security"},
            "containers": [
                {"name": "tool", "image": "x", "capabilities": ["rootfs", "pcap"]}
            ],
        },
    }
    with pytest.raises(SecurityPolicyError):
        validate_security_manifest(manifest)


def test_security_policy_multiple_invalid_capabilities():
    manifest = {
        "kind": "Environment",
        "spec": {
            "profile": {"category": "security"},
            "containers": [
                {"name": "tool", "image": "x", "capabilities": ["rootfs", "privileged", "netraw"]}
            ],
        },
    }
    # Two invalid (rootfs, privileged) plus one allowed (netraw)
    with pytest.raises(SecurityPolicyError) as ei:
        validate_security_manifest(manifest)
    msg = str(ei.value)
    assert "rootfs" in msg and "privileged" in msg
