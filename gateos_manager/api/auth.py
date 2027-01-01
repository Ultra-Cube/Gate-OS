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

"""Authentication for the Gate-OS Control API.

Two mechanisms, in this order:

1. **Static token** — ``GATEOS_API_TOKEN``, or the first line of the file named
   by ``GATEOS_API_TOKEN_FILE``. The shipped systemd unit generates a 48-byte
   token into ``/var/lib/gateos/api.token`` on first start.
2. **OIDC bearer token** — enabled by ``GATEOS_OIDC_ISSUER``. The JWT is
   verified against the issuer's JWKS with a pinned algorithm set, a required
   audience and a required issuer.

Posture (see :mod:`gateos_manager.security.posture`):

* Enforcing (default, and what the ISO ships): no configured credential means
  **no access**. Authentication fails closed.
* Permissive (``GATEOS_SECURITY_ENFORCE=0``): with nothing configured, auth is
  disabled so a developer can run the API locally. The relaxation is logged.

Configuration:
  ``GATEOS_OIDC_ISSUER``      issuer URL, also the expected ``iss`` claim
  ``GATEOS_OIDC_CLIENT_ID``   expected ``aud`` claim — required, not optional
  ``GATEOS_OIDC_JWKS_URL``    override for the JWKS endpoint
  ``GATEOS_OIDC_ALGORITHMS``  comma-separated allowlist, default ``RS256``
"""
from __future__ import annotations

import json
import os
import secrets
import urllib.request

from gateos_manager.security import posture

# Algorithms that may ever be accepted. `none` is absent by construction, and
# the HMAC family is excluded because a JWKS-published symmetric key would let
# any holder of the public JWKS mint tokens.
_ALLOWED_ALGORITHMS = frozenset({'RS256', 'RS384', 'RS512', 'ES256', 'ES384', 'ES512', 'PS256', 'PS384', 'PS512'})
_DEFAULT_ALGORITHMS = ('RS256',)


def _load_token() -> str | None:
    file_path = os.getenv("GATEOS_API_TOKEN_FILE")
    if file_path and os.path.exists(file_path):  # pragma: no cover - simple IO
        try:
            with open(file_path, encoding="utf-8") as f:
                token = f.readline().strip()
                if token:
                    return token
        except OSError:
            return None
    env_token = os.getenv("GATEOS_API_TOKEN")
    if env_token:
        return env_token
    return None


def auth_configured() -> bool:
    """True when some credential mechanism is configured."""
    return _load_token() is not None or _oidc_enabled()


def verify_token(presented: str | None) -> bool:
    """Verify a presented static token.

    No caching: tests and `rotate_token` change the credential at runtime, and
    a cache would hand out access after a rotation.

    With nothing configured the answer depends on the posture. Returning True
    unconditionally — the previous behaviour — meant that forgetting to set a
    token turned every privileged route into an open endpoint.
    """
    required_token = _load_token()
    if required_token is None:
        if _oidc_enabled():
            # OIDC is configured; the static path must not grant access.
            return False
        if posture.enforcing():
            posture.warn_once(
                'api-no-credential',
                'no API token configured and GATEOS_SECURITY_ENFORCE is on: '
                'denying every request. Set GATEOS_API_TOKEN_FILE, or set '
                'GATEOS_SECURITY_ENFORCE=0 for local development.',
            )
            return False
        posture.warn_once(
            'api-auth-disabled',
            'API authentication is DISABLED: no token is configured and '
            'GATEOS_SECURITY_ENFORCE=0. Never run this configuration on a '
            'reachable network.',
        )
        return True
    if presented is None:
        return False
    # Constant-time: `==` on secrets leaks their length and prefix through
    # timing, which is cheap to fix and awkward to explain afterwards.
    return secrets.compare_digest(presented, required_token)


def rotate_token(*, new_token: str | None = None) -> str:
    """Generate and persist a new API token.

    If *new_token* is supplied it is used; otherwise a cryptographically random
    64-hex-character token is generated via :func:`secrets.token_hex`.

    The new token is written to GATEOS_API_TOKEN_FILE when that variable is set,
    or stored in GATEOS_API_TOKEN env var otherwise (in-process only — no disk
    persistence without a token file configured).

    Returns the new token string.
    """
    token = new_token if new_token is not None else secrets.token_hex(32)

    file_path = os.getenv("GATEOS_API_TOKEN_FILE")
    if file_path:
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(token + "\n")
        except OSError as exc:
            raise RuntimeError(
                f"Failed to write token file {file_path}: {exc}"
            ) from exc
    else:
        os.environ["GATEOS_API_TOKEN"] = token

    return token


# ---------------------------------------------------------------------------
# OIDC validation
# ---------------------------------------------------------------------------

def _oidc_enabled() -> bool:
    return bool(os.getenv("GATEOS_OIDC_ISSUER"))


def allowed_algorithms() -> list[str]:
    """The algorithm allowlist, from configuration, filtered to safe values.

    The algorithm must come from configuration. Reading it from the token's own
    header — which is what this module used to do — lets the presenter choose
    how their token is checked, which is the classic JWT algorithm-confusion
    bug.
    """
    raw = os.getenv('GATEOS_OIDC_ALGORITHMS')
    if not raw:
        return list(_DEFAULT_ALGORITHMS)
    requested = [item.strip().upper() for item in raw.split(',') if item.strip()]
    return [alg for alg in requested if alg in _ALLOWED_ALGORITHMS]


def verify_oidc_token(bearer: str | None) -> bool:
    """Validate an OIDC JWT against the configured issuer JWKS.

    Returns False when OIDC is not configured, so the caller can fall back to
    the static-token check. Every other failure — missing dependency,
    unreachable JWKS, unknown key, wrong algorithm, bad signature, wrong
    issuer or audience, expiry — is also False: this fails closed.
    """
    if not _oidc_enabled():
        return False
    if not bearer or bearer.count(".") != 2:
        return False
    return _verify_jwt_signature(bearer)


def _verify_jwt_signature(token: str) -> bool:
    """Validate a JWT's signature and claims against the issuer JWKS."""
    try:
        import jwt as _jwt  # PyJWT

        issuer = os.getenv("GATEOS_OIDC_ISSUER", "")
        client_id = os.getenv("GATEOS_OIDC_CLIENT_ID", "")
        if not client_id:
            # Without an expected audience, a token minted for any other
            # client of the same issuer would be accepted here.
            posture.warn_once(
                'oidc-no-audience',
                'GATEOS_OIDC_ISSUER is set but GATEOS_OIDC_CLIENT_ID is not: '
                'refusing every OIDC token, because the audience cannot be checked.',
            )
            return False

        algorithms = allowed_algorithms()
        if not algorithms:
            posture.warn_once(
                'oidc-no-algorithms',
                'GATEOS_OIDC_ALGORITHMS lists no supported algorithm: '
                'refusing every OIDC token.',
            )
            return False

        header = _jwt.get_unverified_header(token)
        header_alg = str(header.get('alg', '')).upper()
        # Reject before any network call: `none`, HMAC substitution and any
        # algorithm the operator did not allow.
        if header_alg not in algorithms:
            return False

        jwks_url = os.getenv(
            "GATEOS_OIDC_JWKS_URL", f"{issuer.rstrip('/')}/.well-known/jwks.json"
        )
        if not jwks_url.startswith(('https://', 'http://127.0.0.1', 'http://localhost')):
            posture.warn_once(
                'oidc-insecure-jwks',
                f'refusing to fetch JWKS over an untrusted transport: {jwks_url}',
            )
            return False

        with urllib.request.urlopen(jwks_url, timeout=2.0) as response:  # nosec B310
            keys = json.load(response).get("keys", [])

        key_data = next(
            (
                key
                for key in keys
                if key.get("kid") == header.get("kid")
                # A JWKS entry that declares an algorithm must agree with the
                # token header; an entry that declares none is usable.
                and str(key.get('alg', header_alg)).upper() == header_alg
            ),
            None,
        )
        if not key_data:
            return False

        key = _jwt.PyJWK(key_data, algorithm=header_alg).key
        _jwt.decode(
            token,
            key,
            algorithms=algorithms,
            audience=client_id,
            issuer=issuer,
            options={
                'verify_signature': True,
                'verify_aud': True,
                'verify_iss': True,
                'verify_exp': True,
                'require': ['exp', 'iss', 'aud'],
            },
        )
        return True
    except Exception:
        return False
