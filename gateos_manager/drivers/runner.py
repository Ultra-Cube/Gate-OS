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

"""The single place where the drivers package runs external commands.

Rules: argv is always a list, never a shell string; every call has a timeout;
output is size-capped; a missing tool, a timeout or an OS error is returned as
data (``status != "ok"``), never raised to the caller.
"""
from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import dataclass

DEFAULT_TIMEOUT_S = 20.0
MAX_OUTPUT_BYTES = 4 * 1024 * 1024

# Only these executables may be launched through run(). Anything else is a bug.
ALLOWED_TOOLS = frozenset(
    {"lspci", "lsusb", "ubuntu-drivers", "fwupdmgr", "apt-get"}
)

# Every argument after the tool name must be a plain option or identifier, so a
# caller-supplied value cannot carry spaces, shell metacharacters or option tricks.
_SAFE_ARG = re.compile(r"(?:--?[A-Za-z][A-Za-z0-9-]*|--|[A-Za-z0-9][A-Za-z0-9._:+@/-]{0,127})")


@dataclass(frozen=True)
class CommandResult:
    argv: tuple[str, ...]
    status: str  # ok | unavailable | timeout | error | refused
    returncode: int | None = None
    stdout: str = ""
    stderr: str = ""

    @property
    def ok(self) -> bool:
        return self.status == "ok" and self.returncode == 0


def _clip(data: bytes | str | None) -> str:
    if data is None:
        return ""
    if isinstance(data, str):
        data = data.encode("utf-8", "replace")
    return data[:MAX_OUTPUT_BYTES].decode("utf-8", "replace")


def run(argv: list[str], timeout: float = DEFAULT_TIMEOUT_S) -> CommandResult:
    """Run ``argv`` without a shell. Never raises."""
    key = tuple(argv)
    if not argv or argv[0] not in ALLOWED_TOOLS:
        return CommandResult(key, "refused", stderr="executable not allowed")
    safe_args = [a for a in argv[1:] if isinstance(a, str) and _SAFE_ARG.fullmatch(a)]
    if len(safe_args) != len(argv) - 1:
        return CommandResult(key, "refused", stderr="unsafe argument")
    # Take the executable name from the constant allow-list, not from the caller.
    tool = next(name for name in sorted(ALLOWED_TOOLS) if name == argv[0])
    if shutil.which(tool) is None:
        return CommandResult(key, "unavailable", stderr=f"{tool} not found")
    try:
        proc = subprocess.run(  # noqa: S603 - list argv, allow-listed tool, no shell
            [tool, *safe_args],
            capture_output=True,
            timeout=timeout,
            shell=False,
            check=False,
            env=None,
        )
    except subprocess.TimeoutExpired:
        return CommandResult(key, "timeout", stderr=f"timed out after {timeout:g}s")
    except OSError as exc:
        return CommandResult(key, "error", stderr=str(exc))
    return CommandResult(
        key, "ok", proc.returncode, _clip(proc.stdout), _clip(proc.stderr)
    )
