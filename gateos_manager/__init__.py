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

"""Gate-OS Environment Manager."""

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _dist_version

# pyproject.toml is the single source of the version. Four different strings
# used to live in the code (a beta string here, 0.0.3 in the API, 0.0.6 in
# pyproject, 0.0.0 in a stale egg-info), so the API, telemetry and the updater
# each reported a different release. The fallback is only for running from a
# source tree that was never installed, and must match pyproject.toml.
_FALLBACK_VERSION = "2.0.0a2"

try:
    __version__ = _dist_version("gateos-manager")
except PackageNotFoundError:  # pragma: no cover - source tree without install
    __version__ = _FALLBACK_VERSION

__all__ = ["manifest", "ui", "packaging"]
