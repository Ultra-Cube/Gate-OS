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

"""Simple plugin registry scaffold.

Plugins register via entrypoint function call at import time. Future work:
 - Discovery via entry points / manifest
 - Lifecycle hooks (init, pre_switch, post_switch)

Security flags (Phase 13.2):
  GATEOS_ALLOW_UNSIGNED_PLUGINS=false  (default) — require signature before load
  GATEOS_ALLOW_UNSIGNED_PLUGINS=true   — allow unsigned plugins (dev/test mode)
  GATEOS_PLUGIN_ISOLATE=1              — run plugins in a restricted subprocess
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from collections.abc import Callable
from importlib import metadata
from pathlib import Path

from gateos_manager.security import posture

# A dotted Python module path and nothing else. Entry-point text comes from
# installed package metadata, which is not ours, so it is validated before it
# is used to name a module.
_MODULE_RE = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*$')

Hook = Callable[..., None]

_hooks: dict[str, list[Hook]] = {
    'pre_switch': [],
    'post_switch': [],
    'shutdown': [],  # invoked on manager shutdown (future) or switch failure cleanup
}


def register(hook_type: str, fn: Hook) -> None:
    if hook_type not in _hooks:  # pragma: no cover - defensive
        _hooks[hook_type] = []
    _hooks[hook_type].append(fn)


def invoke(hook_type: str, **ctx) -> None:  # pragma: no cover - IO side effects
    for fn in list(_hooks.get(hook_type, [])):
        try:
            fn(**ctx)
        except Exception:  # noqa: BLE001
            continue


def list_hooks() -> dict[str, int]:
    return {k: len(v) for k, v in _hooks.items()}


# ---------------------------------------------------------------------------
# Signature verification (Phase 13.2)
# ---------------------------------------------------------------------------


def _allow_unsigned() -> bool:
    """True when loading unsigned plugins is explicitly permitted.

    Honours the old ``GATEOS_ALLOW_UNSIGNED_PLUGINS`` switch, and otherwise
    follows the security posture: enforcing means signatures are required.
    """
    raw = os.getenv('GATEOS_ALLOW_UNSIGNED_PLUGINS')
    if raw is not None:
        return raw.strip().lower() in ('1', 'true', 'yes', 'on')
    return not posture.enforcing()


def _signature_required() -> bool:
    return posture.required('GATEOS_REQUIRE_PLUGIN_SIGNATURES') and not _allow_unsigned()


def _verify_plugin_signature(ep: metadata.EntryPoint) -> bool:
    """True when this plugin's distribution carries a signature we trust.

    The signed payload is the distribution's ``RECORD`` — the list of files
    and their hashes — so a valid signature covers the whole installed tree.
    The verifying key comes from the host's key directory
    (``GATEOS_PLUGIN_KEY_DIR``, else ``GATEOS_KEY_DIR``, else
    ``/etc/gateos/keys``).

    The previous implementation had two holes that made the check decorative:
    the mere presence of any ``*.sig`` filename counted as a pass unless an
    extra switch was set, and when it did verify, it loaded the public key
    from a file *inside the distribution being verified* — so any package
    could ship its own key and sign itself.
    """
    if not _signature_required():
        posture.warn_once(
            'plugin-signatures-off',
            'plugin signature verification is disabled: any installed '
            'gateos.plugins entry point will be imported into the manager '
            'process. Set GATEOS_SECURITY_ENFORCE=1 to require signatures.',
        )
        return True

    dist_name = _distribution_name(ep)
    if dist_name is None:
        return False
    try:
        dist = metadata.distribution(dist_name)
    except Exception:
        return False

    files = list(dist.files or [])
    record = next((f for f in files if str(f).endswith('RECORD')), None)
    signature = next((f for f in files if str(f).endswith('RECORD.sig')), None)
    if record is None or signature is None:
        return False

    try:
        from gateos_manager.security.signing import SigningError, verify_detached

        key_dir = os.getenv('GATEOS_PLUGIN_KEY_DIR') or os.getenv('GATEOS_KEY_DIR')
        verify_detached(
            dist.locate_file(record).read_bytes(),
            dist.locate_file(signature).read_text(),
            key_dir=Path(key_dir) if key_dir else None,
        )
        return True
    except SigningError:
        return False
    except Exception:
        # A missing cryptography backend or an unreadable key must not be the
        # reason an untrusted plugin gets loaded.
        return False


def _distribution_name(ep: metadata.EntryPoint) -> str | None:
    """The distribution that owns an entry point.

    Used only to look up installed metadata, never to execute anything, so a
    distribution name with hyphens is fine here. The strict ``_MODULE_RE``
    check belongs on the path that hands a name to an interpreter.
    """
    dist = getattr(ep, 'dist', None)
    name = getattr(dist, 'name', None)
    if isinstance(name, str) and name:
        return name
    module = ep.value.split(':', 1)[0].strip()
    root = module.split('.', 1)[0]
    return root or None


def _load_plugin_isolated(ep: metadata.EntryPoint):  # pragma: no cover - subprocess path
    """Load a plugin entry point in a restricted subprocess.

    Spawns a new Python interpreter with no inherited file descriptors and a
    minimal environment. The subprocess is expected to exit 0. This provides
    basic process isolation: a malformed plugin cannot crash the manager process.

    Returns ``True`` only when the probe exits successfully. Hook registration
    is deliberately not attempted across the process boundary.
    """
    module = ep.value.split(':', 1)[0].strip()
    if not _MODULE_RE.match(module):
        return False
    # The module name is passed as an argument, never interpolated into the
    # program text. The previous version built the `-c` string with an f-string
    # around entry-point metadata, so a package could put arbitrary Python
    # between the quotes and have the manager execute it.
    cmd = [
        sys.executable,
        '-c',
        'import importlib, sys; importlib.import_module(sys.argv[1]); print("ok")',
        module,
    ]
    env = {
        k: v
        for k, v in os.environ.items()
        if k.startswith('GATEOS_') or k in ('PATH', 'HOME', 'LANG')
    }
    try:
        subprocess.run(
            cmd,
            env=env,
            timeout=10,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            close_fds=True,
        )
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return False


def discover_entrypoint_plugins(group: str = 'gateos.plugins') -> list:
    """Discover and load plugins via entry points.

    Each entry point should reference a callable that, when imported, registers
    hooks.  Returns a list of loaded plugin callables. Safe to call multiple
    times (idempotent best effort).

    Security (Phase 13.2):
    - When GATEOS_ALLOW_UNSIGNED_PLUGINS is false (default) each plugin's
      distribution signature is checked before loading.  Unsigned plugins are
      skipped with a warning logged to stderr.
    - When GATEOS_PLUGIN_ISOLATE=1 plugins are probed in a subprocess first;
      the entry point is still loaded in-process for hook registration.

    Opt-out by setting env GATEOS_DISABLE_ENTRYPOINT_PLUGINS=1.
    """
    if os.getenv('GATEOS_DISABLE_ENTRYPOINT_PLUGINS') == '1':  # pragma: no cover - opt out path
        return []
    isolate = os.getenv('GATEOS_PLUGIN_ISOLATE') == '1'
    plugins = []
    try:  # pragma: no cover - metadata scanning
        for ep in metadata.entry_points().select(group=group):
            try:
                if not _verify_plugin_signature(ep):
                    import sys as _sys

                    _sys.stderr.write(
                        f"[gate-os] skipping unsigned plugin '{ep.name}' "
                        f'(set GATEOS_ALLOW_UNSIGNED_PLUGINS=true to override)\n'
                    )
                    continue
                if isolate:
                    # A probe in a subprocess cannot safely register hooks in
                    # this process. Do not load an untrusted plugin in-process.
                    if _load_plugin_isolated(ep) is not True:
                        continue
                    continue
                plugin = ep.load()  # side-effect: registration
                plugins.append(plugin)
            except Exception:
                continue
    except Exception:
        return plugins
    return plugins
