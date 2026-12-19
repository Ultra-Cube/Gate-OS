"""The single place where the drivers package runs external commands.

Rules: argv is always a list, never a shell string; every call has a timeout;
output is size-capped; a missing tool, a timeout or an OS error is returned as
data (``status != "ok"``), never raised to the caller.
"""
from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass

DEFAULT_TIMEOUT_S = 20.0
MAX_OUTPUT_BYTES = 4 * 1024 * 1024

# Only these executables may be launched through run(). Anything else is a bug.
ALLOWED_TOOLS = frozenset(
    {"lspci", "lsusb", "ubuntu-drivers", "fwupdmgr", "apt-get"}
)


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
    if shutil.which(argv[0]) is None:
        return CommandResult(key, "unavailable", stderr=f"{argv[0]} not found")
    try:
        proc = subprocess.run(  # noqa: S603 - list argv, allow-listed tool, no shell
            argv,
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
