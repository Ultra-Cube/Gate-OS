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

"""Every shipped environment manifest is signed with the project key.

The live image enforces manifest signatures (gateos-api.service no longer
relaxes them), so an edited-but-unsigned manifest would make that
environment impossible to switch to. This test fails first, in seconds,
instead of in a booted image.

To re-sign after editing a manifest (the private key never enters the repo):
    gateos sign examples/environments/<name>.yaml --key-dir ~/.gateos/keys
"""
from __future__ import annotations

from pathlib import Path

import pytest

from gateos_manager.security.signing import SigningError, verify

KEY_DIR = Path('keys')
MANIFESTS = sorted(Path('examples/environments').glob('*.yaml'))


def test_public_key_is_in_the_repo_and_the_image():
    repo_key = KEY_DIR / 'signing.pub'
    image_key = Path('iso/config/includes.chroot/etc/gateos/keys/signing.pub')
    assert repo_key.is_file() and image_key.is_file()
    assert repo_key.read_bytes() == image_key.read_bytes()


def test_no_private_key_is_committed():
    found = [p for p in Path('.').rglob('signing.key') if '.git' not in p.parts]
    assert found == []


def test_all_seven_environments_are_present():
    assert len(MANIFESTS) == 7


@pytest.mark.parametrize('manifest', MANIFESTS, ids=lambda p: p.name)
def test_manifest_signature_verifies(manifest: Path):
    assert b'\r' not in manifest.read_bytes(), 'CRLF would invalidate the signature'
    try:
        verify(manifest, key_dir=KEY_DIR)
    except SigningError as exc:  # pragma: no cover - the failure message is the point
        pytest.fail(f'{manifest.name}: {exc}. Re-sign it (see this module docstring).')


def test_the_image_enforces_signatures():
    unit = Path(
        'iso/config/includes.chroot/usr/lib/systemd/system/gateos-api.service'
    ).read_text(encoding='utf-8')
    assert 'GATEOS_REQUIRE_MANIFEST_SIGNATURES=0' not in unit
