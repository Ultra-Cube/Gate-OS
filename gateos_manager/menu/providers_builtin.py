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
    ProviderError,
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
    "games-sources", "tasks-local", "media-server",
    "media-indexer",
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
        # Binding "calendar.today" used by the everyday glance tile.
        "calendar": {"today": time.strftime("%a, %d %b", now)},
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
    load1 = data["loadavg"][0] if data["loadavg"] else 0.0
    mem_pct = data.get("mem_used_pct")
    data["system"] = {
        # Binding "system.summary" (status tile) and "system.gpu" (metric).
        "summary": (
            f"RAM {mem_pct:.0f}% · Load {load1:.2f}"
            if mem_pct is not None else f"Load {load1:.2f}"
        ),
    }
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
    dirty = len([l for l in status.splitlines() if l.strip()])
    return _ok({
        "repo": str(repo),
        "branch": branch or "HEAD",
        "dirty_files": dirty,
        "ahead": int(ahead) if ahead.isdigit() else 0,
        # Binding "git.summary" used by the development repo-status tile.
        "git": {
            "summary": (
                f"{branch or 'HEAD'} · {dirty} changed"
                + (f" · ↑{int(ahead)}" if ahead.isdigit() and int(ahead) else "")
            )
        },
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


# -- MPRIS media players ------------------------------------------------------


def _gvariant_str(raw: str) -> str:
    """Best-effort unwrap of a gdbus ``('Value',)`` / ``<''>`` scalar."""
    raw = raw.strip()
    if raw.startswith("(") and raw.endswith(")"):
        raw = raw[1:-1].strip()
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "'\"":
        raw = raw[1:-1]
    return raw


def _mpris_players() -> list[dict[str, Any]] | None:
    """Enumerate MPRIS players on the session bus.

    Returns ``None`` when the bus/gdbus is unavailable (caller maps that to
    UNCONFIGURED); an empty list means the bus answered with no players.
    """
    import re

    code, out = _run(
        ["gdbus", "call", "--session", "--dest", "org.freedesktop.DBus",
         "--object-path", "/org/freedesktop/DBus",
         "--method", "org.freedesktop.DBus.ListNames"],
        timeout=2.0,
    )
    if code != 0:
        return None
    names = re.findall(r"'(org\.mpris\.MediaPlayer2\.[^']+)'", out)[:4]
    players: list[dict[str, Any]] = []
    for name in names:
        entry: dict[str, Any] = {"id": name.rsplit(".", 1)[-1]}
        code, status = _run(
            ["gdbus", "call", "--session", "--dest", name,
             "--object-path", "/org/mpris/MediaPlayer2",
             "--method", "org.freedesktop.DBus.Properties.Get",
             "org.mpris.MediaPlayer2.Player", "PlaybackStatus"],
            timeout=1.5,
        )
        if code == 0:
            entry["status"] = _gvariant_str(status).lower()
        code, meta = _run(
            ["gdbus", "call", "--session", "--dest", name,
             "--object-path", "/org/mpris/MediaPlayer2",
             "--method", "org.freedesktop.DBus.Properties.Get",
             "org.mpris.MediaPlayer2.Player", "Metadata"],
            timeout=1.5,
        )
        if code == 0:
            title = re.search(r"xesam:title':\s*<\s*'([^']*)'", meta)
            artist = re.search(r"xesam:artist':\s*<\s*\[([^\]]*)\]", meta)
            if title:
                entry["title"] = title.group(1)
            if artist:
                entry["artist"] = ", ".join(
                    re.findall(r"'([^']*)'", artist.group(1))
                )
        players.append(entry)
    return players


def _fetch_mpris(context: dict[str, Any]) -> ProviderResult:
    """Active MPRIS players via the session bus (Plasma/KDE apps)."""
    players = _mpris_players()
    if players is None:
        return _unconfigured("session bus or gdbus unavailable")
    return _ok({"players": players, "count": len(players)})


def _fetch_media_session(context: dict[str, Any]) -> ProviderResult:
    """Now-playing summary for the media environment's live tile.

    Binding ``media.now_playing`` resolves to a display string; the raw
    player list stays available under ``media.players``.
    """
    players = _mpris_players()
    if players is None:
        return _unconfigured("session bus or gdbus unavailable")
    playing = next(
        (p for p in players if p.get("status") == "playing"), players[0] if players else None
    )
    now_playing = ""
    if playing:
        title = playing.get("title") or playing.get("id") or ""
        artist = playing.get("artist") or ""
        now_playing = f"{title} — {artist}" if artist else title
    return _ok({
        "media": {"now_playing": now_playing, "players": players},
    })


# -- Android container (Waydroid) ----------------------------------------------


def _fetch_android_session(context: dict[str, Any]) -> ProviderResult:
    code, out = _run(["waydroid", "status"], timeout=4.0)
    if code == 127 or not out:
        return _unconfigured("waydroid not installed or not responding")
    info: dict[str, str] = {}
    for line in out.splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            info[key.strip().lower().replace(" ", "_")] = value.strip()
    session = info.get("session", "")
    return _ok({
        "session": session or "unknown",
        "container": info.get("container", ""),
        "running": "RUNNING" in session.upper(),
    })


# -- Kodi bridge (loopback JSON-RPC) --------------------------------------------


def _fetch_kodi_bridge(context: dict[str, Any]) -> ProviderResult:
    """Now-playing state from the local Kodi JSON-RPC webserver."""
    import urllib.request

    endpoint = os.environ.get(
        "GATEOS_KODI_RPC", "http://127.0.0.1:8080/jsonrpc"
    ).rstrip("/")

    def call(method: str, params: dict[str, Any] | None = None) -> Any:
        body = json.dumps({
            "jsonrpc": "2.0", "id": 1, "method": method,
            "params": params or {},
        }).encode("utf-8")
        req = urllib.request.Request(
            endpoint, data=body,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=1.5) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        if "error" in payload:
            raise ProviderError(str(payload["error"])[:200])
        return payload.get("result")

    try:
        active = call("Player.GetActivePlayers") or []
    except Exception:
        return _unconfigured("kodi json-rpc unreachable")

    players: list[dict[str, Any]] = []
    for player in active[:2]:
        pid = player.get("playerid")
        entry: dict[str, Any] = {"playerid": pid}
        try:
            item = (call("Player.GetItem", {
                "playerid": pid,
                "properties": ["title", "showtitle", "artist", "album"],
            }) or {}).get("item") or {}
            entry.update({k: item[k] for k in
                          ("title", "showtitle", "artist", "album")
                          if item.get(k)})
            props = call("Player.GetProperties", {
                "playerid": pid,
                "properties": ["speed", "time"],
            }) or {}
            entry["speed"] = props.get("speed")
            entry["position"] = props.get("time", {}).get("label", "")
        except Exception:
            pass
        players.append(entry)
    return _ok({"players": players, "count": len(players)})


# -- network interfaces ---------------------------------------------------------


def _hex_ip(raw: str) -> str:
    try:
        return ".".join(str(int(raw[i:i + 2], 16)) for i in (6, 4, 2, 0))
    except ValueError:
        return ""


def _fetch_security_net(context: dict[str, Any]) -> ProviderResult:
    sys_net = Path("/sys/class/net")
    if not sys_net.is_dir():
        return _unconfigured("sysfs network data unavailable")
    interfaces: list[dict[str, Any]] = []
    for iface in sorted(sys_net.iterdir()):
        try:
            operstate = (iface / "operstate").read_text().strip()
        except OSError:
            operstate = "unknown"
        interfaces.append({"name": iface.name, "operstate": operstate})

    addresses: dict[str, list[str]] = {}
    code, out = _run(["ip", "-o", "-4", "addr", "show"], timeout=2.0)
    if code == 0:
        for line in out.splitlines():
            # e.g. "2: eth0    inet 10.0.2.15/24 brd ..."
            parts = line.split()
            if len(parts) >= 4 and parts[2] == "inet":
                addresses.setdefault(parts[1].rstrip(":"), []).append(
                    parts[3].split("/")[0]
                )
    for iface in interfaces:
        iface["addresses"] = addresses.get(iface["name"], [])

    gateway = ""
    try:
        with open("/proc/net/route", "r", encoding="utf-8") as fh:
            next(fh, None)
            for line in fh:
                cols = line.split()
                if len(cols) >= 3 and cols[1] == "00000000":
                    gateway = _hex_ip(cols[2])
                    break
    except OSError:
        pass
    return _ok({"interfaces": interfaces, "default_gateway": gateway})


# -- security audit log ----------------------------------------------------------


def _fetch_security_audit(context: dict[str, Any]) -> ProviderResult:
    """Recent gateos-api journal entries — the local audit trail.

    Binding ``audit.recent`` resolves to a one-line summary; the raw lines
    stay under ``audit.entries``. Read-only; needs journal read access,
    which the gateosd unit normally has via systemd-journal.
    """
    unit = os.environ.get("GATEOS_API_UNIT", "gateos-api.service")
    code, out = _run(
        ["journalctl", "-u", unit, "-n", "8", "--no-pager", "-o", "cat"],
        timeout=3.0,
    )
    if code != 0:
        return _unconfigured("journal unavailable or not readable")
    entries = [l.strip() for l in out.splitlines() if l.strip()][-8:]
    if not entries:
        return _ok({"audit": {"recent": "no events", "entries": []}})
    return _ok({
        "audit": {
            "recent": f"{len(entries)} events · {entries[-1][:80]}",
            "entries": entries,
        },
    })


# -- security lab posture -------------------------------------------------------


def _fetch_security_lab(context: dict[str, Any]) -> ProviderResult:
    """Live view of the enforcement posture switches."""
    from gateos_manager.security import posture

    return _ok({
        "enforcing": posture.enforcing(),
        "require_manifest_signatures": posture.required(
            "GATEOS_REQUIRE_MANIFEST_SIGNATURES"),
        "require_digests": posture.required("GATEOS_REQUIRE_DIGESTS"),
        "require_update_verify": posture.required(
            "GATEOS_UPDATE_REQUIRE_VERIFY"),
        "require_plugin_signatures": posture.required(
            "GATEOS_REQUIRE_PLUGIN_SIGNATURES"),
    })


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
    running = [c for c in containers if c["state"].upper() == "RUNNING"]
    return _ok({
        # Binding "containers.running" used by the development containers tile;
        # "items" keeps the raw list for list-style consumers.
        "containers": {
            "running": f"{len(running)} running",
            "names": [c["name"] for c in running][:8],
            "items": containers,
        },
        "count": len(containers),
    })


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
    "media-mpris": _fetch_mpris,
    "media-session": _fetch_media_session,
    "android-session": _fetch_android_session,
    "kodi-bridge": _fetch_kodi_bridge,
    "security-net": _fetch_security_net,
    "security-lab": _fetch_security_lab,
    "security-audit": _fetch_security_audit,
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
