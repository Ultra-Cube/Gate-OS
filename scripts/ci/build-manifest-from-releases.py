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

"""Rebuild releases-manifest.json from GitHub Releases (all channels).

Runs in CI after a release is published (and on a schedule as a repair
pass). It is the single place that decides which release fronts each
channel, so the website, /api/releases.json and `gateos check-update`
never disagree.

Channel rules (see docs/releasing.md):
  stable  — latest non-prerelease `vX.Y.Z` release
  beta    — latest prerelease `v*` tag (covers -alpha.N/-beta.N/-rc.N)
  nightly — latest release tagged `nightly` (rolling prerelease)

For each channel's chosen release the script downloads only the small
assets (SHA256SUMS, signatures, SBOM, package lists — never the ISO) to
hash them, and takes the ISO hash from the SHA256SUMS content itself.

Usage:
  GH_TOKEN=... python3 build-manifest-from-releases.py \
      --public-key keys/release-signing.pub \
      --signing-key "$RELEASE_SIGNING_KEY" \
      --out releases-manifest.json

Env:
  GH_TOKEN / GITHUB_TOKEN   GitHub API token (read releases; contents:write
                            only needed by the workflow that commits output)
  GITHUB_REPOSITORY         owner/repo (default Ultra-Cube/Gate-OS)
  MIRROR_URLS_JSON          optional {"<asset-name>": [{provider,url},...]} or
                            {"*": [...]} applied to every asset
  RELEASE_SIGNING_KEY       PEM Ed25519 private key (or path via --signing-key-pem-file)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

API = "https://api.github.com"
REPO = os.getenv("GITHUB_REPOSITORY", "Ultra-Cube/Gate-OS")
MAX_SMALL_ASSET = 8 * 1024 * 1024  # hash anything smaller; ISO hash comes via SHA256SUMS


def gh(path: str, token: str) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "gateos-manifest-builder",
    }
    if token and token != "public":
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(f"{API}{path}", headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:  # nosec B310
        return json.loads(resp.read().decode())


def classify(name: str) -> str | None:
    n = name.lower()
    if n.endswith(".iso"):
        return "iso"
    if n == "sha256sums" or n.endswith(".sha256") or n.endswith(".sha256sums"):
        return "checksums"
    if n.endswith(".sig"):
        return "signature"
    if "sbom" in n or n.endswith(".spdx.json") or n.endswith(".cdx.json"):
        return "sbom"
    if n == "releases-manifest.json":
        return "manifest"
    return None


def channel_of(release: dict) -> str | None:
    tag = release.get("tag_name", "")
    if tag == "nightly" or tag.startswith("nightly-"):
        return "nightly"
    if not re.fullmatch(r"v\d+\.\d+\.\d+([.-][0-9A-Za-z.-]+)?", tag):
        return None
    return "stable" if not release.get("prerelease") else "beta"


def pick_channels(releases: list[dict]) -> dict[str, dict | None]:
    """Latest published (non-draft) release per channel, by published_at."""
    best: dict[str, dict] = {}
    for r in releases:
        if r.get("draft"):
            continue
        ch = channel_of(r)
        if ch is None:
            continue
        cur = best.get(ch)
        if cur is None or (r.get("published_at") or "") > (cur.get("published_at") or ""):
            best[ch] = r
    return {ch: best.get(ch) for ch in ("stable", "beta", "nightly")}


def download(url: str, token: str) -> bytes:
    headers = {"User-Agent": "gateos-manifest-builder", "Accept": "application/octet-stream"}
    if token and token != "public":
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:  # nosec B310
        return resp.read()


def asset_entries(release: dict, token: str, mirrors: dict) -> list[dict]:
    tag = release["tag_name"]
    base = f"https://github.com/{REPO}/releases/download/{tag}"
    sums_text = None
    entries = []
    for a in release.get("assets", []):
        name = a["name"]
        kind = classify(name)
        if kind is None:
            continue
        url = a["browser_download_url"]
        size = a.get("size", 0)
        sha = ""
        if size <= MAX_SMALL_ASSET:
            try:
                data = download(url, token)
                sha = hashlib.sha256(data).hexdigest()
                if name.lower() == "sha256sums":
                    sums_text = data.decode("utf-8", "replace")
            except Exception as exc:  # noqa: BLE001 - record and continue
                print(f"::warning::could not hash {name}: {exc}", file=sys.stderr)
        entries.append({"kind": kind, "name": name, "size": size,
                        "sha256": sha, "_url": url, "_dl": None})
    # ISO hashes live inside SHA256SUMS; fill them in now.
    if sums_text:
        for line in sums_text.splitlines():
            parts = line.split()
            if len(parts) >= 2:
                fname = parts[-1].lstrip("*").removeprefix("./")
                for e in entries:
                    if e["name"] == fname and not e["sha256"]:
                        e["sha256"] = parts[0].lower()
    out = []
    for e in entries:
        name = e["name"]
        urls = [{"provider": "github", "url": f"{base}/{name}"}]
        for extra in mirrors.get(name, mirrors.get("*", [])):
            urls.append({"provider": extra["provider"], "url": extra["url"]})
        item = {"kind": e["kind"], "name": name, "size": e["size"],
                "sha256": e["sha256"], "urls": urls}
        if e["kind"] == "signature":
            item["signatureUrl"] = urls[0]["url"]
        out.append(item)
    return out


def codename_for(version: str) -> str:
    major = int(version.split(".")[0]) if version else 0
    return "Steel Gate" if major >= 2 else "Iron Gate"


def channel_info(release: dict, assets: list[dict]) -> dict:
    tag = release["tag_name"]
    version = tag.lstrip("v")
    return {
        "version": version,
        "codename": codename_for(version),
        "releasedAt": release.get("published_at") or "",
        "notesUrl": release.get("html_url", ""),
        "minUpgradeFrom": None,
        "securityFix": False,
        "tag": tag,
        # Host requirements the in-system updater checks before offering the
        # release. Only facts that are true of every Gate-OS ISO today.
        "compat": {"arch": ["amd64"], "api": 1},
        "assets": assets,
    }


def fingerprint(pubkey_path: Path) -> str:
    from cryptography.hazmat.primitives import serialization

    key = serialization.load_pem_public_key(pubkey_path.read_bytes())
    raw = key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def sign(path: Path, key_pem: str) -> None:
    import base64

    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    priv = serialization.load_pem_private_key(key_pem.encode(), password=None)
    if not isinstance(priv, Ed25519PrivateKey):
        raise SystemExit("release signing key must be Ed25519")
    sig = priv.sign(path.read_bytes())
    path.with_name(path.name + ".sig").write_text(base64.b64encode(sig).decode() + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--public-key", required=True, type=Path)
    ap.add_argument("--signing-key", default=os.getenv("RELEASE_SIGNING_KEY"),
                    help="PEM Ed25519 private key content, or path if it exists on disk")
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    token = os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN") or "public"

    releases = gh(f"/repos/{REPO}/releases?per_page=100", token)
    chosen = pick_channels(releases)

    mirrors = {}
    raw = os.getenv("MIRROR_URLS_JSON")
    if raw:
        mirrors = json.loads(raw)

    channels = {}
    for ch in ("stable", "beta", "nightly"):
        rel = chosen[ch]
        if rel is None:
            channels[ch] = None
            continue
        assets = asset_entries(rel, token, mirrors)
        if not any(a["kind"] == "iso" for a in assets):
            print(f"::warning::{ch} release {rel['tag_name']} has no ISO asset; channel left empty",
                  file=sys.stderr)
            channels[ch] = None
            continue
        channels[ch] = channel_info(rel, assets)

    now = datetime.now(timezone.utc)
    manifest = {
        "schemaVersion": 1,
        "generatedAt": now.isoformat().replace("+00:00", "Z"),
        # The nightly repair pass rebuilds this daily; clients reject a feed
        # that has not been refreshed for a month (stale-mirror replay).
        "expiresAt": (now + timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "channels": channels,
        "publicKeyFingerprint": fingerprint(args.public_key),
    }
    args.out.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"wrote {args.out}")
    for ch, info in channels.items():
        print(f"  {ch}: {info['tag'] if info else '— (no release yet)'}")

    key = args.signing_key
    if key:
        pem_path = Path(key)
        pem = pem_path.read_text() if pem_path.exists() else key
        sign(args.out, pem)
        print(f"signed -> {args.out}.sig")
    return 0


if __name__ == "__main__":
    sys.exit(main())
