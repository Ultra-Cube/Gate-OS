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

"""Where Gate-OS decides how strict to be.

The repository already had five independent security switches
(``GATEOS_SECURITY_ENFORCE``, ``GATEOS_REQUIRE_MANIFEST_SIGNATURES``,
``GATEOS_REQUIRE_DIGESTS``, ``GATEOS_UPDATE_REQUIRE_VERIFY``,
``GATEOS_REQUIRE_PLUGIN_SIGNATURES``) and set none of them anywhere, so every
control shipped inert. This module is the single place that answers "are we
enforcing?", so a deployment has one thing to configure and the code has one
thing to consult.

Posture:
  enforcing (default)  — the shipped ISO sets ``GATEOS_SECURITY_ENFORCE=1``;
                         authentication fails closed, isolation flags are
                         attached, update integrity is verified.
  permissive           — ``GATEOS_SECURITY_ENFORCE=0`` for local development
                         and the test suite. Every relaxation is logged once,
                         so it cannot be mistaken for a hardened system.

Individual ``GATEOS_REQUIRE_*`` switches stay independent: requiring manifest
signatures or digest pins changes which manifests still load, which is a
deployment decision rather than something a posture flag should force.
"""
from __future__ import annotations

import os
import sys

_TRUE = ('1', 'true', 'yes', 'on')
_FALSE = ('0', 'false', 'no', 'off')

_warned: set[str] = set()


def enforcing() -> bool:
    """True when the security controls are active.

    Unset means enforcing. Only an explicit ``0``/``false``/``no``/``off``
    relaxes the posture, so a missing environment variable can never silently
    disable a control.
    """
    raw = os.getenv('GATEOS_SECURITY_ENFORCE')
    if raw is None:
        return True
    return raw.strip().lower() not in _FALSE


def required(flag: str, *, default_when_enforcing: bool = True) -> bool:
    """Resolve a ``GATEOS_REQUIRE_*``-style switch.

    An explicit value always wins. With no explicit value the answer follows
    the posture, which is what makes the controls reachable at all.
    """
    raw = os.getenv(flag)
    if raw is not None:
        return raw.strip().lower() in _TRUE
    return enforcing() and default_when_enforcing


def warn_once(key: str, message: str) -> None:
    """Log a relaxation exactly once per process.

    A permissive posture is legitimate during development and indefensible in
    production; the difference is whether anybody was told.
    """
    if key in _warned:
        return
    _warned.add(key)
    sys.stderr.write(f'[gate-os] SECURITY: {message}\n')


def reset_warnings() -> None:
    """Clear the warn-once memory. For tests only."""
    _warned.clear()
