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

"""SemVer ordering incl. pre-releases and the PEP 440 spelling of the installed version."""

from __future__ import annotations

import pytest

from gateos_manager import semver
from gateos_manager.updater import is_newer


def test_prerelease_chain_orders_correctly():
    chain = ['2.0.0-alpha.1', '2.0.0-alpha.2', '2.0.0-alpha.10', '2.0.0-beta.1', '2.0.0-rc.1', '2.0.0']
    parsed = [semver.parse(v) for v in chain]
    assert parsed == sorted(parsed)
    assert semver.parse('v2.0.0-alpha.2') < semver.parse('v2.0.0-beta.1') < semver.parse('v2.0.0')


def test_numeric_identifier_sorts_below_alphanumeric():
    assert semver.parse('1.0.0-1') < semver.parse('1.0.0-alpha')
    assert semver.parse('1.0.0-alpha') < semver.parse('1.0.0-alpha.1')


def test_pep440_equals_semver_spelling():
    assert semver.parse('2.0.0a2') == semver.parse('2.0.0-alpha.2')
    assert semver.parse('2.0.0b1') == semver.parse('2.0.0-beta.1')
    assert semver.parse('2.0.0rc3') == semver.parse('2.0.0-rc.3')
    assert semver.parse('2.0.0') == semver.parse('2.0.0+build.5')


def test_str_hash_and_flags():
    v = semver.parse('1.2.3-beta.4')
    assert str(v) == '1.2.3-beta.4'
    assert v.is_prerelease and not semver.parse('1.2.3').is_prerelease
    assert len({semver.parse('1.0.0'), semver.parse('v1.0.0')}) == 1
    assert (v == 'x') is False


@pytest.mark.parametrize('bad', ['', 'abc', '1.2', '01.2.3', '1.2.3-01', 'nightly-20261204'])
def test_invalid_versions_rejected(bad):
    with pytest.raises(semver.InvalidVersion):
        semver.parse(bad)
    assert semver.try_parse(bad) is None


def test_is_newer_uses_prerelease_precedence():
    assert is_newer('2.0.0-beta.1', current='2.0.0a2')
    assert is_newer('2.0.0', current='2.0.0a2')
    assert not is_newer('2.0.0-alpha.2', current='2.0.0a2')
    assert not is_newer('2.0.0-alpha.1', current='2.0.0a2')
    assert not is_newer('2.0.0-beta.1', current='2.0.0')


def test_is_newer_falls_back_for_unparsable():
    assert is_newer('1.0', current='0.9.0') is True
