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
import urllib.request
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
# built-in implementation yet (accounts/3rd-party bridges).
_UNIMPLEMENTED = {
    "asset-export", "design-render",
    "ultra-ai",
}


# -- provider consent persistence ---------------------------------------------
#
# Opt-in consent for permissioned providers (network/accounts/location/...)
# is stored per "<env>:<provider-id>" in a small JSON file so it survives
# restarts. The API process owns the file; QML never touches it directly.


def _consent_file() -> Path:
    return Path(os.environ.get(
        "GATEOS_CONSENT_PATH", "/var/lib/gateos/provider-consent.json"))


def _read_consents() -> dict[str, bool]:
    try:
        data = json.loads(_consent_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    consents = data.get("consents")
    return dict(consents) if isinstance(consents, dict) else {}


def _write_consents(consents: dict[str, bool]) -> None:
    path = _consent_file()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"consents": consents}, indent=1),
                       encoding="utf-8")
        tmp.replace(path)
    except OSError:
        pass  # consent is best-effort; a read-only fs just re-asks next boot


def load_consents(env_id: str) -> set[str]:
    """Provider ids this environment's user has consented to."""
    prefix = f"{env_id}:"
    return {key[len(prefix):] for key, ok in _read_consents().items()
            if ok and key.startswith(prefix)}


def set_consent(env_id: str, provider_id: str, granted: bool) -> None:
    consents = _read_consents()
    key = f"{env_id}:{provider_id}"
    if granted:
        consents[key] = True
    else:
        consents.pop(key, None)
    _write_consents(consents)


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
        # Section items for the "today" widgetRow.
        "items": [
            {"id": "tk-time", "label": time.strftime("%H:%M", now), "kind": "widget"},
            {"id": "tk-date", "label": time.strftime("%a, %d %b %Y", now), "kind": "widget"},
        ],
    })


# -- system stats -------------------------------------------------------------


def _read_first(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.readline().strip()
    except OSError:
        return ""


def _meminfo() -> dict[str, int]:
    values: dict[str, int] = {}
    try:
        with open("/proc/meminfo", encoding="utf-8") as fh:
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
    # Section items for the gaming "monitor" statStrip.
    data["items"] = [
        {"id": "st-mem", "label": f"RAM {mem_pct:.0f}%" if mem_pct is not None else "RAM —",
         "kind": "widget"},
        {"id": "st-load", "label": f"Load {load1:.2f}", "kind": "widget"},
    ]
    try:
        free_gb = data["disk_free_bytes"] / (1024 ** 3)
        data["items"].append({"id": "st-disk", "label": f"Disk {free_gb:.0f} GB free",
                              "kind": "widget"})
    except (KeyError, TypeError):
        pass
    return _ok(data)


# -- listening ports ----------------------------------------------------------


def _parse_tcp_table(path: str) -> list[dict[str, Any]]:
    ports: list[dict[str, Any]] = []
    try:
        with open(path, encoding="utf-8") as fh:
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
    return _ok({
        "listening": ports,
        "count": len(ports),
        # Section items for the security "open-ports" widgetRow.
        "items": [
            {"id": f"pt-{p['proto']}-{p['port']}",
             "label": f"{p['proto']} {p['port']}", "kind": "widget"}
            for p in ports[:12]
        ],
    })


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
    dirty = len([ln for ln in status.splitlines() if ln.strip()])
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
    return _ok({
        "commits": entries,
        # Section items for the development "workspaces" tileGroup.
        "items": [
            {"id": f"dc-{i}", "label": f"{e['hash']} {e['subject']}",
             "sub": e["when"], "kind": "app"}
            for i, e in enumerate(entries)
        ],
    })


# -- MPRIS media players ------------------------------------------------------


def _gvariant_str(raw: str) -> str:
    """Best-effort unwrap of a gdbus ``('Value',)`` / ``<''>`` scalar."""
    raw = raw.strip()
    if raw.startswith("(") and raw.endswith(")"):
        raw = raw[1:-1].strip()
    raw = raw.rstrip(",").strip()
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
    return _ok({
        "players": players,
        "count": len(players),
        # Section items for the everyday "now-playing" widgetRow.
        "items": [
            {"id": f"mp-{i}",
             "label": (p.get("title") or p.get("id") or "player"),
             "sub": " — ".join(x for x in (p.get("artist"), p.get("status")) if x),
             "kind": "widget"}
            for i, p in enumerate(players[:6])
        ],
    })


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
    return _ok({
        "players": players,
        "count": len(players),
        # Section items for the media "continue" posterRow.
        "items": [
            {"id": f"kb-{i}",
             "label": p.get("title") or p.get("showtitle") or "Kodi",
             "sub": p.get("artist") or ("playing" if p.get("speed") else "paused"),
             "kind": "media"}
            for i, p in enumerate(players)
        ],
    })


# -- game sources ---------------------------------------------------------------


def _path_exists(*paths: str | Path) -> bool:
    return any(Path(p).exists() for p in paths)


def _fetch_games_sources(context: dict[str, Any]) -> ProviderResult:
    """Which game launchers/sources are actually installed.

    Detection is filesystem-only: Steam ships on the ISO, the rest are
    user-installed (deb/rpm, flatpak or native dir). Items keep the same
    ids/actions as the static placeholders so taps behave identically.
    """
    home = _user_home()
    flatpak_exports = Path("/var/lib/flatpak/exports/bin")
    items: list[dict[str, Any]] = []
    if _path_exists(
        "/usr/share/applications/steam.desktop",
        "/usr/games/steam", "/usr/bin/steam",
        home / ".steam", home / ".local/share/Steam",
        flatpak_exports / "com.valvesoftware.Steam",
    ):
        items.append({"id": "src-steam", "label": "Steam",
                      "kind": "app", "action": "open:steam"})
    if _path_exists(
        home / ".local/share/lutris", home / ".config/lutris",
        "/usr/games/lutris", "/usr/bin/lutris",
        flatpak_exports / "net.lutris.Lutris",
    ):
        items.append({"id": "src-lutris", "label": "Lutris",
                      "kind": "app", "action": "open:lutris"})
    if _path_exists(
        home / ".config/heroic",
        home / ".var/app/com.heroicgameslauncher.hgl",
        flatpak_exports / "com.heroicgameslauncher.hgl",
        "/usr/bin/heroic",
    ):
        items.append({"id": "src-heroic", "label": "Heroic",
                      "kind": "app", "action": "open:heroic"})
    if _path_exists(
        "/usr/share/applications/org.libretro.RetroArch.desktop",
        "/usr/games/retroarch", "/usr/bin/retroarch",
        home / ".config/retroarch",
    ):
        items.append({"id": "src-retro", "label": "RetroArch",
                      "kind": "app", "action": "open:retroarch"})
    if _path_exists(
        home / ".local/share/waydroid", "/var/lib/waydroid",
        "/usr/bin/waydroid",
    ):
        items.append({"id": "src-android", "label": "Android games",
                      "kind": "app", "action": "open:android-games"})
    return _ok({
        "items": items,
        "games": {"sources": items, "count": len(items)},
    })


def _lutris_recent_games(limit: int = 12) -> list[dict[str, Any]] | None:
    """Recently played games from the Lutris database, newest first.

    Returns ``None`` when Lutris is not installed or the DB is unreadable —
    callers map that to UNCONFIGURED. Read-only ``mode=ro`` connection.
    """
    import sqlite3

    db = _user_home() / ".local" / "share" / "lutris" / "pga.db"
    if not db.is_file():
        return None
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=1.0)
        try:
            rows = con.execute(
                "SELECT name, runner, lastplayed, playtime FROM games "
                "WHERE lastplayed > 0 ORDER BY lastplayed DESC LIMIT ?",
                (limit,),
            ).fetchall()
        finally:
            con.close()
    except Exception:
        return None
    items: list[dict[str, Any]] = []
    for i, (name, runner, _lastplayed, playtime) in enumerate(rows):
        sub_parts = []
        if runner:
            sub_parts.append(str(runner))
        if playtime:
            sub_parts.append(f"{int(playtime) // 3600}h played")
        items.append({
            "id": f"lg-{i}",
            "label": name or "game",
            "sub": " · ".join(sub_parts),
            "kind": "game",
            "action": "open:lutris",
        })
    return items


def _fetch_games_recent(context: dict[str, Any]) -> ProviderResult:
    items = _lutris_recent_games()
    if items is None:
        return _unconfigured("lutris database not available")
    return _ok({"items": items, "games": {"recent": items, "count": len(items)}})


def _fetch_games_lastplayed(context: dict[str, Any]) -> ProviderResult:
    items = _lutris_recent_games()
    if items is None:
        return _unconfigured("lutris database not available")
    return _ok({"items": items, "games": {"lastplayed": items, "count": len(items)}})


def _retroarch_savestate_roms(limit: int = 12) -> list[dict[str, Any]]:
    """ROMs with RetroArch savestates, newest state first.

    RetroArch keeps states as ``<rom>.<slot>.state`` (+ ``.state.png``
    previews) under ``~/.config/retroarch/states`` (or a custom
    ``savestate_directory`` — only the default is scanned)."""
    states_dir = _user_home() / ".config" / "retroarch" / "states"
    if not states_dir.is_dir():
        return []
    roms: dict[str, float] = {}
    try:
        for f in states_dir.iterdir():
            if not f.is_file() or not f.name.endswith(".state"):
                continue
            rom = f.name[: -len(".state")]
            rom = rom.rsplit(".", 1)[0] if "." in rom else rom
            if not rom:
                continue
            try:
                mt = f.stat().st_mtime
            except OSError:
                continue
            roms[rom] = max(mt, roms.get(rom, 0.0))
    except OSError:
        return []
    ordered = sorted(roms.items(), key=lambda kv: kv[1], reverse=True)[:limit]
    return [{
        "id": f"ra-{i}", "label": rom, "sub": "savestate",
        "kind": "game", "action": "open:retroarch",
    } for i, (rom, _mt) in enumerate(ordered)]


def _fetch_games_continue(context: dict[str, Any]) -> ProviderResult:
    """"Continue playing": Lutris games with recorded playtime plus ROMs
    with RetroArch savestates — both purely local, no permission needed."""
    items: list[dict[str, Any]] = []
    lutris = _lutris_recent_games(limit=8) or []
    items.extend(lutris)
    items.extend(_retroarch_savestate_roms(limit=8))
    if not items:
        return _unconfigured("no continue-playing data "
                             "(lutris/retroarch not found)")
    return _ok({"items": items,
                "games": {"continue": items, "count": len(items)}})


# -- local file-backed providers -------------------------------------------------


_MEDIA_EXTS = {
    ".mkv", ".mp4", ".webm", ".avi", ".mov", ".m4v", ".ts",
    ".mp3", ".flac", ".ogg", ".oga", ".wav", ".m4a", ".aac", ".opus",
}
_DESIGN_EXTS = {
    ".kra", ".psd", ".psb", ".ai", ".svg", ".xcf", ".blend",
    ".fcstd", ".sketch", ".pdn", ".ora", ".fig",
}
_SKIP_DIRS = {".cache", ".config", ".local", "node_modules", "__pycache__"}


def _user_home() -> Path:
    return Path(os.environ.get("GATEOS_USER_HOME") or Path.home())


def _scan_recent_files(
    dirs_env: str,
    default_subdirs: list[str],
    exts: set[str],
    *,
    max_depth: int = 3,
    max_files: int = 4000,
    top: int = 12,
) -> list[dict[str, Any]]:
    """Recent user files under configured directories, newest first.

    Directories come from ``dirs_env`` (os.pathsep-separated, ``~`` expanded)
    or sensible per-user defaults. Bounded walk: hidden dirs, dependency
    caches and deep trees are pruned so a fetch stays cheap.
    """
    raw = os.environ.get(dirs_env)
    roots: list[Path] = []
    for part in (raw.split(os.pathsep) if raw else default_subdirs):
        p = Path(part).expanduser()
        if not p.is_absolute():
            p = _user_home() / p
        roots.append(p)

    home = _user_home()
    found: list[tuple[float, Path]] = []
    for root in roots:
        if not root.is_dir():
            continue
        scanned = 0
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [
                d for d in dirnames
                if not d.startswith(".") and d not in _SKIP_DIRS
            ]
            try:
                depth = len(Path(dirpath).relative_to(root).parts)
            except ValueError:
                depth = 99
            if depth >= max_depth:
                dirnames[:] = []
            for fn in filenames:
                scanned += 1
                if scanned > max_files:
                    break
                if Path(fn).suffix.lower() not in exts:
                    continue
                fp = Path(dirpath) / fn
                try:
                    found.append((fp.stat().st_mtime, fp))
                except OSError:
                    continue
            if scanned > max_files:
                break
        if scanned > max_files:
            break

    found.sort(key=lambda t: -t[0])
    items: list[dict[str, Any]] = []
    for i, (_, fp) in enumerate(found[:top]):
        try:
            rel = str(fp.relative_to(home))
        except ValueError:
            rel = str(fp)
        items.append({
            "id": f"f{i}", "label": fp.stem, "sub": rel, "kind": "media",
        })
    return items


def _fetch_media_indexer(context: dict[str, Any]) -> ProviderResult:
    """Recently added media files under the user's media directories."""
    items = _scan_recent_files(
        "GATEOS_MEDIA_DIRS", ["Videos", "Music", "Pictures"], _MEDIA_EXTS,
    )
    return _ok({"items": items, "media": {"recent": items, "count": len(items)}})


def _fetch_design_recents(context: dict[str, Any]) -> ProviderResult:
    """Recently modified design project files."""
    items = _scan_recent_files(
        "GATEOS_DESIGN_DIRS", ["Documents"], _DESIGN_EXTS,
    )
    return _ok({"items": items, "design": {"recents": items, "count": len(items)}})


def _fetch_tasks_local(context: dict[str, Any]) -> ProviderResult:
    """Local tasks store at ~/.local/share/gateos/tasks.json.

    Contract: ``{"tasks": [{"id","title","due":"YYYY-MM-DD","done":bool}]}``.
    Written by Gate-OS task apps; read-only here.
    """
    path = Path(
        os.environ.get("GATEOS_TASKS_FILE")
        or (_user_home() / ".local" / "share" / "gateos" / "tasks.json")
    )
    if not path.is_file():
        return _unconfigured("no local tasks store")
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return _error(exc)
    tasks = doc.get("tasks") if isinstance(doc, dict) else doc
    if not isinstance(tasks, list):
        return _unconfigured("tasks store has unexpected shape")

    today = time.strftime("%Y-%m-%d")
    open_tasks = [
        t for t in tasks
        if isinstance(t, dict) and not t.get("done")
    ]
    due_today = sum(
        1 for t in open_tasks if str(t.get("due", ""))[:10] == today
    )
    upcoming = sum(
        1 for t in open_tasks
        if str(t.get("due", ""))[:10] > today
    )
    return _ok({
        "tasks": {"total": len(open_tasks), "due_today": due_today,
                  "upcoming": upcoming},
        # Section items for the everyday "tasks" widgetRow.
        "items": [
            {"id": "tk-today", "label": {"en": "Today", "ar": "اليوم"},
             "sub": f"{due_today} due", "kind": "widget"},
            {"id": "tk-upcoming", "label": {"en": "Upcoming", "ar": "القادمة"},
             "sub": f"{upcoming} later", "kind": "widget"},
        ],
    })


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
        with open("/proc/net/route", encoding="utf-8") as fh:
            next(fh, None)
            for line in fh:
                cols = line.split()
                if len(cols) >= 3 and cols[1] == "00000000":
                    gateway = _hex_ip(cols[2])
                    break
    except OSError:
        pass
    return _ok({
        "interfaces": interfaces,
        "default_gateway": gateway,
        # Section items: one chip per interface with its state/addresses.
        "items": [
            {"id": f"if-{i}", "label": iface["name"],
             "sub": iface["operstate"] + (
                 " · " + ", ".join(iface["addresses"][:2])
                 if iface["addresses"] else ""),
             "kind": "widget"}
            for i, iface in enumerate(interfaces[:8])
        ],
    })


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
    entries = [ln.strip() for ln in out.splitlines() if ln.strip()][-8:]
    if not entries:
        return _ok({"audit": {"recent": "no events", "entries": []}, "items": []})
    return _ok({
        "audit": {
            "recent": f"{len(entries)} events · {entries[-1][:80]}",
            "entries": entries,
        },
        # Section items: newest first for list-style consumers.
        "items": [
            {"id": f"au-{i}", "label": e[:120], "kind": "app"}
            for i, e in enumerate(reversed(entries))
        ],
    })


# -- security lab posture -------------------------------------------------------


def _fetch_security_lab(context: dict[str, Any]) -> ProviderResult:
    """Live view of the enforcement posture switches."""
    from gateos_manager.security import posture

    flags = {
        "enforcing": posture.enforcing(),
        "require_manifest_signatures": posture.required(
            "GATEOS_REQUIRE_MANIFEST_SIGNATURES"),
        "require_digests": posture.required("GATEOS_REQUIRE_DIGESTS"),
        "require_update_verify": posture.required(
            "GATEOS_UPDATE_REQUIRE_VERIFY"),
        "require_plugin_signatures": posture.required(
            "GATEOS_REQUIRE_PLUGIN_SIGNATURES"),
    }
    labels = {
        "enforcing": "Enforcement",
        "require_manifest_signatures": "Manifest signatures",
        "require_digests": "Digest pins",
        "require_update_verify": "Update verify",
        "require_plugin_signatures": "Plugin signatures",
    }
    return _ok({
        **flags,
        "security_lab": flags,
        # Section items for the security "lab" widgetRow (lb-* slots).
        "items": [
            {"id": f"lb-{i}", "label": labels[key],
             "sub": "on" if flags[key] else "off", "kind": "widget"}
            for i, key in enumerate(labels)
        ],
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
        # Section items for the development "containers" tileGroup.
        "items": [
            {"id": f"ct-{i}", "label": c["name"], "sub": c["status"],
             "kind": "app"}
            for i, c in enumerate(containers[:8])
        ],
    })


# -- weather (network + consent gated) ----------------------------------------

# WMO weather interpretation codes -> (label, icon-ish glyph). Kept small;
# unknown codes fall back to "Unknown".
_WMO = {
    0: ("Clear sky", "sun"), 1: ("Mostly clear", "sun"),
    2: ("Partly cloudy", "sun-cloud"), 3: ("Overcast", "cloud"),
    45: ("Fog", "fog"), 48: ("Rime fog", "fog"),
    51: ("Light drizzle", "rain"), 53: ("Drizzle", "rain"), 55: ("Heavy drizzle", "rain"),
    56: ("Freezing drizzle", "rain"), 57: ("Freezing drizzle", "rain"),
    61: ("Light rain", "rain"), 63: ("Rain", "rain"), 65: ("Heavy rain", "rain"),
    66: ("Freezing rain", "rain"), 67: ("Freezing rain", "rain"),
    71: ("Light snow", "snow"), 73: ("Snow", "snow"), 75: ("Heavy snow", "snow"),
    77: ("Snow grains", "snow"),
    80: ("Light showers", "rain"), 81: ("Showers", "rain"), 82: ("Heavy showers", "rain"),
    85: ("Snow showers", "snow"), 86: ("Snow showers", "snow"),
    95: ("Thunderstorm", "storm"), 96: ("Thunderstorm + hail", "storm"),
    99: ("Thunderstorm + hail", "storm"),
}


def _weather_config() -> dict[str, Any] | None:
    """Location for the weather provider. Read-only config the user writes;
    no geolocation permission is needed because nothing asks the OS."""
    candidates = []
    env_path = os.environ.get("GATEOS_WEATHER_CONFIG")
    if env_path:
        candidates.append(Path(env_path))
    home = os.environ.get("GATEOS_USER_HOME") or os.path.expanduser("~")
    candidates.append(Path(home) / ".config/gateos/weather.json")
    candidates.append(Path("/etc/gateos/weather.json"))
    for path in candidates:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        try:
            lat, lon = float(data["latitude"]), float(data["longitude"])
        except (KeyError, TypeError, ValueError):
            continue
        return {"latitude": lat, "longitude": lon,
                "label": str(data.get("label") or "")}
    return None


def _fetch_weather(context: dict[str, Any]) -> ProviderResult:
    cfg = _weather_config()
    if cfg is None:
        return _unconfigured("no location configured "
                             "(~/.config/gateos/weather.json)")
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={cfg['latitude']}&longitude={cfg['longitude']}"
        "&current=temperature_2m,relative_humidity_2m,apparent_temperature,"
        "weather_code,wind_speed_10m&timezone=auto&forecast_days=1"
    )
    try:
        with urllib.request.urlopen(url, timeout=5) as res:
            payload = json.loads(res.read().decode("utf-8"))
    except Exception as exc:
        return _error(exc)
    cur = payload.get("current") or {}
    code = int(cur.get("weather_code") or -1)
    label, glyph = _WMO.get(code, ("Unknown", "cloud"))
    temp = cur.get("temperature_2m")
    place = cfg["label"] or "Current location"
    summary = f"{temp:.0f}°C" if isinstance(temp, (int, float)) else "--"
    data = {
        "location": place,
        "temperature_c": temp,
        "feels_like_c": cur.get("apparent_temperature"),
        "humidity": cur.get("relative_humidity_2m"),
        "wind_kmh": cur.get("wind_speed_10m"),
        "weather_code": code,
        "condition": label,
        "glyph": glyph,
        # Binding "weather.summary" used by live tiles.
        "weather": {"summary": f"{summary} · {label}"},
        # Section items for the everyday "weather" widgetRow. SectionsView
        # renders label+sub, so the reading goes in `sub` (value kept for
        # future consumers).
        "items": [
            {"id": "wx-now", "kind": "widget",
             "label": {"key": "item.wx-now", "en": "Now", "ar": "الآن"},
             "value": summary, "sub": f"{summary} · {label}"},
            {"id": "wx-feels", "kind": "widget",
             "label": {"key": "item.wx-feels", "en": "Feels like", "ar": "الإحساس"},
             "value": (f"{cur['apparent_temperature']:.0f}°C"
                       if isinstance(cur.get("apparent_temperature"), (int, float)) else "--"),
             "sub": place},
            {"id": "wx-wind", "kind": "widget",
             "label": {"key": "item.wx-wind", "en": "Wind", "ar": "الرياح"},
             "value": (f"{cur['wind_speed_10m']:.0f} km/h"
                       if isinstance(cur.get("wind_speed_10m"), (int, float)) else "--"),
             "sub": (f"{cur['wind_speed_10m']:.0f} km/h"
                     if isinstance(cur.get("wind_speed_10m"), (int, float)) else "--")},
            {"id": "wx-hum", "kind": "widget",
             "label": {"key": "item.wx-hum", "en": "Humidity", "ar": "الرطوبة"},
             "value": (f"{cur['relative_humidity_2m']:.0f}%"
                       if isinstance(cur.get("relative_humidity_2m"), (int, float)) else "--"),
             "sub": (f"{cur['relative_humidity_2m']:.0f}%"
                     if isinstance(cur.get("relative_humidity_2m"), (int, float)) else "--")},
        ],
    }
    return _ok(data)


# -- Odoo business providers (network + consent gated) ------------------------
#
# All business-* providers and odoo-kpi talk to a user-configured Odoo
# instance over JSON-RPC. Config: ~/.config/gateos/odoo.json or
# /etc/gateos/odoo.json (GATEOS_ODOO_CONFIG) with {url, db, login, api_key}.
# api_key is used as the RPC password. Model/method choices are the standard
# Community apps (contacts, sales, project, activities) — they need a live
# audit against the real instance (docs/qa/menu-verification.md).


def _odoo_config() -> dict[str, Any] | None:
    candidates = []
    env_path = os.environ.get("GATEOS_ODOO_CONFIG")
    if env_path:
        candidates.append(Path(env_path))
    home = os.environ.get("GATEOS_USER_HOME") or os.path.expanduser("~")
    candidates.append(Path(home) / ".config/gateos/odoo.json")
    candidates.append(Path("/etc/gateos/odoo.json"))
    for path in candidates:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        url = str(data.get("url") or "").rstrip("/")
        db = str(data.get("db") or "")
        login = str(data.get("login") or "")
        key = str(data.get("api_key") or data.get("password") or "")
        if url.startswith("http") and db and login and key:
            return {"url": url, "db": db, "login": login, "api_key": key}
    return None


_ODOO_AUTH_CACHE: dict[str, tuple[float, int]] = {}


def _odoo_uid(cfg: dict[str, Any]) -> int:
    """Authenticate -> uid, cached for 5 minutes per config."""
    cache_key = f"{cfg['url']}|{cfg['db']}|{cfg['login']}"
    hit = _ODOO_AUTH_CACHE.get(cache_key)
    if hit and time.time() - hit[0] < 300:
        return hit[1]
    body = {"jsonrpc": "2.0", "method": "call", "id": 1, "params": {
        "service": "common", "method": "authenticate",
        "args": [cfg["db"], cfg["login"], cfg["api_key"], {}]}}
    req = urllib.request.Request(
        cfg["url"] + "/jsonrpc", data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=8) as res:
        payload = json.loads(res.read().decode("utf-8"))
    if payload.get("error"):
        raise ProviderError(str(payload["error"])[:200])
    uid = payload.get("result")
    if not isinstance(uid, int) or uid <= 0:
        raise ProviderError("odoo authentication failed")
    _ODOO_AUTH_CACHE[cache_key] = (time.time(), uid)
    return uid


def _odoo_call(cfg: dict[str, Any], model: str, method: str,
               args: list[Any] | None = None,
               kwargs: dict[str, Any] | None = None) -> Any:
    uid = _odoo_uid(cfg)
    body = {"jsonrpc": "2.0", "method": "call", "id": 1, "params": {
        "service": "object", "method": "execute_kw",
        "args": [cfg["db"], uid, cfg["api_key"], model, method,
                 args or [], kwargs or {}]}}
    req = urllib.request.Request(
        cfg["url"] + "/jsonrpc", data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=8) as res:
        payload = json.loads(res.read().decode("utf-8"))
    if payload.get("error"):
        raise ProviderError(str(payload["error"])[:200])
    return payload.get("result")


def _odoo_ready() -> dict[str, Any] | ProviderResult:
    cfg = _odoo_config()
    if cfg is None:
        return _unconfigured("no Odoo config "
                             "(~/.config/gateos/odoo.json)")
    return cfg


def _m2o(value: Any) -> str:
    """many2one fields arrive as [id, display_name]."""
    if isinstance(value, (list, tuple)) and len(value) == 2:
        return str(value[1])
    return ""


def _fetch_odoo_directory(context: dict[str, Any]) -> ProviderResult:
    cfg = _odoo_ready()
    if isinstance(cfg, ProviderResult):
        return cfg
    rows = _odoo_call(cfg, "res.partner", "search_read", kwargs={
        "domain": [], "fields": ["name", "function", "city", "email"],
        "limit": 12, "order": "id desc"}) or []
    items = [{
        "id": f"ct-{i}", "kind": "app",
        "label": {"key": f"item.ct-{i}",
                  "en": str(r.get("name") or "?"),
                  "ar": str(r.get("name") or "?")},
        "sub": " · ".join(x for x in (
            str(r.get("function") or ""), str(r.get("city") or "")) if x),
    } for i, r in enumerate(rows)]
    return _ok({"items": items,
                "people": {"count": len(items), "items": items}})


def _fetch_odoo_pipeline(context: dict[str, Any]) -> ProviderResult:
    cfg = _odoo_ready()
    if isinstance(cfg, ProviderResult):
        return cfg
    rows = _odoo_call(cfg, "sale.order", "search_read", kwargs={
        "domain": [("state", "in", ["sale", "done"])],
        "fields": ["name", "partner_id", "amount_total", "state",
                   "date_order"],
        "limit": 12, "order": "date_order desc"}) or []
    items = []
    for i, r in enumerate(rows):
        amount = r.get("amount_total")
        sub = " · ".join(x for x in (
            _m2o(r.get("partner_id")),
            f"{amount:,.0f}" if isinstance(amount, (int, float)) else "",
            str(r.get("state") or "")) if x)
        items.append({
            "id": f"so-{i}", "kind": "app",
            "label": {"key": f"item.so-{i}",
                      "en": str(r.get("name") or "?"),
                      "ar": str(r.get("name") or "?")},
            "sub": sub,
        })
    return _ok({"items": items,
                "pipeline": {"count": len(items), "items": items}})


def _fetch_odoo_today(context: dict[str, Any]) -> ProviderResult:
    cfg = _odoo_ready()
    if isinstance(cfg, ProviderResult):
        return cfg
    today = time.strftime("%Y-%m-%d")
    rows = _odoo_call(cfg, "project.task", "search_read", kwargs={
        "domain": [("date_deadline", "=", today)],
        "fields": ["name", "project_id", "user_ids"],
        "limit": 8, "order": "id"}) or []
    items = [{
        "id": f"tk-{i}", "kind": "app",
        "label": {"key": f"item.tk-{i}",
                  "en": str(r.get("name") or "?"),
                  "ar": str(r.get("name") or "?")},
        "sub": _m2o(r.get("project_id")),
    } for i, r in enumerate(rows)]
    return _ok({"today": {"due": len(items), "items": items},
                "items": items})


def _fetch_odoo_alerts(context: dict[str, Any]) -> ProviderResult:
    cfg = _odoo_ready()
    if isinstance(cfg, ProviderResult):
        return cfg
    uid = _odoo_uid(cfg)
    today = time.strftime("%Y-%m-%d")
    rows = _odoo_call(cfg, "mail.activity", "search_read", kwargs={
        "domain": [("user_id", "=", uid)],
        "fields": ["summary", "res_model", "date_deadline"],
        "limit": 8, "order": "date_deadline"}) or []
    items = [{
        "id": f"ac-{i}", "kind": "app",
        "label": {"key": f"item.ac-{i}",
                  "en": str(r.get("summary") or "activity"),
                  "ar": str(r.get("summary") or "activity")},
        "sub": " · ".join(x for x in (
            str(r.get("res_model") or ""),
            str(r.get("date_deadline") or "")) if x),
    } for i, r in enumerate(rows)]
    overdue = sum(1 for r in rows
                  if str(r.get("date_deadline") or "") < today)
    return _ok({"alerts": {"open": len(items), "overdue": overdue,
                          "items": items},
                "items": items})


def _fetch_odoo_services(context: dict[str, Any]) -> ProviderResult:
    """statStrip: headline counts from the three core Odoo apps."""
    cfg = _odoo_ready()
    if isinstance(cfg, ProviderResult):
        return cfg

    def count(model: str, domain: list[Any]) -> int:
        try:
            return int(_odoo_call(cfg, model, "search_count",
                                  args=[domain]) or 0)
        except Exception:
            return -1

    partners = count("res.partner", [])
    orders = count("sale.order", [("state", "in", ["sale", "done"])])
    tasks = count("project.task", [("state", "not in", ["1", "1_done"])])

    def stat(en: str, ar: str, n: int) -> dict[str, Any]:
        return {"id": en.lower().replace(" ", "-"), "kind": "record",
                "label": {"en": f"{en}: {n}" if n >= 0 else en,
                          "ar": f"{ar}: {n}" if n >= 0 else ar}}

    items = [
        stat("Contacts", "جهات الاتصال", partners),
        stat("Open orders", "طلبات مفتوحة", orders),
        stat("Open tasks", "مهام مفتوحة", tasks),
    ]
    return _ok({"services": {"contacts": partners, "orders": orders,
                            "tasks": tasks, "items": items},
                "items": items})


def _fetch_odoo_kpi(context: dict[str, Any]) -> ProviderResult:
    """Live-tile bindings: odoo.invoices.open, odoo.tasks.due (+ more)."""
    cfg = _odoo_ready()
    if isinstance(cfg, ProviderResult):
        return cfg

    def count(model: str, domain: list[Any]) -> int:
        try:
            return int(_odoo_call(cfg, model, "search_count",
                                  args=[domain]) or 0)
        except Exception:
            return -1

    today = time.strftime("%Y-%m-%d")
    invoices_open = count("account.move", [
        ("move_type", "in", ["out_invoice", "out_refund"]),
        ("payment_state", "in", ["not_paid", "partial"]),
        ("state", "=", "posted")])
    tasks_due = count("project.task", [
        ("date_deadline", "<=", today),
        ("state", "not in", ["1", "1_done"])])
    return _ok({
        "odoo": {
            "invoices": {"open": invoices_open},
            "tasks": {"due": tasks_due},
        },
        "items": [
            {"id": "kpi-inv", "kind": "record",
             "label": {"en": f"Open invoices: {invoices_open}",
                       "ar": f"فواتير مفتوحة: {invoices_open}"}},
            {"id": "kpi-tasks", "kind": "record",
             "label": {"en": f"Tasks due: {tasks_due}",
                       "ar": f"مهام مستحقة: {tasks_due}"}},
        ],
    })


# -- media server (Jellyfin; network + consent gated) --------------------------


def _jellyfin_config() -> dict[str, Any] | None:
    """Jellyfin connection: {url, api_key}. api_key is a Jellyfin "API Keys"
    token sent as X-Emby-Token — never logged."""
    candidates = []
    env_path = os.environ.get("GATEOS_JELLYFIN_CONFIG")
    if env_path:
        candidates.append(Path(env_path))
    home = os.environ.get("GATEOS_USER_HOME") or os.path.expanduser("~")
    candidates.append(Path(home) / ".config/gateos/jellyfin.json")
    candidates.append(Path("/etc/gateos/jellyfin.json"))
    for path in candidates:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        url = str(data.get("url") or "").rstrip("/")
        key = str(data.get("api_key") or "")
        if url.startswith("http") and key:
            return {"url": url, "api_key": key}
    return None


def _jf_get(cfg: dict[str, Any], path: str) -> Any:
    req = urllib.request.Request(
        cfg["url"] + path,
        headers={"X-Emby-Token": cfg["api_key"], "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=5) as res:
        return json.loads(res.read().decode("utf-8"))


def _fetch_media_server(context: dict[str, Any]) -> ProviderResult:
    cfg = _jellyfin_config()
    if cfg is None:
        return _unconfigured("no Jellyfin config "
                             "(~/.config/gateos/jellyfin.json)")
    try:
        info = _jf_get(cfg, "/System/Info/Public")
    except Exception as exc:
        return _error(exc)
    server_name = str(info.get("ServerName") or "Media server")
    version = str(info.get("Version") or "")
    try:
        albums = _jf_get(
            cfg,
            "/Items?IncludeItemTypes=MusicAlbum&SortBy=DateCreated"
            "&SortOrder=Descending&Limit=12"
            "&Fields=AlbumArtist,ProductionYear&EnableImageTypes=Primary")
    except Exception:
        albums = {"Items": []}
    items = []
    for i, album in enumerate((albums or {}).get("Items") or []):
        title = str(album.get("Name") or "?")
        artist = str(album.get("AlbumArtist") or "")
        year = album.get("ProductionYear")
        sub = " · ".join(x for x in (artist, str(year) if year else "") if x)
        items.append({
            "id": f"alb-{album.get('Id', i)}", "kind": "app",
            "label": {"key": f"item.alb-{i}", "en": title, "ar": title},
            "sub": {"en": sub, "ar": sub} if sub else None,
            "icon": "audio-music",
        })
    return _ok({
        "server": {"name": server_name, "version": version},
        "summary": f"{server_name} {version}".strip(),
        # Section items for the media "music" posterRow.
        "items": items,
    })


_FETCHERS = {
    "time-local": _fetch_clock,
    "local-calendar": _fetch_clock,
    "weather-default": _fetch_weather,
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
    "media-indexer": _fetch_media_indexer,
    "design-recents": _fetch_design_recents,
    "tasks-local": _fetch_tasks_local,
    "games-sources": _fetch_games_sources,
    "games-recent": _fetch_games_recent,
    "games-lastplayed": _fetch_games_lastplayed,
    "games-continue": _fetch_games_continue,
    "media-server": _fetch_media_server,
    "odoo-kpi": _fetch_odoo_kpi,
    "business-today": _fetch_odoo_today,
    "business-directory": _fetch_odoo_directory,
    "business-pipeline": _fetch_odoo_pipeline,
    "business-services": _fetch_odoo_services,
    "business-alerts": _fetch_odoo_alerts,
}


def build_registry(env_id: str, menu_doc: dict[str, Any]) -> ProviderRegistry:
    """Build a registry seeded from a menu document's ``providers`` block.

    Implemented ids get a working fetcher; declared-but-unimplemented ids get
    a provider that always reports UNCONFIGURED so the UI can show its
    placeholder state instead of an error.
    """
    registry = ProviderRegistry()
    registry.consented.update(load_consents(env_id))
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
