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

"""In-system update detection, staging, apply and rollback.

Layered on :mod:`gateos_manager.updater` (which keeps the legacy
``check-update`` / ``apply-update`` commands working). This module adds the
verified path used by ``gateos update ...``, the ``/update/*`` API and the
systemd timer:

* ``check``    fetch the releases manifest, verify its detached Ed25519
               signature against the in-image public keys, reject unsigned,
               unknown-key and expired manifests, then decide whether the
               newest release for the configured channel is *compatible*.
* ``download`` fetch the ISO into a staging directory, verify SHA256SUMS
               (signed) and the ISO hash, then publish the staging directory
               atomically. A failure leaves nothing behind.
* ``apply``    re-verify everything that was staged, then hand the payload
               to the apply backend (``GATEOS_UPDATE_APPLY_HOOK``). A failed
               apply is rolled back and the previous version stays current.
* ``rollback`` return to the previous version through the same backend.

Modes (``manual`` / ``notify`` / ``auto``) only change what the periodic
``tick`` does. Nothing is ever applied automatically unless the mode is
``auto``, the release is compatible and the signature chain verified.

Environment (all optional):
    GATEOS_UPDATE_MODE        override the configured mode
    GATEOS_UPDATE_CHANNEL     override the configured channel
    GATEOS_UPDATE_MANIFEST    manifest URL override
    GATEOS_UPDATE_STATE_DIR   state + config (default /var/lib/gateos/update)
    GATEOS_UPDATE_DIR         cache root; staging lives in <dir>/staging
    GATEOS_UPDATE_PUBLIC_KEY  image signing key (/etc/gateos/keys/signing.pub)
    GATEOS_UPDATE_RELEASE_KEY release key (/etc/gateos/keys/release.pub)
    GATEOS_UPDATE_APPLY_HOOK  apply backend (/usr/lib/gateos/update-apply)
    GATEOS_UPDATE_DISABLE     '1' turns every check into a no-op
"""

from __future__ import annotations

import base64
import binascii
import contextlib
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from gateos_manager import semver, updater

try:  # POSIX only; the update stack targets Linux, Windows is dev-only
    import fcntl
except ImportError:  # pragma: no cover
    fcntl = None  # type: ignore[assignment]

CHANNELS = ('stable', 'beta', 'nightly')
MODES = ('manual', 'notify', 'auto')
DEFAULT_MODE = 'notify'
DEFAULT_CHANNEL = 'stable'
CHOICES = ('accept', 'later', 'skip')
# Version of the local control API contract; releases may require a newer one.
API_VERSION = 1
RELEASES_PAGE_URL = 'https://github.com/Ultra-Cube/Gate-OS/releases'
DEFAULT_APPLY_HOOK = '/usr/lib/gateos/update-apply'
MAX_MANIFEST_BYTES = 1024 * 1024
MAX_SMALL_ASSET_BYTES = 1024 * 1024
MAX_PAYLOAD_BYTES = 16 * 1024**3
DEFER_HOURS = 24

_ASSET_NAME = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._-]{0,200}$')
_SHA256 = re.compile(r'^[0-9a-f]{64}$')


class OfflineError(updater.UpdateError):
    """The network is unreachable (no route, DNS failure, timeout)."""


class ManifestRejected(updater.UpdateError):
    """The manifest failed a trust check. ``code`` says which one."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


class HttpStatusError(updater.UpdateError):
    def __init__(self, status: int, url: str) -> None:
        super().__init__(f'HTTP {status} for {url}')
        self.status = status


# --------------------------------------------------------------------- paths


def state_dir() -> Path:
    return Path(os.getenv('GATEOS_UPDATE_STATE_DIR', '/var/lib/gateos/update'))


def staging_root() -> Path:
    return Path(os.getenv('GATEOS_UPDATE_DIR', '/var/cache/gateos/updates')) / 'staging'


def trusted_key_paths() -> list[Path]:
    """Public keys a manifest or checksum signature may verify against."""
    return [
        Path(os.getenv('GATEOS_UPDATE_PUBLIC_KEY', '/etc/gateos/keys/signing.pub')),
        Path(os.getenv('GATEOS_UPDATE_RELEASE_KEY', '/etc/gateos/keys/release.pub')),
    ]


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _parse_time(text: Any) -> datetime | None:
    if not isinstance(text, str):
        return None
    try:
        dt = datetime.fromisoformat(text.replace('Z', '+00:00'))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


# ---------------------------------------------------------------- JSON state


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name + '.', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


def _read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def load_state() -> dict:
    return _read_json(state_dir() / 'state.json')


def save_state(state: dict) -> None:
    _atomic_write(state_dir() / 'state.json', json.dumps(state, indent=2, sort_keys=True) + '\n')


@contextlib.contextmanager
def _locked():
    """Serialise download/apply/rollback (timer vs. CLI vs. API)."""
    if fcntl is None:  # pragma: no cover
        yield
        return
    state_dir().mkdir(parents=True, exist_ok=True)
    with open(state_dir() / 'lock', 'a+') as fh:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise updater.UpdateError('Another update operation is running') from exc
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


# -------------------------------------------------------------------- config


@dataclass
class UpdateConfig:
    mode: str = DEFAULT_MODE
    channel: str = DEFAULT_CHANNEL
    manifest_url: str = ''
    release_page_url: str = RELEASES_PAGE_URL


def _valid_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    return parsed.scheme == 'https' and bool(parsed.netloc)


def load_config() -> UpdateConfig:
    """Config file first, then environment. Garbage never selects ``auto``."""
    raw = _read_json(state_dir() / 'config.json')
    mode = os.getenv('GATEOS_UPDATE_MODE') or raw.get('mode')
    channel = os.getenv('GATEOS_UPDATE_CHANNEL') or raw.get('channel')
    url = os.getenv('GATEOS_UPDATE_MANIFEST')
    if url is None:
        url = raw.get('manifest_url') or updater._DEFAULT_MANIFEST_FEED
    page = raw.get('release_page_url')
    return UpdateConfig(
        mode=mode if mode in MODES else DEFAULT_MODE,
        channel=channel if channel in CHANNELS else DEFAULT_CHANNEL,
        manifest_url=str(url),
        release_page_url=page if isinstance(page, str) and _valid_url(page) else RELEASES_PAGE_URL,
    )


def save_config(cfg: UpdateConfig) -> None:
    body = {
        'mode': cfg.mode,
        'channel': cfg.channel,
        'manifest_url': cfg.manifest_url,
        'release_page_url': cfg.release_page_url,
    }
    _atomic_write(state_dir() / 'config.json', json.dumps(body, indent=2) + '\n')


def set_mode(mode: str | None = None, *, channel: str | None = None) -> UpdateConfig:
    """Persist a new mode and/or channel. Raises on unknown values."""
    if mode is not None and mode not in MODES:
        raise updater.UpdateError(f'Unknown update mode: {mode} (use {", ".join(MODES)})')
    if channel is not None and channel not in CHANNELS:
        raise updater.UpdateError(f'Unknown update channel: {channel}')
    raw = _read_json(state_dir() / 'config.json')
    cfg = UpdateConfig(
        mode=raw.get('mode') if raw.get('mode') in MODES else DEFAULT_MODE,
        channel=raw.get('channel') if raw.get('channel') in CHANNELS else DEFAULT_CHANNEL,
        manifest_url=str(raw.get('manifest_url') or updater._DEFAULT_MANIFEST_FEED),
        release_page_url=(
            raw['release_page_url']
            if isinstance(raw.get('release_page_url'), str) and _valid_url(raw['release_page_url'])
            else RELEASES_PAGE_URL
        ),
    )
    if mode is not None:
        cfg.mode = mode
    if channel is not None:
        cfg.channel = channel
    save_config(cfg)
    return cfg


# ------------------------------------------------------------------- network


def _http_get(url: str, *, max_bytes: int, timeout: int = 10) -> bytes:
    """GET a small resource. Mapped errors: offline vs. HTTP status."""
    if not _valid_url(url):
        raise updater.UpdateError(f'Refusing non-HTTPS URL: {url}')
    req = urllib.request.Request(url, headers={'User-Agent': f'Gate-OS/{updater.__version__} updater'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # nosec B310 - https only
            data = resp.read(max_bytes + 1)
    except urllib.error.HTTPError as exc:
        raise HttpStatusError(exc.code, url) from exc
    except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as exc:
        raise OfflineError(f'Network unreachable: {exc}') from exc
    if len(data) > max_bytes:
        raise updater.UpdateError(f'Response too large: {url}')
    return data


def _http_download(url: str, dest: Path, *, max_bytes: int, timeout: int = 30) -> tuple[str, int]:
    """Stream *url* to *dest*; return (sha256 hex, size). Enforces a size cap."""
    if not _valid_url(url):
        raise updater.UpdateError(f'Refusing non-HTTPS URL: {url}')
    req = urllib.request.Request(url, headers={'User-Agent': f'Gate-OS/{updater.__version__} updater'})
    digest = hashlib.sha256()
    size = 0
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp, open(dest, 'wb') as out:  # nosec B310
            while chunk := resp.read(1024 * 1024):
                size += len(chunk)
                if size > max_bytes:
                    raise updater.UpdateError('Download exceeds the size declared in the manifest')
                digest.update(chunk)
                out.write(chunk)
    except urllib.error.HTTPError as exc:
        raise HttpStatusError(exc.code, url) from exc
    except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as exc:
        raise OfflineError(f'Download failed: {exc}') from exc
    return digest.hexdigest(), size


# ----------------------------------------------------------------- signatures


def _load_public_keys(paths: list[Path] | None = None) -> list[Any]:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    keys = []
    for path in paths if paths is not None else trusted_key_paths():
        try:
            text = path.read_text(encoding='utf-8')
        except OSError:
            continue
        pem = '\n'.join(ln for ln in text.splitlines() if not ln.lstrip().startswith('#'))
        try:
            key = serialization.load_pem_public_key(pem.encode())
        except ValueError:
            continue
        if isinstance(key, Ed25519PublicKey):
            keys.append(key)
    return keys


def key_fingerprint(key: Any) -> str:
    from cryptography.hazmat.primitives import serialization

    raw = key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


def verify_detached(payload: bytes, sig_text: str, keys: list[Any]) -> Any:
    """Return the key that verifies the base64 Ed25519 signature, else raise."""
    from cryptography.exceptions import InvalidSignature

    try:
        signature = base64.b64decode(sig_text.strip(), validate=True)
    except (binascii.Error, ValueError) as exc:
        raise updater.UpdateError('Signature is not valid base64') from exc
    for key in keys:
        try:
            key.verify(signature, payload)
        except InvalidSignature:
            continue
        return key
    raise updater.UpdateError('Signature does not verify against any trusted key')


@dataclass
class VerifiedManifest:
    data: dict
    raw: bytes
    sig: str
    fingerprint: str


def verify_manifest(
    raw: bytes,
    sig_text: str | None,
    *,
    now: datetime | None = None,
    keys: list[Any] | None = None,
    check_expiry: bool = True,
) -> VerifiedManifest:
    """Authenticate a releases manifest. Rejections carry a stable ``code``:
    ``unsigned``, ``no-trusted-key``, ``unknown-key``, ``bad-signature``,
    ``malformed``, ``expired``.
    """
    if not sig_text or not sig_text.strip():
        raise ManifestRejected('unsigned', 'Manifest is unsigned (no signature available)')
    keys = _load_public_keys() if keys is None else keys
    if not keys:
        raise ManifestRejected('no-trusted-key', 'No trusted public key is installed')
    try:
        signer = verify_detached(raw, sig_text, keys)
    except updater.UpdateError as exc:
        code, detail = 'bad-signature', str(exc)
        with contextlib.suppress(ValueError):
            claimed = json.loads(raw).get('publicKeyFingerprint')
            if isinstance(claimed, str) and claimed not in {key_fingerprint(k) for k in keys}:
                code, detail = 'unknown-key', f'Manifest is signed by an unknown key ({claimed})'
        raise ManifestRejected(code, detail) from exc
    # Authentic from here on.
    try:
        data = json.loads(raw)
    except ValueError as exc:
        raise ManifestRejected('malformed', 'Manifest is not valid JSON') from exc
    if not isinstance(data, dict) or data.get('schemaVersion') != 1 or not isinstance(
        data.get('channels'), dict
    ):
        raise ManifestRejected('malformed', 'Unsupported update manifest schema')
    fp = key_fingerprint(signer)
    claimed = data.get('publicKeyFingerprint')
    if claimed is not None and claimed != fp:
        raise ManifestRejected('unknown-key', 'Manifest fingerprint does not match its signing key')
    if check_expiry and 'expiresAt' in data:
        expires = _parse_time(data['expiresAt'])
        if expires is None:
            raise ManifestRejected('malformed', 'Manifest expiresAt is not a timestamp')
        if (now or _now()) >= expires:
            raise ManifestRejected('expired', f'Manifest expired at {data["expiresAt"]}')
    return VerifiedManifest(data=data, raw=raw, sig=sig_text.strip(), fingerprint=fp)


# -------------------------------------------------------------- compatibility


@dataclass
class Compat:
    ok: bool
    reason: str | None = None
    checks: list[str] = field(default_factory=list)


def host_arch() -> str:
    machine = platform.machine().lower()
    return {'x86_64': 'amd64', 'amd64': 'amd64', 'aarch64': 'arm64', 'arm64': 'arm64'}.get(
        machine, machine
    )


def host_os_id() -> str | None:
    """``ubuntu-24.04`` style id from os-release; None when unreadable."""
    path = Path(os.getenv('GATEOS_OS_RELEASE', '/etc/os-release'))
    try:
        lines = path.read_text(encoding='utf-8').splitlines()
    except OSError:
        return None
    vals = {}
    for ln in lines:
        k, sep, v = ln.partition('=')
        if sep:
            vals[k.strip()] = v.strip().strip('"')
    if 'ID' in vals and 'VERSION_ID' in vals:
        return f'{vals["ID"]}-{vals["VERSION_ID"]}'
    return None


def evaluate_compat(
    entry: dict,
    channel: str,
    installed: str,
    *,
    arch: str | None = None,
    python: tuple[int, int] | None = None,
    os_id: str | None = None,
) -> Compat:
    """Decide whether *installed* may move to the release described by *entry*.

    Checks, in order: channel, minUpgradeFrom, maxUpgradeFrom, blockedFrom,
    compat.arch, compat.minPython, compat.api, compat.os. A declared
    requirement the host cannot answer (e.g. unreadable os-release) counts as
    incompatible: unknown is not safe to auto-apply.
    """
    cur = semver.try_parse(installed)
    if cur is None:
        return Compat(False, f'Installed version {installed!r} is not a valid version')
    checks: list[str] = []

    def no(reason: str) -> Compat:
        return Compat(False, reason, checks)

    declared = entry.get('channel')
    if declared is not None and declared != channel:
        return no(f'Release is built for channel {declared}, not {channel}')
    checks.append('channel')

    for key, cmp_low in (('minUpgradeFrom', True), ('maxUpgradeFrom', False)):
        bound = entry.get(key)
        if bound is None:
            continue
        b = semver.try_parse(bound)
        if b is None:
            return no(f'{key} {bound!r} is not a valid version')
        if cmp_low and cur < b:
            return no(f'Installed {installed} is older than the minimum upgrade source {bound}; upgrade to {bound} first')
        if not cmp_low and cur > b:
            return no(f'Installed {installed} is newer than the maximum upgrade source {bound}')
        checks.append(key)
    blocked = entry.get('blockedFrom') or []
    for item in blocked:
        if semver.try_parse(item) == cur:
            return no(f'Upgrade from {installed} is blocked by this release')
    checks.append('blockedFrom')

    compat = entry.get('compat') or {}
    if 'arch' in compat:
        arch = arch or host_arch()
        if arch not in compat['arch']:
            return no(f'Release supports {", ".join(compat["arch"])}; this machine is {arch}')
        checks.append('arch')
    if 'minPython' in compat:
        py = python or (sys.version_info[0], sys.version_info[1])
        try:
            need = tuple(int(x) for x in str(compat['minPython']).split('.')[:2])
        except ValueError:
            return no(f'compat.minPython {compat["minPython"]!r} is invalid')
        if py < need:
            return no(f'Release needs Python {compat["minPython"]}+, found {py[0]}.{py[1]}')
        checks.append('python')
    if 'api' in compat:
        if not isinstance(compat['api'], int) or compat['api'] > API_VERSION:
            return no(f'Release needs control API v{compat["api"]}; installed API is v{API_VERSION}')
        checks.append('api')
    if 'os' in compat:
        os_id = os_id if os_id is not None else host_os_id()
        if os_id is None:
            return no('Release declares OS compatibility but this system\'s os-release is unreadable')
        if os_id not in compat['os']:
            return no(f'Release supports {", ".join(compat["os"])}; this system is {os_id}')
        checks.append('os')
    return Compat(True, None, checks)


# -------------------------------------------------------------------- check


@dataclass
class CheckResult:
    """Outcome of ``check``. ``status`` is one of: disabled, offline, rejected,
    error, no-release, up-to-date, available, incompatible."""

    status: str
    channel: str
    installed: str
    manifest_url: str
    release_page_url: str
    checked_at: str
    latest: str | None = None
    compatible: bool | None = None
    reason: str | None = None
    notes_url: str | None = None
    security_fix: bool = False
    signature_verified: bool = False
    key_fingerprint: str | None = None
    error_code: str | None = None
    asset_name: str | None = None
    size: int | None = None

    def to_dict(self) -> dict:
        return asdict(self)


def _notes_url(entry: dict, cfg: UpdateConfig) -> str:
    notes = entry.get('notesUrl')
    if isinstance(notes, str) and _valid_url(notes):
        return notes
    tag = entry.get('tag')
    if isinstance(tag, str) and re.fullmatch(r'[A-Za-z0-9._-]+', tag):
        return f'{cfg.release_page_url.rstrip("/")}/tag/{tag}'
    return cfg.release_page_url


def fetch_manifest(cfg: UpdateConfig, *, now: datetime | None = None) -> VerifiedManifest:
    """Download manifest + ``.sig`` and authenticate them."""
    if not cfg.manifest_url:
        raise updater.UpdateError('No manifest URL configured')
    raw = _http_get(cfg.manifest_url, max_bytes=MAX_MANIFEST_BYTES)
    try:
        sig = _http_get(cfg.manifest_url + '.sig', max_bytes=4096).decode('ascii', 'replace')
    except HttpStatusError as exc:
        if exc.status in (403, 404):
            raise ManifestRejected('unsigned', 'Manifest is unsigned (signature file not found)') from exc
        raise
    return verify_manifest(raw, sig, now=now)


def _uninstallable_reason(entry: dict, channel: str, version: str) -> str | None:
    """Why *entry* must not be offered, or None when it is installable.

    A release is skipped when it is a prerelease on the stable channel, or when
    it lacks any of the three assets staging needs: the ISO, the checksums file
    and its detached signature (each with at least one URL).
    """
    if entry.get('prerelease') is True and channel == 'stable':
        return f'Release {version} is a prerelease; skipped on the stable channel'
    assets = [a for a in entry.get('assets', []) if isinstance(a, dict)]
    for kind, label in (('iso', 'ISO image'), ('checksums', 'checksums file'), ('signature', 'signature')):
        if not any(a.get('kind') == kind and a.get('urls') for a in assets):
            return f'Release {version} skipped: no installable {label} asset published'
    return None


def evaluate(
    vm: VerifiedManifest, cfg: UpdateConfig, installed: str, *, now: datetime | None = None
) -> tuple[CheckResult, dict | None]:
    """Turn an authenticated manifest into a :class:`CheckResult` + the entry."""
    base = dict(
        channel=cfg.channel,
        installed=installed,
        manifest_url=cfg.manifest_url,
        release_page_url=cfg.release_page_url,
        checked_at=_iso(now or _now()),
        signature_verified=True,
        key_fingerprint=vm.fingerprint,
    )
    entry = vm.data['channels'].get(cfg.channel)
    if not isinstance(entry, dict):
        return CheckResult(status='no-release', reason=f'No release on channel {cfg.channel}', **base), None
    latest = str(entry.get('version', '')).lstrip('v')
    base.update(latest=latest, notes_url=_notes_url(entry, cfg), security_fix=bool(entry.get('securityFix')))
    iso = next((a for a in entry.get('assets', []) if a.get('kind') == 'iso'), None)
    if iso:
        base.update(asset_name=iso.get('name'), size=iso.get('size'))
    new, cur = semver.try_parse(latest), semver.try_parse(installed)
    if new is None:
        return CheckResult(
            status='incompatible', compatible=False, reason=f'Release version {latest!r} is invalid', **base
        ), entry
    if cur is not None and new <= cur:
        why = 'Already on the latest version' if new == cur else f'Installed {installed} is newer than channel release {latest}'
        return CheckResult(status='up-to-date', compatible=True, reason=why, **base), entry
    skip = _uninstallable_reason(entry, cfg.channel, latest)
    if skip:
        return CheckResult(status='no-release', reason=skip, **base), entry
    compat = evaluate_compat(entry, cfg.channel, installed)
    status = 'available' if compat.ok else 'incompatible'
    return CheckResult(status=status, compatible=compat.ok, reason=compat.reason, **base), entry


def check(
    cfg: UpdateConfig | None = None,
    *,
    installed: str | None = None,
    now: datetime | None = None,
    record: bool = True,
) -> CheckResult:
    """Check for an update. Never raises for network/trust problems: those are
    reported in ``status`` (``offline`` / ``rejected`` / ``error``)."""
    cfg = cfg or load_config()
    installed = installed or updater.__version__
    stamp = _iso(now or _now())
    base = dict(
        channel=cfg.channel,
        installed=installed,
        manifest_url=cfg.manifest_url,
        release_page_url=cfg.release_page_url,
        checked_at=stamp,
    )
    if os.getenv('GATEOS_UPDATE_DISABLE') == '1':
        return CheckResult(status='disabled', reason='Update checks are disabled (GATEOS_UPDATE_DISABLE=1)', **base)
    try:
        vm = fetch_manifest(cfg, now=now)
        result, _entry = evaluate(vm, cfg, installed, now=now)
    except OfflineError as exc:
        result = CheckResult(status='offline', reason=f'Offline: {exc}', **base)
    except ManifestRejected as exc:
        result = CheckResult(status='rejected', reason=str(exc), error_code=exc.code, **base)
    except updater.UpdateError as exc:
        result = CheckResult(status='error', reason=str(exc), error_code='error', **base)
    if record and result.status not in ('disabled',):
        state = load_state()
        state['lastCheck'] = result.to_dict()
        save_state(state)
    return result


# ------------------------------------------------------------------- staging


def _asset(entry: dict, kind: str, name: str | None = None) -> dict | None:
    for a in entry.get('assets', []):
        if a.get('kind') == kind and (name is None or a.get('name') == name):
            return a
    return None


def _asset_urls(asset: dict) -> list[str]:
    urls = asset.get('urls') or []
    ordered = []
    for provider in ('github', 'mirror'):  # torrents are not fetchable over HTTPS
        ordered += [u['url'] for u in urls if u.get('provider') == provider and 'url' in u]
    return ordered


def _checked_name(asset: dict) -> str:
    name = str(asset.get('name', ''))
    if not _ASSET_NAME.fullmatch(name):
        raise updater.UpdateError(f'Unsafe asset name in manifest: {name!r}')
    return name


def _fetch_small(asset: dict) -> bytes:
    """Fetch a small asset from the first working URL; hash must match the manifest."""
    last: Exception | None = None
    for url in _asset_urls(asset):
        try:
            data = _http_get(url, max_bytes=MAX_SMALL_ASSET_BYTES)
        except updater.UpdateError as exc:
            last = exc
            continue
        want = str(asset.get('sha256', ''))
        if not _SHA256.fullmatch(want) or hashlib.sha256(data).hexdigest() != want:
            raise updater.UpdateError(f'SHA-256 mismatch for {asset.get("name")}')
        return data
    raise (last or updater.UpdateError(f'No download URL for {asset.get("name")}'))


def _sum_for(sums: bytes, name: str) -> str | None:
    for line in sums.decode('utf-8', 'replace').splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[-1].lstrip('*').removeprefix('./') == name:
            h = parts[0].lower()
            return h if _SHA256.fullmatch(h) else None
    return None


def staged_info() -> dict | None:
    st = load_state().get('staged')
    return st if isinstance(st, dict) else None


def download(
    cfg: UpdateConfig | None = None, *, installed: str | None = None, now: datetime | None = None
) -> dict:
    """Download, verify and stage the newest compatible release.

    Everything is built in ``<version>.partial`` and renamed into place only
    after the signed checksums and the payload hash verified, so an
    interrupted or failed download never leaves a usable-looking directory.
    """
    cfg = cfg or load_config()
    installed = installed or updater.__version__
    if os.getenv('GATEOS_UPDATE_DISABLE') == '1':
        raise updater.UpdateError('Update checks are disabled (GATEOS_UPDATE_DISABLE=1)')
    with _locked():
        vm = fetch_manifest(cfg, now=now)  # fresh and authenticated; stored data is never trusted
        result, entry = evaluate(vm, cfg, installed, now=now)
        if result.status != 'available' or entry is None:
            raise updater.UpdateError(f'Nothing to download ({result.status}): {result.reason}')
        version = result.latest or ''
        current = staged_info()
        if current and current.get('version') == version and (staging_root() / version).is_dir():
            return current
        iso = _asset(entry, 'iso')
        sums = _asset(entry, 'checksums', 'SHA256SUMS') or _asset(entry, 'checksums')
        sig = _asset(entry, 'signature', f'{sums["name"]}.sig' if sums else None) or _asset(entry, 'signature')
        if not (iso and sums and sig):
            raise updater.UpdateError('Release lacks an ISO, checksums or signature asset; refusing to stage')
        iso_name, sums_name, sig_name = _checked_name(iso), _checked_name(sums), _checked_name(sig)
        size = int(iso.get('size') or 0)
        cache = staging_root()
        cache.mkdir(parents=True, exist_ok=True)
        free = shutil.disk_usage(cache).free
        if size and free < int(size * 1.1):
            raise updater.UpdateError(f'Not enough disk space: need {size} bytes, {free} free')

        partial = cache / f'{version}.partial'
        final = cache / version
        shutil.rmtree(partial, ignore_errors=True)
        partial.mkdir()
        try:
            sums_bytes = _fetch_small(sums)
            sig_bytes = _fetch_small(sig)
            try:
                verify_detached(sums_bytes, sig_bytes.decode('ascii', 'replace'), _load_public_keys())
            except updater.UpdateError as exc:
                raise updater.UpdateError(f'{sums_name} signature check failed: {exc}') from exc
            expected = _sum_for(sums_bytes, iso_name)
            if expected is None:
                raise updater.UpdateError(f'{iso_name} is not listed in the signed {sums_name}')
            declared = str(iso.get('sha256') or '')
            if declared and declared != expected:
                raise updater.UpdateError('Manifest and signed checksums disagree about the ISO hash')
            digest, got = '', 0
            last: Exception | None = None
            for url in _asset_urls(iso):
                try:
                    digest, got = _http_download(url, partial / iso_name, max_bytes=size or MAX_PAYLOAD_BYTES)
                    last = None
                    break
                except updater.UpdateError as exc:
                    last = exc
            if last is not None or not digest:
                raise last or updater.UpdateError('No download URL for the ISO')
            if digest != expected:
                raise updater.UpdateError('SHA-256 verification failed for the downloaded ISO')
            if size and got != size:
                raise updater.UpdateError('Downloaded size differs from the manifest')
            (partial / sums_name).write_bytes(sums_bytes)
            (partial / sig_name).write_bytes(sig_bytes)
            (partial / 'releases-manifest.json').write_bytes(vm.raw)
            (partial / 'releases-manifest.json.sig').write_text(vm.sig + '\n', encoding='ascii')
            meta = {
                'version': version,
                'tag': entry.get('tag') or f'v{version}',
                'channel': cfg.channel,
                'payload': iso_name,
                'checksums': sums_name,
                'signature': sig_name,
                'sha256': expected,
                'size': got,
                'stagedAt': _iso(now or _now()),
                'dir': str(final),
            }
            (partial / 'stage.json').write_text(json.dumps(meta, indent=2) + '\n', encoding='utf-8')
            shutil.rmtree(final, ignore_errors=True)
            os.replace(partial, final)
        except BaseException:
            shutil.rmtree(partial, ignore_errors=True)
            raise
        state = load_state()
        state['staged'] = meta
        state['applyAtBoot'] = False
        save_state(state)
        return meta


def verify_staged(meta: dict, *, keys: list[Any] | None = None) -> tuple[VerifiedManifest, dict]:
    """Re-verify a staged update from the files on disk. Returns (manifest, entry)."""
    root = staging_root().resolve()
    stage = Path(str(meta.get('dir', ''))).resolve()
    if stage.parent != root or not stage.is_dir():
        raise updater.UpdateError('Staged update is missing or outside the staging directory')
    for key in ('payload', 'checksums', 'signature'):
        if not _ASSET_NAME.fullmatch(str(meta.get(key, ''))):
            raise updater.UpdateError('Staged metadata contains an unsafe file name')
    keys = _load_public_keys() if keys is None else keys
    try:
        vm = verify_manifest(
            (stage / 'releases-manifest.json').read_bytes(),
            (stage / 'releases-manifest.json.sig').read_text(encoding='ascii'),
            keys=keys,
            check_expiry=False,  # an offline install may happen after expiry; the signature still binds it
        )
        sums = (stage / meta['checksums']).read_bytes()
        verify_detached(sums, (stage / meta['signature']).read_text(encoding='ascii'), keys)
        payload = stage / meta['payload']
        digest = hashlib.sha256()
        with open(payload, 'rb') as fh:
            while chunk := fh.read(1024 * 1024):
                digest.update(chunk)
    except OSError as exc:
        raise updater.UpdateError(f'Staged update is incomplete: {exc}') from exc
    expected = _sum_for(sums, meta['payload'])
    if expected is None or digest.hexdigest() != expected:
        raise updater.UpdateError('Staged payload failed SHA-256 verification')
    entry = vm.data['channels'].get(meta.get('channel'))
    if not isinstance(entry, dict) or str(entry.get('version', '')).lstrip('v') != meta.get('version'):
        raise updater.UpdateError('Staged update does not match its signed manifest')
    return vm, entry


# ------------------------------------------------------------ apply/rollback


def _hook() -> Path:
    hook = Path(os.getenv('GATEOS_UPDATE_APPLY_HOOK', DEFAULT_APPLY_HOOK))
    if not (hook.is_file() and os.access(hook, os.X_OK)):
        raise updater.UpdateError(
            f'No update apply backend installed at {hook}; nothing was changed'
        )
    return hook


def _run_hook(hook: Path, *args: str, timeout: int = 3600) -> tuple[bool, str]:
    try:
        proc = subprocess.run(  # noqa: S603 - fixed argv, no shell
            [str(hook), *args], capture_output=True, text=True, timeout=timeout, check=False
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return False, str(exc)
    return proc.returncode == 0, (proc.stderr or proc.stdout or '').strip()[-500:]


def inhibited() -> bool:
    """Safe-point veto: any file in /run/gateos/inhibit.d blocks auto-apply."""
    d = Path(os.getenv('GATEOS_UPDATE_INHIBIT_DIR', '/run/gateos/inhibit.d'))
    try:
        return any(d.iterdir())
    except OSError:
        return False


def apply(
    cfg: UpdateConfig | None = None, *, installed: str | None = None, now: datetime | None = None
) -> dict:
    """Apply the staged update. Raises :class:`UpdateError` on any failure and
    leaves the installed version unchanged (rolling back through the backend if
    it had started)."""
    cfg = cfg or load_config()
    installed = installed or updater.__version__
    with _locked():
        state = load_state()
        meta = state.get('staged')
        if not isinstance(meta, dict):
            raise updater.UpdateError('No staged update. Run `gateos update download` first')
        if (state_dir() / 'journal.json').exists():
            raise updater.UpdateError(
                'An earlier apply was interrupted; run `gateos update rollback` first'
            )
        _vm, entry = verify_staged(meta)
        compat = evaluate_compat(entry, str(meta['channel']), installed)
        new, cur = semver.try_parse(meta['version']), semver.try_parse(installed)
        if new is None or cur is None or new <= cur:
            raise updater.UpdateError(f'Staged {meta["version"]} is not newer than installed {installed}')
        if not compat.ok:
            raise updater.UpdateError(f'Staged update is not compatible: {compat.reason}')
        hook = _hook()
        journal = state_dir() / 'journal.json'
        _atomic_write(
            journal,
            json.dumps({'from': installed, 'to': meta['version'], 'startedAt': _iso(now or _now())}) + '\n',
        )
        payload = str(Path(meta['dir']) / meta['payload'])
        ok, out = _run_hook(hook, 'apply', '--version', meta['version'], '--payload', payload, '--previous', installed)
        if not ok:
            rolled, rout = _run_hook(hook, 'rollback', '--to', installed)
            if rolled:
                journal.unlink(missing_ok=True)
            state['lastError'] = {'at': _iso(now or _now()), 'op': 'apply', 'detail': out, 'rolledBack': rolled}
            save_state(state)
            tail = f'rolled back to {installed}' if rolled else f'ROLLBACK ALSO FAILED ({rout}); run `gateos update rollback`'
            raise updater.UpdateError(f'Apply failed ({out or "backend error"}); {tail}')
        history = state.get('history') if isinstance(state.get('history'), list) else []
        history.append({'version': meta['version'], 'previous': installed, 'appliedAt': _iso(now or _now())})
        state.update(history=history, applyAtBoot=False)
        state.pop('staged', None)
        state.pop('notification', None)
        state.pop('lastError', None)
        save_state(state)
        journal.unlink(missing_ok=True)
        (state_dir() / 'notification.json').unlink(missing_ok=True)
        shutil.rmtree(meta['dir'], ignore_errors=True)
        return {'applied': meta['version'], 'previous': installed, 'reboot_required': True}


def rollback(*, now: datetime | None = None) -> dict:
    """Return to the previous version via the apply backend."""
    with _locked():
        state = load_state()
        journal = state_dir() / 'journal.json'
        pending = _read_json(journal)
        history = state.get('history') if isinstance(state.get('history'), list) else []
        if pending.get('from'):
            target = str(pending['from'])
        elif history:
            target = str(history[-1].get('previous', ''))
        else:
            raise updater.UpdateError('Nothing to roll back to')
        if semver.try_parse(target) is None:
            raise updater.UpdateError('Recorded previous version is invalid; refusing to roll back')
        ok, out = _run_hook(_hook(), 'rollback', '--to', target)
        if not ok:
            raise updater.UpdateError(f'Rollback failed: {out or "backend error"}')
        if not pending and history:
            history.pop()
        state['history'] = history
        save_state(state)
        journal.unlink(missing_ok=True)
        return {'rolled_back_to': target, 'reboot_required': True, 'at': _iso(now or _now())}


# ------------------------------------------------------------ choices / tick


def set_choice(version: str, choice: str, *, now: datetime | None = None) -> dict:
    """Record the user's decision for one release: accept, later (24 h) or skip."""
    if choice not in CHOICES:
        raise updater.UpdateError(f'Unknown choice: {choice} (use {", ".join(CHOICES)})')
    if semver.try_parse(version) is None:
        raise updater.UpdateError(f'Invalid version: {version}')
    state = load_state()
    choices = state.get('choices') if isinstance(state.get('choices'), dict) else {}
    item: dict[str, Any] = {'choice': choice, 'at': _iso(now or _now())}
    if choice == 'later':
        item['until'] = _iso((now or _now()) + timedelta(hours=DEFER_HOURS))
    choices[version] = item
    state['choices'] = choices
    if choice == 'skip':
        state.pop('notification', None)
        (state_dir() / 'notification.json').unlink(missing_ok=True)
    save_state(state)
    return item


def _choice(state: dict, version: str, now: datetime) -> str | None:
    item = (state.get('choices') or {}).get(version)
    if not isinstance(item, dict):
        return None
    if item.get('choice') == 'later':
        until = _parse_time(item.get('until'))
        return 'later' if until and now < until else None
    return item.get('choice')


def tick(
    cfg: UpdateConfig | None = None, *, installed: str | None = None, now: datetime | None = None
) -> dict:
    """Periodic job (systemd timer). Harmless offline; never applies anything."""
    cfg = cfg or load_config()
    now = now or _now()
    if cfg.mode == 'manual':
        return {'action': 'skipped', 'mode': cfg.mode, 'reason': 'mode is manual: checks are user-initiated'}
    result = check(cfg, installed=installed, now=now)
    out: dict[str, Any] = {'action': 'checked', 'mode': cfg.mode, 'status': result.status}
    state = load_state()
    if result.status in ('up-to-date', 'no-release'):
        state.pop('notification', None)
        save_state(state)
        (state_dir() / 'notification.json').unlink(missing_ok=True)
        return out
    if result.status != 'available':
        return out  # offline / rejected / error / incompatible: already recorded, nothing to do
    version = result.latest or ''
    choice = _choice(state, version, now)
    if choice in ('skip', 'later'):
        out['suppressed'] = choice
        return out
    note = {
        'kind': 'available',
        'version': version,
        'channel': cfg.channel,
        'securityFix': result.security_fix,
        'notesUrl': result.notes_url,
        'since': (state.get('notification') or {}).get('since') or _iso(now),
    }
    state['notification'] = note
    save_state(state)
    _atomic_write(state_dir() / 'notification.json', json.dumps(note, indent=2) + '\n')
    out['notification'] = note
    if cfg.mode == 'auto':
        try:
            meta = download(cfg, installed=installed, now=now)
        except updater.UpdateError as exc:
            out['download_error'] = str(exc)
            return out
        state = load_state()
        state['applyAtBoot'] = True
        save_state(state)
        out.update(action='staged', staged=meta['version'], apply='at next boot (safe point)')
    return out


def apply_at_boot(cfg: UpdateConfig | None = None, *, installed: str | None = None) -> dict:
    """Boot-time safe point. Applies only in ``auto`` mode with a verified,
    compatible staged update and no inhibitor."""
    cfg = cfg or load_config()
    state = load_state()
    if cfg.mode != 'auto':
        return {'action': 'skipped', 'reason': f'mode is {cfg.mode}, not auto'}
    if not state.get('applyAtBoot') or not isinstance(state.get('staged'), dict):
        return {'action': 'skipped', 'reason': 'no update staged for boot-time apply'}
    if inhibited():
        return {'action': 'skipped', 'reason': 'an inhibitor is active'}
    return {'action': 'applied', **apply(cfg, installed=installed)}


# -------------------------------------------------------------------- status


def status(cfg: UpdateConfig | None = None) -> dict:
    """Everything the UI/CLI needs without touching the network."""
    cfg = cfg or load_config()
    state = load_state()
    note = state.get('notification') if isinstance(state.get('notification'), dict) else None
    staged = state.get('staged') if isinstance(state.get('staged'), dict) else None
    history = state.get('history') if isinstance(state.get('history'), list) else []
    return {
        'installed': updater.__version__,
        'mode': cfg.mode,
        'channel': cfg.channel,
        'manifest_url': cfg.manifest_url,
        'release_page_url': cfg.release_page_url,
        'last_check': state.get('lastCheck'),
        'badge': note is not None,
        'notification': note,
        'staged': staged,
        'apply_at_boot': bool(state.get('applyAtBoot')),
        'can_rollback': bool(history) or (state_dir() / 'journal.json').exists(),
        'history': history[-5:],
        'last_error': state.get('lastError'),
        'choices': state.get('choices') or {},
    }
