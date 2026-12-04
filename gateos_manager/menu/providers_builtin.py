"""Built-in read-only providers for Gate Menu live tiles.

Only providers that can answer from local state are implemented here:
clock/calendar, system stats, listening ports, git status and container
status. Anything needing an account, network or a configured endpoint stays
UNCONFIGURED until the user opts in — the menu renders its placeholder.

Every fetch is cheap and side-effect free: /proc reads, ``git``/``docker``
with tight timeouts, or pure computation. Nothing here writes files,
starts services or polls on its own.
"""
from __future__ import annotations

import json
import os
import subprocess
import time
from pathlib import Path
from typing import Any

from gateos_manager.menu.providers import (
    ProviderRegistry,
    ProviderResult,
    ProviderState,
)

_CLOCK_IDS = {"time-local", "local-calendar"}
_SYSTEM_IDS = {"system-status", "sys-stats"}
_PORT_IDS = {"sys-ports", "security-ports"}
_GIT_IDS = {"git-status", "dev-recent"}
_CONTAINER_IDS = {"container-status", "security-container"}

# Provider ids declared in menus/*/menu.json that intentionally have no
# built-in implementation yet (network/accounts/3rd-party bridges).
_UNIMPLEMENTED = {
    "weather-default", "odoo-kpi", "business-today", "business-directory",
    "business-pipeline", "business-services", "business-alerts",
    "asset-export", "design-recents", "design-render",
    "ultra-ai", "games-lastplayed", "games-recent", "games-continue",
    "games-sources", "tasks-local", "android-session", "media-mpris",
    "media-session", "kodi-bridge", "media-server", "media-indexer",
    "security-audit", "security-lab", "security-net",
}


def _ok(data: Any) -> ProviderResult:
    return ProviderResult(ProviderState.OK, data=data, fetched_at=time.time())


def _unconfigured(reason: str) -> ProviderResult:
    return ProviderResult(ProviderState.UNCONFIGURED, error=reason)


def _error(exc: BaseException) -> ProviderResult:
    return ProviderResult(ProviderState.ERROR, error=str(exc)[:200], fetched_at=time.time())


def _run(argv: list[str], timeout: float = 3.0) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            argv, capture_output=True, text=True, timeout=timeout,
            check=False,
        )
        return proc.returncode, proc.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return 127, ""


# -- clock / calendar ---------------------------------------------------------


def _fetch_clock(context: dict[str, Any]) -> ProviderResult:
    now = time.localtime()
    return _ok({
        "unix": time.time(),
        "time": time.strftime("%H:%M", now),
        "date": time.strftime("%Y-%m-%d", now),
        "weekday": now.tm_wday,
    })


# -- system stats -------------------------------------------------------------


def _read_first(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return fh.readline().strip()
    except OSError:
        return ""


def _meminfo() -> dict[str, int]:
    values: dict[str, int] = {}
    try:
        with open("/proc/meminfo", "r", encoding="utf-8") as fh:
            for line in fh:
                key, _, rest = line.partition(":")
                parts = rest.split()
                if parts:
                    values[key.strip()] = int(parts[0]) * 1024  # kB -> bytes
    except OSError:
        pass
    return values


def _fetch_system(context: dict[str, Any]) -> ProviderResult:
    load = _read_first("/proc/loadavg").split()
    mem = _meminfo()
    total = mem.get("MemTotal", 0)
    avail = mem.get("MemAvailable", 0)
    data: dict[str, Any] = {
        "loadavg": [float(x) for x in load[:3]] if len(load) >= 3 else [],
        "mem_total_bytes": total,
        "mem_available_bytes": avail,
        "mem_used_pct": round(100.0 * (total - avail) / total, 1) if total else None,
    }
    try:
        st = os.statvfs("/")
        data["disk_total_bytes"] = st.f_blocks * st.f_frsize
        data["disk_free_bytes"] = st.f_bavail * st.f_frsize
    except OSError:
        pass
    return _ok(data)


# -- listening ports ----------------------------------------------------------


def _parse_tcp_table(path: str) -> list[dict[str, Any]]:
    ports: list[dict[str, Any]] = []
    try:
        with open(path, "r", encoding="utf-8") as fh:
            next(fh, None)  # header
            for line in fh:
                cols = line.split()
                if len(cols) < 4:
                    continue
                local = cols[1]
                state = cols[3]
                if state != "0A":  # LISTEN
                    continue
                port = int(local.rsplit(":", 1)[1], 16)
                ports.append({"port": port, "proto": "tcp6" if "6" in path else "tcp"})
    except (OSError, ValueError):
        pass
    return ports


def _fetch_ports(context: dict[str, Any]) -> ProviderResult:
    ports = _parse_tcp_table("/proc/net/tcp") + _parse_tcp_table("/proc/net/tcp6")
    ports.sort(key=lambda p: p["port"])
    return _ok({"listening": ports, "count": len(ports)})


# -- git ----------------------------------------------------------------------


def _git(repo: Path, *args: str) -> str:
    code, out = _run(["git", "-C", str(repo), *args], timeout=3.0)
    return out if code == 0 else ""


def _fetch_git(context: dict[str, Any]) -> ProviderResult:
    repo = Path(context.get("repo") or os.environ.get("GATEOS_DEV_REPO") or ".")
    if not (repo / ".git").exists():
        return _unconfigured("no git repository in context")
    branch = _git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    status = _git(repo, "status", "--porcelain")
    ahead = _git(repo, "rev-list", "--count", "@{u}..HEAD") if branch else ""
    return _ok({
        "repo": str(repo),
        "branch": branch or "HEAD",
        "dirty_files": len([l for l in status.splitlines() if l.strip()]),
        "ahead": int(ahead) if ahead.isdigit() else 0,
    })


def _fetch_dev_recent(context: dict[str, Any]) -> ProviderResult:
    repo = Path(context.get("repo") or os.environ.get("GATEOS_DEV_REPO") or ".")
    if not (repo / ".git").exists():
        return _unconfigured("no git repository in context")
    out = _git(repo, "log", "-n", "5", "--format=%h|%s|%cr")
    entries = [
        {"hash": p[0], "subject": p[1], "when": p[2]}
        for p in (line.split("|", 2) for line in out.splitlines())
        if len(p) == 3
    ]
    return _ok({"commits": entries})


# -- containers ---------------------------------------------------------------


def _fetch_containers(context: dict[str, Any]) -> ProviderResult:
    code, out = _run(
        ["docker", "ps", "--format", "{{.Names}}|{{.Status}}|{{.State}}"],
        timeout=4.0,
    )
    if code == 127 or not out and code != 0:
        return _unconfigured("docker not available")
    containers = [
        {"name": p[0], "status": p[1], "state": p[2]}
        for p in (line.split("|") for line in out.splitlines())
        if len(p) >= 3
    ]
    return _ok({"containers": containers, "count": len(containers)})


_FETCHERS = {
    "time-local": _fetch_clock,
    "local-calendar": _fetch_clock,
    "system-status": _fetch_system,
    "sys-stats": _fetch_system,
    "sys-ports": _fetch_ports,
    "security-ports": _fetch_ports,
    "git-status": _fetch_git,
    "dev-recent": _fetch_dev_recent,
    "container-status": _fetch_containers,
    "security-container": _fetch_containers,
}


def build_registry(env_id: str, menu_doc: dict[str, Any]) -> ProviderRegistry:
    """Build a registry seeded from a menu document's ``providers`` block.

    Implemented ids get a working fetcher; declared-but-unimplemented ids get
    a provider that always reports UNCONFIGURED so the UI can show its
    placeholder state instead of an error.
    """
    registry = ProviderRegistry()
    for decl in menu_doc.get("providers") or []:
        pid = decl.get("id")
        if not pid:
            continue
        fetcher = _FETCHERS.get(pid)
        if fetcher is not None:
            registry.register(_BuiltinProvider(pid, decl, fetcher))
        else:
            registry.register(_StaticProvider(pid, decl))
    return registry


class _BuiltinProvider:
    """Adapter exposing a plain fetch function through the Provider contract."""

    def __init__(self, pid: str, decl: dict[str, Any], fetcher: Any) -> None:
        self.id = pid
        self.title = (decl.get("title") or {}).get("en") or pid
        self.permissions = tuple(decl.get("permissions") or ())
        self.privacy_class = decl.get("privacyClass", "public")
        refresh = decl.get("refresh") or {}
        self.refresh_interval_s = float(refresh.get("interval_s") or 0.0)
        self.refresh_on_focus = bool(refresh.get("on_focus", True))
        self.offline_fallback = decl.get("offlineFallback", "placeholder")
        self.enabled = bool(decl.get("enabled", True))
        self._fetcher = fetcher

    def fetch(self, context: dict[str, Any]) -> ProviderResult:
        try:
            return self._fetcher(context)
        except Exception as exc:  # defensive; registry also catches
            return _error(exc)


class _StaticProvider:
    """Declared provider with no implementation: always UNCONFIGURED."""

    def __init__(self, pid: str, decl: dict[str, Any]) -> None:
        self.id = pid
        self.title = (decl.get("title") or {}).get("en") or pid
        self.permissions = tuple(decl.get("permissions") or ())
        self.privacy_class = decl.get("privacyClass", "public")
        refresh = decl.get("refresh") or {}
        self.refresh_interval_s = float(refresh.get("interval_s") or 0.0)
        self.refresh_on_focus = bool(refresh.get("on_focus", True))
        self.offline_fallback = decl.get("offlineFallback", "placeholder")
        self.enabled = bool(decl.get("enabled", True))

    def fetch(self, context: dict[str, Any]) -> ProviderResult:
        return _unconfigured("no implementation for this provider yet")
