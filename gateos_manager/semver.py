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

"""Semantic-version parsing and ordering, including pre-releases.

Gate-OS spells the same release two ways: the Python package reports PEP 440
(``2.0.0a2``) while git tags and the releases manifest use SemVer
(``2.0.0-alpha.2``). Both parse to the same :class:`SemVer`, so the installed
version can be compared with a manifest entry.

Ordering follows SemVer 2.0.0 section 11: a pre-release sorts below its
release, numeric identifiers compare numerically, alphanumeric identifiers
compare lexically, and a numeric identifier sorts below an alphanumeric one.
Build metadata (``+...``) is ignored. ``alpha < beta < rc`` falls out of the
lexical rule, so ``2.0.0-alpha.2 < 2.0.0-beta.1 < 2.0.0``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import total_ordering

_SEMVER = re.compile(
    r'^v?(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)'
    r'(?:-(?P<pre>[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?'
    r'(?:\+[0-9A-Za-z.-]+)?$'
)
# PEP 440 short pre-release spelling: 2.0.0a2, 2.0.0b1, 2.0.0rc1
_PEP440 = re.compile(
    r'^v?(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)'
    r'(?:(?P<tag>a|b|rc)(?P<num>\d+))?$'
)
_PEP440_NAMES = {'a': 'alpha', 'b': 'beta', 'rc': 'rc'}


class InvalidVersion(ValueError):
    """Raised for strings that are neither SemVer nor PEP 440."""


@total_ordering
@dataclass(frozen=True)
class SemVer:
    major: int
    minor: int
    patch: int
    pre: tuple[str, ...] = ()

    @property
    def is_prerelease(self) -> bool:
        return bool(self.pre)

    def _key(self) -> tuple:
        # A release (no pre) sorts after any of its pre-releases.
        if not self.pre:
            return (self.major, self.minor, self.patch, 1, ())
        ids = tuple((0, int(p), '') if p.isdigit() else (1, 0, p) for p in self.pre)
        return (self.major, self.minor, self.patch, 0, ids)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, SemVer) and self._key() == other._key()

    def __lt__(self, other: SemVer) -> bool:
        return self._key() < other._key()

    def __hash__(self) -> int:
        return hash(self._key())

    def __str__(self) -> str:
        base = f'{self.major}.{self.minor}.{self.patch}'
        return f'{base}-{".".join(self.pre)}' if self.pre else base


def parse(text: str) -> SemVer:
    """Parse a SemVer or PEP 440 version string (leading ``v`` allowed)."""
    raw = str(text).strip()
    m = _SEMVER.match(raw)
    if m:
        pre = tuple(m.group('pre').split('.')) if m.group('pre') else ()
        if any(p.isdigit() and len(p) > 1 and p.startswith('0') for p in pre):
            raise InvalidVersion(f'invalid pre-release identifier in {text!r}')
        return SemVer(int(m['major']), int(m['minor']), int(m['patch']), pre)
    m = _PEP440.match(raw)
    if m:
        pre = ()
        if m.group('tag'):
            pre = (_PEP440_NAMES[m.group('tag')], str(int(m.group('num'))))
        return SemVer(int(m['major']), int(m['minor']), int(m['patch']), pre)
    raise InvalidVersion(f'not a version: {text!r}')


def try_parse(text: object) -> SemVer | None:
    try:
        return parse(str(text))
    except InvalidVersion:
        return None
