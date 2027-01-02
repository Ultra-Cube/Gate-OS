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
"""Gate Menu application launch service (GM-15).

Tiles reference installed applications by ``.desktop`` id only. This module
validates the id, resolves it to a file inside the XDG application directories
and starts it with a fixed argv list. No shell is involved and no command
string from ``menu.json`` or QML is ever executed.

Set ``GATEOS_LAUNCH_DRYRUN=1`` to resolve and choose a launcher without
starting anything (used by tests).
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

from gateos_manager.logging.structured import info

_ID_WITH_SUFFIX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*\.desktop$")
_ID_WITHOUT_SUFFIX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
_MAX_ID_LEN = 255

_DEFAULT_DATA_DIRS = ("/usr/local/share", "/usr/share")
_FLATPAK_EXPORTS = "/var/lib/flatpak/exports/share"


class LaunchError(ValueError):
    """Raised by :func:`normalize_desktop_id` for an unacceptable id."""


def normalize_desktop_id(desktop_id: object) -> str:
    """Return the id with a ``.desktop`` suffix, or raise :class:`LaunchError`."""
    if not isinstance(desktop_id, str) or not desktop_id or len(desktop_id) > _MAX_ID_LEN:
        raise LaunchError("invalid desktop id")
    if _ID_WITH_SUFFIX.fullmatch(desktop_id):
        return desktop_id
    if _ID_WITHOUT_SUFFIX.fullmatch(desktop_id):
        return desktop_id + ".desktop"
    raise LaunchError("invalid desktop id")


def application_dirs() -> list[Path]:
    """XDG application directories in lookup order (absolute paths only)."""
    data_home = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
    data_dirs = os.environ.get("XDG_DATA_DIRS") or os.pathsep.join(_DEFAULT_DATA_DIRS)
    bases = [data_home, *data_dirs.split(os.pathsep), *_DEFAULT_DATA_DIRS, _FLATPAK_EXPORTS]
    out: list[Path] = []
    for base in bases:
        if not base:
            continue
        p = Path(base) / "applications"
        if p.is_absolute() and p not in out:
            out.append(p)
    return out


def resolve_desktop_file(desktop_id: str) -> Path | None:
    """Find an already-normalized id in the XDG application dirs."""
    # Return a path built from the directory listing, not from the caller's
    # string: the launcher argv then only ever contains a real file name that
    # already exists in an application directory.
    for directory in application_dirs():
        try:
            entries = list(os.scandir(directory))
        except OSError:
            continue
        for entry in entries:
            if entry.name == desktop_id and entry.is_file():
                return directory / entry.name
    return None


def _which(name: str) -> str | None:
    return shutil.which(name)


def _choose_launcher(path: Path, desktop_id: str) -> tuple[str, list[str]] | None:
    """Fixed launcher preference: kioclient5, then gio, then gtk-launch."""
    exe = _which("kioclient5")
    if exe:
        return "kioclient5", [exe, "exec", str(path)]
    exe = _which("gio")
    if exe:
        return "gio", [exe, "launch", str(path)]
    exe = _which("gtk-launch")
    if exe:
        return "gtk-launch", [exe, path.name]
    return None


def _dry_run() -> bool:
    return os.environ.get("GATEOS_LAUNCH_DRYRUN", "").strip().lower() in {"1", "true", "yes", "on"}


def _result(ok: bool, launcher: str | None, desktop_id: object, error: str | None, reason: str) -> dict[str, Any]:
    res: dict[str, Any] = {
        "ok": ok,
        "launcher": launcher,
        "desktop_id": desktop_id if isinstance(desktop_id, str) else None,
        "error": error,
        "reason": reason,
    }
    info(
        "menu.launch",
        desktop_id=res["desktop_id"] if ok or reason != "invalid" else "<rejected>",
        launcher=launcher,
        ok=ok,
        reason=reason,
        dry_run=_dry_run(),
    )
    return res


def launch_desktop_id(desktop_id: object) -> dict[str, Any]:
    """Validate, resolve and start a desktop entry. Never raises.

    Returns ``{ok, launcher, desktop_id, error, reason}`` where ``reason`` is one of
    ``started``, ``dry_run``, ``invalid``, ``not_found``, ``no_launcher``, ``spawn_failed``.
    """
    try:
        norm = normalize_desktop_id(desktop_id)
    except LaunchError as exc:
        return _result(False, None, desktop_id, str(exc), "invalid")
    try:
        path = resolve_desktop_file(norm)
        if path is None:
            return _result(False, None, norm, "desktop entry not found", "not_found")
        choice = _choose_launcher(path, norm)
        if choice is None:
            return _result(False, None, norm, "no launcher available", "no_launcher")
        name, argv = choice
        if _dry_run():
            return _result(True, name, norm, None, "dry_run")
        subprocess.Popen(  # noqa: S603 - fixed argv list, validated id, no shell
            argv,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
            close_fds=True,
        )
        return _result(True, name, norm, None, "started")
    except Exception as exc:  # noqa: BLE001 - contract: never raise
        return _result(False, None, norm, f"launch failed: {type(exc).__name__}", "spawn_failed")
