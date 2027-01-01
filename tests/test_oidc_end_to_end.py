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

"""OIDC verification, end to end, with a real RSA key and a mocked JWKS.

docs/review/CODE-REVIEW.md found that the accept path of
_verify_jwt_signature had never been executed by a test. These tests sign real
tokens and check both directions: what must pass and what must be refused.
"""
from __future__ import annotations

import io
import json
import time
from unittest.mock import patch

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa

from gateos_manager.api import auth

ISSUER = 'https://idp.example.test/realms/gateos'
CLIENT = 'gateos-control-api'
KID = 'test-key-1'


@pytest.fixture(scope='module')
def rsa_key():
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture
def jwks(rsa_key):
    public = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(rsa_key.public_key()))
    public.update({'kid': KID, 'alg': 'RS256', 'use': 'sig'})
    return {'keys': [public]}


@pytest.fixture
def oidc_env(monkeypatch, jwks):
    monkeypatch.setenv('GATEOS_OIDC_ISSUER', ISSUER)
    monkeypatch.setenv('GATEOS_OIDC_CLIENT_ID', CLIENT)
    monkeypatch.delenv('GATEOS_OIDC_ALGORITHMS', raising=False)
    monkeypatch.delenv('GATEOS_OIDC_JWKS_URL', raising=False)
    body = json.dumps(jwks).encode()

    def fake_urlopen(url, timeout=None):
        assert url == f'{ISSUER}/.well-known/jwks.json'
        return io.BytesIO(body)

    with patch('gateos_manager.api.auth.urllib.request.urlopen', side_effect=fake_urlopen):
        yield


def _token(key, **overrides):
    claims = {
        'iss': ISSUER,
        'aud': CLIENT,
        'sub': 'operator',
        'exp': int(time.time()) + 300,
    }
    claims.update(overrides.pop('claims', {}))
    headers = {'kid': overrides.pop('kid', KID)}
    alg = overrides.pop('alg', 'RS256')
    return jwt.encode(claims, key, algorithm=alg, headers=headers)


def test_valid_token_is_accepted(oidc_env, rsa_key):
    assert auth.verify_oidc_token(_token(rsa_key)) is True


def test_wrong_audience_is_refused(oidc_env, rsa_key):
    assert auth.verify_oidc_token(_token(rsa_key, claims={'aud': 'some-other-client'})) is False


def test_wrong_issuer_is_refused(oidc_env, rsa_key):
    assert auth.verify_oidc_token(_token(rsa_key, claims={'iss': 'https://evil.example'})) is False


def test_expired_token_is_refused(oidc_env, rsa_key):
    assert auth.verify_oidc_token(_token(rsa_key, claims={'exp': int(time.time()) - 60})) is False


def test_token_without_expiry_is_refused(oidc_env, rsa_key):
    claims = {'iss': ISSUER, 'aud': CLIENT, 'sub': 'operator'}
    token = jwt.encode(claims, rsa_key, algorithm='RS256', headers={'kid': KID})
    assert auth.verify_oidc_token(token) is False


def test_token_signed_by_another_key_is_refused(oidc_env):
    other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    assert auth.verify_oidc_token(_token(other)) is False


def test_unknown_key_id_is_refused(oidc_env, rsa_key):
    assert auth.verify_oidc_token(_token(rsa_key, kid='not-in-jwks')) is False


def test_alg_none_is_refused(oidc_env):
    token = jwt.encode(
        {'iss': ISSUER, 'aud': CLIENT, 'exp': int(time.time()) + 300},
        key=None, algorithm='none', headers={'kid': KID},
    )
    assert auth.verify_oidc_token(token) is False


def test_hmac_confusion_with_the_public_key_is_refused(oidc_env, rsa_key):
    """The classic attack: an HS256 token keyed with the server's PUBLIC key.

    PyJWT refuses to create such a token, so it is assembled by hand, exactly
    as an attacker would.
    """
    import base64
    import hashlib
    import hmac

    from cryptography.hazmat.primitives import serialization

    def b64(data: bytes) -> str:
        return base64.urlsafe_b64encode(data).rstrip(b'=').decode()

    header = b64(json.dumps({'alg': 'HS256', 'typ': 'JWT', 'kid': KID}).encode())
    payload = b64(json.dumps(
        {'iss': ISSUER, 'aud': CLIENT, 'exp': int(time.time()) + 300}
    ).encode())
    public_pem = rsa_key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    signature = b64(hmac.new(public_pem, f'{header}.{payload}'.encode(), hashlib.sha256).digest())
    assert auth.verify_oidc_token(f'{header}.{payload}.{signature}') is False


def test_missing_client_id_refuses_everything(oidc_env, rsa_key, monkeypatch):
    monkeypatch.delenv('GATEOS_OIDC_CLIENT_ID')
    assert auth.verify_oidc_token(_token(rsa_key)) is False


def test_insecure_jwks_transport_is_refused(oidc_env, rsa_key, monkeypatch):
    monkeypatch.setenv('GATEOS_OIDC_JWKS_URL', 'http://idp.example.test/jwks.json')
    assert auth.verify_oidc_token(_token(rsa_key)) is False
