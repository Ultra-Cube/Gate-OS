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

"""
gateos_manager.updater
~~~~~~~~~~~~~~~~~~~~~~~
OTA (Over-The-Air) update mechanism stub.

When fully implemented this module will:
  1. Poll a release feed (GitHub Releases API / custom endpoint) for newer versions.
  2. Download the update package (deb / squashfs delta) to a staging directory.
  3. Verify the integrity (SHA-256 + Ed25519 signature) of the downloaded file.
  4. Apply the update at next boot or immediately (depending on update type).
  5. Support rollback to the previous version if the update fails.

For v1.0.0-beta this module provides:
  - Version comparison helper
  - Update check stub (returns NotImplemented in production)
  - CLI integration point (`gateos check-update`, `gateos apply-update`)

Environment variables:
    GATEOS_UPDATE_FEED   URL of the JSON release feed (default: signed
                         releases-manifest.json, falling back to GitHub Releases API)
    GATEOS_UPDATE_MANIFEST  Override the manifest feed URL ('' disables it)
    GATEOS_UPDATE_CHANNEL   Manifest channel: stable|beta|nightly (default: stable)
    GATEOS_UPDATE_DIR    Staging directory for downloaded packages (default: /var/cache/gateos/updates)
    GATEOS_UPDATE_DISABLE  Set to '1' to disable update checks
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from gateos_manager import __version__, semver
from gateos_manager.security import posture

logger = logging.getLogger(__name__)

_DEFAULT_FEED = 'https://api.github.com/repos/Ultra-Cube/Gate-OS/releases/latest'
# Signed releases-manifest.json feed (schemaVersion 1). The canonical copy
# lives on the `release-manifest` branch (updated by CI after every release);
# the website mirrors it at /api/releases.json. Set
# GATEOS_UPDATE_MANIFEST='' to force the legacy GitHub Releases feed.
_DEFAULT_MANIFEST_FEED = (
    'https://raw.githubusercontent.com/Ultra-Cube/Gate-OS/'
    'release-manifest/releases-manifest.json'
)
_DEFAULT_UPDATE_DIR = Path(os.getenv('GATEOS_UPDATE_DIR', '/var/cache/gateos/updates'))
_DEFAULT_UPDATE_PUBLIC_KEY = Path(
    os.getenv('GATEOS_UPDATE_PUBLIC_KEY', '/etc/gateos/keys/signing.pub')
)

_MANIFEST_CHANNELS = ('stable', 'beta', 'nightly')


class UpdateError(Exception):
    """Raised when an update check or application fails."""


@dataclass
class ReleaseInfo:
    """Information about an available release."""

    version: str
    tag: str
    download_url: str
    sha256_url: str
    sig_url: str
    prerelease: bool
    release_notes: str
    # Manifest-feed fields (None when the legacy GitHub Releases feed was used).
    manifest_channel: str | None = None
    # Name of the checksums asset the detached signature covers. In manifest
    # mode the .sig signs SHA256SUMS, not the multi-GB image itself.
    signed_payload_name: str | None = None
    # File name of the payload asset (e.g. the .iso name inside SHA256SUMS).
    asset_name: str | None = None


def _parse_version(v: str) -> tuple[int, ...]:
    """Parse a SemVer-ish string into a comparable tuple.

    Examples:
        "1.0.0-beta" → (1, 0, 0)
        "0.5.0" → (0, 5, 0)
    """
    clean = re.sub(r'[^0-9.]', '', v.lstrip('v'))
    parts = clean.split('.')
    try:
        return tuple(int(p) for p in parts[:3])
    except ValueError:
        return (0, 0, 0)


def is_newer(candidate: str, current: str = __version__) -> bool:
    """Return True if *candidate* version is newer than *current* version.

    Uses SemVer precedence including pre-releases (``2.0.0-alpha.2 <
    2.0.0-beta.1 < 2.0.0``) and accepts the PEP 440 spelling of the installed
    version (``2.0.0a2``). Strings that are not versions fall back to the
    legacy numeric-tuple comparison.
    """
    cand, cur = semver.try_parse(candidate), semver.try_parse(current)
    if cand is not None and cur is not None:
        return cand > cur
    return _parse_version(candidate) > _parse_version(current)


def _fetch_json(url: str, timeout: int) -> dict:
    req = urllib.request.Request(
        url,
        headers={'User-Agent': f'Gate-OS/{__version__} updater'},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # nosec B310
        return json.loads(resp.read().decode())


def _release_info_from_manifest(data: dict, channel: str) -> ReleaseInfo | None:
    """Build a ReleaseInfo from a releases-manifest.json payload.

    Returns None when the channel has no release ("no release yet" is a
    valid state, not an error) or the version is not newer.
    """
    if data.get('schemaVersion') != 1 or 'channels' not in data:
        raise UpdateError('Unsupported update manifest schema')
    info = data['channels'].get(channel)
    if info is None:
        return None

    remote_ver = str(info.get('version', '')).lstrip('v')
    if not is_newer(remote_ver):
        return None

    assets = info.get('assets', [])

    def pick(kind: str):
        return next((a for a in assets if a.get('kind') == kind), None)

    if info.get('prerelease') and channel == 'stable':
        logger.info('Skipping %s on the stable channel: marked prerelease', remote_ver)
        return None
    if not any(
        isinstance(a, dict) and a.get('kind') == 'iso' and a.get('urls') for a in assets
    ):
        logger.info('Skipping %s on %s: no installable ISO asset', remote_ver, channel)
        return None

    def best_url(asset) -> str:
        if not asset:
            return ''
        urls = asset.get('urls', [])
        # Prefer github, then mirror, then torrent — mirrors are fallbacks.
        for provider in ('github', 'mirror', 'torrent'):
            hit = next((u['url'] for u in urls if u.get('provider') == provider), None)
            if hit:
                return hit
        return urls[0]['url'] if urls else ''

    iso = pick('iso')
    checksums = pick('checksums')
    signature = pick('signature')

    return ReleaseInfo(
        version=remote_ver,
        tag=info.get('tag') or f'v{remote_ver}',
        download_url=best_url(iso),
        sha256_url=best_url(checksums),
        sig_url=best_url(signature),
        prerelease=channel != 'stable',
        release_notes=str(info.get('notesUrl') or ''),
        manifest_channel=channel,
        signed_payload_name=checksums.get('name') if checksums else None,
        asset_name=iso.get('name') if iso else None,
    )


def check_for_update(
    feed_url: str | None = None,
    *,
    channel: str | None = None,
    timeout: int = 5,
) -> ReleaseInfo | None:
    """Check for a newer version.

    Feed resolution order:
      1. Explicit ``feed_url`` argument or ``GATEOS_UPDATE_FEED`` — used
         as-is; if it returns a releases-manifest.json payload it is parsed
         as a manifest, otherwise as the legacy GitHub Releases API shape.
      2. ``GATEOS_UPDATE_MANIFEST`` (default: the signed site feed) — parsed
         as a manifest for ``GATEOS_UPDATE_CHANNEL`` (default ``stable``;
         ``beta``/``nightly`` opt into prerelease channels).
      3. Legacy GitHub Releases ``/releases/latest`` endpoint.

    Returns :class:`ReleaseInfo` if an update is available, ``None``
    otherwise (including a channel with no release yet). Raises
    :class:`UpdateError` on network or API errors.

    Set ``GATEOS_UPDATE_DISABLE=1`` to disable all update checks.
    """
    if os.getenv('GATEOS_UPDATE_DISABLE') == '1':
        return None

    channel = channel or os.getenv('GATEOS_UPDATE_CHANNEL', 'stable')
    if channel not in _MANIFEST_CHANNELS:
        raise UpdateError(f'Unknown update channel: {channel}')

    explicit = feed_url or os.getenv('GATEOS_UPDATE_FEED')
    manifest_url = os.getenv('GATEOS_UPDATE_MANIFEST', _DEFAULT_MANIFEST_FEED)

    try:
        if explicit:
            data = _fetch_json(explicit, timeout)
            if data.get('schemaVersion') == 1 and 'channels' in data:
                return _release_info_from_manifest(data, channel)
            return _release_info_from_github(data, channel)
        if manifest_url:
            try:
                data = _fetch_json(manifest_url, timeout)
            except UpdateError:
                raise
            except Exception:
                data = None
            if data is not None:
                sv = data.get('schemaVersion') if isinstance(data, dict) else None
                if sv == 1 and 'channels' in data:
                    return _release_info_from_manifest(data, channel)
                if sv is not None:
                    raise UpdateError('Unsupported update manifest schema')
                data = None  # not a manifest; try the legacy feed
        data = _fetch_json(os.getenv('GATEOS_UPDATE_FEED', _DEFAULT_FEED), timeout)
        return _release_info_from_github(data, channel)
    except urllib.error.URLError as exc:
        raise UpdateError(f'Update feed unavailable: {exc}') from exc
    except json.JSONDecodeError as exc:
        raise UpdateError(f'Malformed update feed response: {exc}') from exc


_INSTALLABLE_SUFFIXES = ('.iso', '.deb')


def _release_info_from_github(data: dict, channel: str = 'stable') -> ReleaseInfo | None:
    tag = data.get('tag_name', '')
    remote_ver = tag.lstrip('v')
    if not is_newer(remote_ver):
        return None
    if data.get('draft'):
        logger.info('Skipping %s: draft release', tag)
        return None
    if data.get('prerelease') and channel == 'stable':
        logger.info('Skipping %s on the stable channel: marked prerelease', tag)
        return None
    assets = [
        a for a in data.get('assets', [])
        if isinstance(a, dict) and a.get('name') and a.get('browser_download_url')
    ]
    # Only an installable artifact (.iso image or .deb package) makes a release
    # an update; a source-only or notes-only release is skipped.
    deb_asset = next(
        (a for a in assets if a['name'].lower().endswith(_INSTALLABLE_SUFFIXES)), None
    )
    if deb_asset is None:
        logger.info('Skipping %s: release has no installable (.iso/.deb) asset', tag)
        return None
    download_url = deb_asset['browser_download_url']
    sha256_url = next(
        (a['browser_download_url'] for a in assets if a['name'].endswith('.sha256')),
        '',
    )
    sig_url = next(
        (a['browser_download_url'] for a in assets if a['name'].endswith('.sig')),
        '',
    )

    return ReleaseInfo(
        version=remote_ver,
        tag=tag,
        download_url=download_url,
        sha256_url=sha256_url,
        sig_url=sig_url,
        prerelease=data.get('prerelease', False),
        release_notes=data.get('body', ''),
    )


def apply_update(release: ReleaseInfo, *, dry_run: bool = False) -> None:
    """Download and stage an update package for installation.

    In ``dry_run`` mode, only checks that the download URL is accessible.
    Does NOT reboot or apply; call ``schedule_apply()`` for that.

    Raises :class:`UpdateError` on any failure.
    """
    if not release.download_url:
        raise UpdateError('No download URL in release info')

    if dry_run:
        # Just check network reachability
        try:
            req = urllib.request.Request(
                release.download_url,
                method='HEAD',
                headers={'User-Agent': f'Gate-OS/{__version__} updater'},
            )
            urllib.request.urlopen(req, timeout=5)
        except urllib.error.URLError as exc:
            raise UpdateError(f'Download URL inaccessible: {exc}') from exc
        return

    # Verification follows the security posture rather than a switch nobody
    # set: before this, GATEOS_UPDATE_REQUIRE_VERIFY appeared in no unit file,
    # no packaging script and no workflow, so an update was staged for
    # installation without its signature ever being checked.
    require_verify = posture.required('GATEOS_UPDATE_REQUIRE_VERIFY')
    if require_verify and not release.sha256_url:
        raise UpdateError('Secure update mode requires a SHA-256 manifest URL')
    if require_verify and (not release.sig_url or not _DEFAULT_UPDATE_PUBLIC_KEY.exists()):
        raise UpdateError('Secure update mode requires an Ed25519 signature and public key')

    _DEFAULT_UPDATE_DIR.mkdir(parents=True, exist_ok=True)
    # Manifest feeds point at ISOs; legacy feeds point at .deb packages.
    # Prefer the manifest's asset name so the staged file matches the name
    # inside SHA256SUMS and schedule_apply() resolves it correctly.
    if release.asset_name:
        dest = _DEFAULT_UPDATE_DIR / Path(release.asset_name).name
    else:
        ext = Path(urllib.parse.urlparse(release.download_url).path).suffix or '.deb'
        dest = _DEFAULT_UPDATE_DIR / f'gateos-{release.version}{ext}'

    try:
        urllib.request.urlretrieve(release.download_url, dest)
    except urllib.error.URLError as exc:
        raise UpdateError(f'Download failed: {exc}') from exc

    checksum_bytes = b''
    if release.sha256_url:
        try:
            with urllib.request.urlopen(release.sha256_url, timeout=5) as response:  # nosec B310
                checksum_bytes = response.read()
            checksum_text = checksum_bytes.decode('utf-8')
            if release.asset_name:
                # SHA256SUMS format: "<hash>  <filename>" — match our asset.
                expected = next(
                    (
                        line.split()[0].lower()
                        for line in checksum_text.splitlines()
                        if line.strip()
                        and Path(line.split()[-1]).name == Path(release.asset_name).name
                    ),
                    '',
                )
            else:
                expected = next(
                    (line.split()[0] for line in checksum_text.splitlines() if line.strip()),
                    '',
                ).lower()
            if not expected:
                dest.unlink(missing_ok=True)
                raise UpdateError('SHA-256 verification failed: asset not in checksum manifest')
            actual = hashlib.sha256(dest.read_bytes()).hexdigest()
            if expected != actual:
                dest.unlink(missing_ok=True)
                raise UpdateError('SHA-256 verification failed')
        except urllib.error.URLError as exc:
            dest.unlink(missing_ok=True)
            raise UpdateError(f'Checksum manifest unavailable: {exc}') from exc
    elif require_verify:
        dest.unlink(missing_ok=True)
        raise UpdateError('Secure update mode requires checksum verification')

    if release.sig_url and require_verify:
        try:
            with urllib.request.urlopen(release.sig_url, timeout=5) as response:  # nosec B310
                signature_text = response.read().decode('utf-8').strip()
            if release.manifest_channel and checksum_bytes:
                # Manifest mode: the detached signature covers SHA256SUMS,
                # which in turn covers the payload — verify that chain.
                _verify_ed25519(checksum_bytes, signature_text, _DEFAULT_UPDATE_PUBLIC_KEY)
            else:
                _verify_ed25519(dest.read_bytes(), signature_text, _DEFAULT_UPDATE_PUBLIC_KEY)
        except urllib.error.URLError as exc:
            dest.unlink(missing_ok=True)
            raise UpdateError(f'Signature unavailable: {exc}') from exc
        except UpdateError:
            dest.unlink(missing_ok=True)
            raise

    # Legacy .deb markers were "<name>.ready" (suffix replaced); keep that
    # convention. Other payloads get "<name>.<ext>.ready" so schedule_apply()
    # can recover the exact staged file name.
    if dest.suffix == '.deb':
        marker = dest.with_suffix('.ready')
    else:
        marker = dest.with_name(dest.name + '.ready')
    marker.write_text(release.version)


def _verify_ed25519(payload: bytes, signature_text: str, public_key_path: Path) -> None:
    """Verify a base64-encoded detached Ed25519 signature for *payload*."""
    try:
        import base64

        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives import serialization

        signature = base64.b64decode(signature_text, validate=True)
        public_key = serialization.load_pem_public_key(public_key_path.read_bytes())
        public_key.verify(signature, payload)
    except (ValueError, OSError, InvalidSignature) as exc:
        raise UpdateError('Ed25519 signature verification failed') from exc


def schedule_apply() -> None:
    """Mark the staged update to be applied at next system boot.

    Strategy (in priority order):
      1. Write a systemd drop-in under
         ``/etc/systemd/system/gateos-api.service.d/apply-update.conf``
         so the service runs ``dpkg -i`` before the next start.
      2. Fall back to a plain flag file at
         ``<GATEOS_UPDATE_DIR>/apply-at-boot.flag`` (read by the
         gate-os-updater.service ExecStartPre script).

    Raises :class:`UpdateError` if no staged package is found.
    """
    import subprocess

    # Find the most recent staged .ready marker
    ready_files = sorted(_DEFAULT_UPDATE_DIR.glob('*.ready'))
    if not ready_files:
        raise UpdateError(
            'No staged update found. Run apply_update() first to download the package.'
        )

    ready_file = ready_files[-1]
    # New markers are "<payload>.<ext>.ready"; legacy markers were
    # "gateos-<ver>.ready" for a "gateos-<ver>.deb" payload. Try both.
    stem = ready_file.name[: -len('.ready')]
    candidates = [ready_file.with_name(stem), ready_file.with_name(stem + '.deb')]
    payload_file = next((c for c in candidates if c.exists()), candidates[0])

    if not payload_file.exists():
        raise UpdateError(
            f'Staged package missing: {payload_file}. Re-run apply_update() to re-download.'
        )

    # --- Strategy 1: systemd drop-in (dpkg packages only) ---
    if payload_file.suffix == '.deb':
        dropin_dir = Path('/etc/systemd/system/gateos-api.service.d')
        try:
            dropin_dir.mkdir(parents=True, exist_ok=True)
            dropin = dropin_dir / 'apply-update.conf'
            dropin.write_text(
                '[Service]\n'
                f'ExecStartPre=/usr/bin/dpkg -i {payload_file}\n'
                'ExecStartPre=/bin/rm -f '
                f'{payload_file} {ready_file} {dropin_dir}/apply-update.conf\n'
            )
            subprocess.run(
                ['systemctl', 'daemon-reload'],
                check=False,
                capture_output=True,
                timeout=5,
            )
            return
        except PermissionError:
            pass  # fallthrough to flag file strategy

    # --- Strategy 2: flag file ---
    _DEFAULT_UPDATE_DIR.mkdir(parents=True, exist_ok=True)
    flag = _DEFAULT_UPDATE_DIR / 'apply-at-boot.flag'
    flag.write_text(str(payload_file))
