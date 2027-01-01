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

"""Shared helpers for the update-system tests (no real network, real Ed25519)."""

from __future__ import annotations

import base64
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from gateos_manager import updates

MANIFEST_URL = 'https://example.test/releases-manifest.json'
BASE = 'https://github.com/Ultra-Cube/Gate-OS/releases/download'
ISO_BYTES = b'gate-os-iso-payload' * 50
NOW = datetime(2026, 12, 20, 12, 0, 0, tzinfo=timezone.utc)


def new_key() -> Ed25519PrivateKey:
    return Ed25519PrivateKey.generate()


def write_pub(path: Path, key: Ed25519PrivateKey, comment: bool = True) -> None:
    pem = key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(('# test key\n' if comment else '') + pem, encoding='utf-8')


def fp(key: Ed25519PrivateKey) -> str:
    return updates.key_fingerprint(key.public_key())


def sign(key: Ed25519PrivateKey, data: bytes) -> str:
    return base64.b64encode(key.sign(data)).decode() + '\n'


def entry(version='2.0.0', *, channel_tag=None, iso=ISO_BYTES, key=None, **over) -> tuple[dict, dict]:
    """Return (channel entry, {url: bytes}) for a release signed by *key*."""
    tag = channel_tag or f'v{version}'
    iso_name = f'gate-os-{version}-amd64.iso'
    sums = f'{hashlib.sha256(iso).hexdigest()}  {iso_name}\n'.encode()
    sig = sign(key, sums).encode()
    files = {iso_name: iso, 'SHA256SUMS': sums, 'SHA256SUMS.sig': sig}

    def asset(kind, name):
        data = files[name]
        return {
            'kind': kind,
            'name': name,
            'size': len(data),
            'sha256': hashlib.sha256(data).hexdigest(),
            'urls': [
                {'provider': 'mirror', 'url': f'https://mirror.test/{name}'},
                {'provider': 'github', 'url': f'{BASE}/{tag}/{name}'},
                {'provider': 'torrent', 'url': 'magnet:?xt=urn:btih:abc'},
            ],
        }

    e = {
        'version': version,
        'codename': 'Steel Gate',
        'releasedAt': '2026-12-01T00:00:00Z',
        'notesUrl': f'https://github.com/Ultra-Cube/Gate-OS/releases/tag/{tag}',
        'minUpgradeFrom': None,
        'securityFix': False,
        'tag': tag,
        'compat': {'arch': ['amd64'], 'api': 1},
        'assets': [
            asset('iso', iso_name),
            asset('checksums', 'SHA256SUMS'),
            asset('signature', 'SHA256SUMS.sig'),
        ],
    }
    e.update(over)
    net = {u['url']: files[a['name']] for a in e['assets'] for u in a['urls'] if u['provider'] != 'torrent'}
    return e, net


def manifest_bytes(key, channels=None, *, fingerprint=True, expires=None, **top) -> bytes:
    m = {
        'schemaVersion': 1,
        'generatedAt': '2026-12-19T00:00:00Z',
        'channels': channels if channels is not None else {'stable': None, 'beta': None, 'nightly': None},
    }
    if fingerprint:
        m['publicKeyFingerprint'] = fp(key)
    if expires is not None:
        m['expiresAt'] = expires
    m.update(top)
    return (json.dumps(m, indent=2) + '\n').encode()


class World:
    """A fake internet: URL -> bytes | Exception, plus a record of requests."""

    def __init__(self, key):
        self.key = key
        self.files: dict[str, bytes | Exception] = {}
        self.requests: list[str] = []

    def publish(self, channels, *, sig=True, key=None, **kw):
        raw = manifest_bytes(self.key, channels, **kw)
        self.files[MANIFEST_URL] = raw
        if sig:
            self.files[MANIFEST_URL + '.sig'] = sign(key or self.key, raw).encode()

    def get(self, url, *, max_bytes, timeout=10):
        self.requests.append(url)
        item = self.files.get(url, updates.HttpStatusError(404, url))
        if isinstance(item, Exception):
            raise item
        return item

    def download(self, url, dest, *, max_bytes, timeout=30):
        self.requests.append(url)
        item = self.files.get(url, updates.HttpStatusError(404, url))
        if isinstance(item, Exception):
            raise item
        if len(item) > max_bytes:
            raise updates.updater.UpdateError('Download exceeds the size declared in the manifest')
        dest.write_bytes(item)
        return hashlib.sha256(item).hexdigest(), len(item)


def later(hours=0, days=0) -> str:
    return (NOW + timedelta(hours=hours, days=days)).strftime('%Y-%m-%dT%H:%M:%SZ')
