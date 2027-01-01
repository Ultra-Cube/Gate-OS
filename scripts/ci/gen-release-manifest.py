#!/usr/bin/env python3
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

"""Generate releases-manifest.json for Gate-OS.

Single contract consumed by the website, /api/releases.json and
`gateos check-update`. See schemas/releases-manifest.schema.json.

Usage:
    gen-release-manifest.py --assets-dir dist/release --channels channels.json \
        --public-key keys/release-signing.pub --out releases-manifest.json

channels.json maps channel -> {version, codename, releasedAt, notesUrl,
minUpgradeFrom, securityFix, tag, and optionally maxUpgradeFrom,
blockedFrom, channel, compat} or null for "no release yet".
Asset kinds are inferred from file names:
    *.iso            -> iso
    SHA256SUMS       -> checksums
    *.sig            -> signature (attached to the checksums/signature kind)
    *.spdx.json etc  -> sbom
    releases-manifest.json -> manifest
Extra mirror/torrent URLs can be supplied in channels.json per channel as
"mirrors": {"<asset name>": [{"provider": "mirror"|"torrent", "url": "..."}]}.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path


def classify(name: str) -> str | None:
    n = name.lower()
    if n.endswith('.iso'):
        return 'iso'
    if n == 'sha256sums' or n.endswith('.sha256') or n.endswith('.sha256sums'):
        return 'checksums'
    if n.endswith('.sig'):
        return 'signature'
    if 'sbom' in n or n.endswith('.spdx.json') or n.endswith('.cdx.json'):
        return 'sbom'
    if n == 'releases-manifest.json':
        return 'manifest'
    return None


def public_key_fingerprint(pubkey_path: Path) -> str:
    """SHA-256 fingerprint of the raw 32-byte Ed25519 key inside a PEM file."""
    from cryptography.hazmat.primitives import serialization

    key = serialization.load_pem_public_key(pubkey_path.read_bytes())
    raw = key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


def build_asset(path: Path, github_base: str, mirrors: dict | None) -> dict:
    data = path.read_bytes()
    kind = classify(path.name)
    if kind is None:
        raise SystemExit(f'unclassified asset name: {path.name}')
    urls = [{'provider': 'github', 'url': f'{github_base}/{path.name}'}]
    for extra in (mirrors or {}).get(path.name, []):
        urls.append({'provider': extra['provider'], 'url': extra['url']})
    return {
        'kind': kind,
        'name': path.name,
        'size': len(data),
        'sha256': hashlib.sha256(data).hexdigest(),
        'urls': urls,
    }


def sign_manifest(manifest_path: Path, key_path: Path) -> Path:
    """Detached Ed25519 signature (base64) over the exact manifest bytes.

    Matches gateos_manager.security.signing: raw 64-byte Ed25519 signature,
    base64-encoded, written as <name>.sig next to the manifest.
    """
    import base64

    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    pem = key_path.read_bytes()
    if b'PRIVATE KEY' not in pem:
        raise SystemExit('signing key must be a PEM private key')
    priv = serialization.load_pem_private_key(pem, password=None)
    if not isinstance(priv, Ed25519PrivateKey):
        raise SystemExit('signing key must be Ed25519')
    sig = priv.sign(manifest_path.read_bytes())
    sig_path = manifest_path.with_name(manifest_path.name + '.sig')
    sig_path.write_text(base64.b64encode(sig).decode() + '\n')
    return sig_path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--assets-dir', required=True, type=Path)
    ap.add_argument(
        '--channels',
        required=True,
        type=Path,
        help="JSON: {channel: channelInfo|null, '_mirrors': {...}}",
    )
    ap.add_argument('--public-key', required=True, type=Path)
    ap.add_argument(
        '--github-base',
        required=True,
        help='e.g. https://github.com/Ultra-Cube/Gate-OS/releases/download/v2.0.0',
    )
    ap.add_argument(
        '--signing-key', type=Path, help='PEM Ed25519 private key; when set, writes .sig'
    )
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument(
        '--valid-days',
        type=int,
        default=30,
        help='Days until clients reject the manifest (expiresAt); 0 omits the field',
    )
    args = ap.parse_args()

    cfg = json.loads(args.channels.read_text())
    mirrors = cfg.pop('_mirrors', {})

    channel_names = ('stable', 'beta', 'nightly')
    unknown = set(cfg) - set(channel_names)
    if unknown:
        raise SystemExit(f'unknown channels: {sorted(unknown)}')

    files = sorted(p for p in args.assets_dir.iterdir() if p.is_file())
    assets = [
        build_asset(p, args.github_base, mirrors.get(p.name)) for p in files if classify(p.name)
    ]
    # A .sig pairs with its target: expose it via signatureUrl on every asset
    # of the same release is overkill; instead list sig assets and let consumers
    # match by name prefix. Keep it simple: signature assets carry their own entry.

    channels = {}
    for name in channel_names:
        info = cfg.get(name)
        if info is None:
            channels[name] = None
            continue
        info = dict(info)
        info.setdefault('tag', None)
        info['assets'] = assets
        channels[name] = info

    now = datetime.now(timezone.utc)
    manifest = {
        'schemaVersion': 1,
        'generatedAt': now.isoformat().replace('+00:00', 'Z'),
        'channels': channels,
        'publicKeyFingerprint': public_key_fingerprint(args.public_key),
    }
    if args.valid_days > 0:
        manifest['expiresAt'] = (now + timedelta(days=args.valid_days)).strftime('%Y-%m-%dT%H:%M:%SZ')

    text = json.dumps(manifest, indent=2) + '\n'
    args.out.write_text(text)
    print(f'wrote {args.out} ({len(assets)} assets)')

    if args.signing_key:
        sig = sign_manifest(args.out, args.signing_key)
        print(f'signed -> {sig}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
