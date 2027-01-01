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

"""Gate-OS bridge for Kodi (Media environment shell-host).

Two modes in one file (Kodi dispatches on __name__):

  * service  (__service__) — starts with Kodi, fetches the environment list
    once, logs a summary, then idles. API calls are short and guarded; the
    service never blocks on a dead API (5 s timeout, errors logged only).
  * plugin   (__main__ / plugin://service.gateos.bridge/) — a directory UI:
    lists Gate-OS environments with the active one marked, asks for
    confirmation before switching (same rule as the Gate Menu), then calls
    POST /switch/{name}.

Contract (PROMPT-1 5.4):
  * list/describe/switch environments via the Gate-OS control API
  * library data via Kodi's own JSON-RPC (xbmc.executeJSONRPC)
  * external-app launch is NOT implemented here: there is no Gate-OS API
    endpoint for it and Kodi has no supported builtin for arbitrary host
    binaries — the skin hands off to the desktop session instead.

Nothing here modifies Kodi core or any upstream file.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

import xbmc  # noqa: F401  (provided by Kodi at runtime)

try:
    import xbmcgui  # noqa: F401
except ImportError:  # pragma: no cover - xbmcgui is always present in Kodi
    xbmcgui = None

API_BASE = os.environ.get("GATEOS_API_URL", "http://127.0.0.1:8088").rstrip("/")
TIMEOUT = 5
ADDON_ID = "service.gateos.bridge"
POLL_SECONDS = 300  # service re-checks the API this often; 0 disables


# --------------------------------------------------------------------------
# Credential + HTTP helpers
# --------------------------------------------------------------------------

def _api_token() -> str | None:
    """Credential sources, in order: session env var, the group-shared token
    file (gateos-api.service chgrps it for the desktop group), then the
    per-user session.json written by the Plasma env script. Never logged."""
    token = os.environ.get("GATEOS_API_TOKEN")
    if token:
        return token.strip()
    for path in (
        "/var/lib/gateos/api.token",
        os.path.expanduser("~/.config/gateos/session.json"),
    ):
        try:
            with open(path, encoding="utf-8") as fh:
                raw = fh.read().strip()
        except OSError:
            continue
        if path.endswith(".json"):
            try:
                raw = json.loads(raw).get("token", "")
            except ValueError:
                continue
        else:
            raw = raw.splitlines()[0] if raw else ""
        if raw:
            return str(raw).strip()
    return None


def _request(method: str, path: str, body: dict | None = None):
    """One guarded API call. Returns parsed JSON or None on any failure."""
    token = _api_token()
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(API_BASE + path, data=data, method=method)
    req.add_header("Accept", "application/json")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("x-token", token)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
            payload = res.read().decode("utf-8")
        return json.loads(payload) if payload else {}
    except (urllib.error.URLError, OSError, ValueError) as exc:
        xbmc.log(f"[gateos.bridge] {method} {path} failed: {exc}", xbmc.LOGWARNING)
        return None


def api_get(path: str):
    return _request("GET", path)


def api_post(path: str, body: dict | None = None):
    return _request("POST", path, body)


# --------------------------------------------------------------------------
# Gate-OS API surface
# --------------------------------------------------------------------------

def list_environments() -> list[dict]:
    """GET /environments — names + category for manifests."""
    rows = api_get("/environments")
    return rows if isinstance(rows, list) else []


def menu_index() -> dict:
    """GET /menu — shell environment ids plus the really-active one."""
    data = api_get("/menu")
    return data if isinstance(data, dict) else {}


def enter_state(env: str) -> dict | None:
    """GET /menu/{env}/enter-state — EnterButton snapshot (7 states)."""
    data = api_get(f"/menu/{env}/enter-state")
    return data if isinstance(data, dict) else None


def switch_environment(name: str) -> dict | None:
    """POST /switch/{name}. The caller MUST have shown the confirmation
    dialog first — same rule as the Gate Menu EnterButton."""
    data = api_post(f"/switch/{name}")
    return data if isinstance(data, dict) else None


# --------------------------------------------------------------------------
# Kodi JSON-RPC (library data for the skin: continue watching, recents)
# --------------------------------------------------------------------------

def kodi_rpc(method: str, params: dict | None = None):
    """Synchronous xbmc.executeJSONRPC wrapper; returns the 'result' object
    or None. Only call from plugin/service context, never per-frame."""
    call = {"jsonrpc": "2.0", "method": method, "id": 1}
    if params:
        call["params"] = params
    try:
        raw = xbmc.executeJSONRPC(json.dumps(call))
        parsed = json.loads(raw)
    except (ValueError, RuntimeError) as exc:
        xbmc.log(f"[gateos.bridge] JSON-RPC {method} failed: {exc}", xbmc.LOGWARNING)
        return None
    if "error" in parsed:
        xbmc.log(f"[gateos.bridge] JSON-RPC {method} error: {parsed['error']}",
                 xbmc.LOGWARNING)
        return None
    return parsed.get("result")


def continue_watching() -> list[dict]:
    """VideoLibrary.GetTVShows / GetEpisodes is heavy; use the lightweight
    'continue watching' smart playlist via JSON-RPC Files.GetDirectory on the
    smart playlist path instead — returns [] when the library is offline."""
    res = kodi_rpc("Files.GetDirectory",
                   {"directory": "special://videoplaylists/",
                    "media": "video"})
    # The continue-watching playlist is a virtual directory entry; resolve it.
    if not res:
        return []
    for item in res.get("files", []):
        if "continue" in item.get("label", "").lower():
            sub = kodi_rpc("Files.GetDirectory",
                           {"directory": item["file"], "media": "video"})
            return (sub or {}).get("files", [])
    return []


# --------------------------------------------------------------------------
# Service mode
# --------------------------------------------------------------------------

def run_service() -> None:
    xbmc.log("[gateos.bridge] service started", xbmc.LOGINFO)
    index = menu_index()
    envs = index.get("environments") or []
    active = index.get("active")
    if envs:
        xbmc.log(f"[gateos.bridge] environments={envs} active={active}",
                 xbmc.LOGINFO)
    else:
        rows = list_environments()
        xbmc.log(f"[gateos.bridge] manifests={len(rows)} "
                 f"names={[r.get('name') for r in rows]}", xbmc.LOGINFO)
    if POLL_SECONDS <= 0:
        return
    while not xbmc.abortRequested():
        xbmc.sleep(int(POLL_SECONDS * 1000))
        # Cheap keep-alive: re-log only when the active env changes.
        now = (menu_index() or {}).get("active")
        if now and now != active:
            active = now
            xbmc.log(f"[gateos.bridge] active environment now {now}",
                     xbmc.LOGINFO)


# --------------------------------------------------------------------------
# Plugin mode — environment picker with confirmation-gated switch
# --------------------------------------------------------------------------

def _env_items() -> list[tuple[str, str, bool]]:
    """(id, label, is_active) for every shell environment."""
    index = menu_index()
    active = index.get("active") or ""
    ids = index.get("environments") or []
    names = {r.get("name"): r for r in list_environments()}
    items = []
    for env_id in ids:
        label = env_id
        if env_id in names:
            label = f"{env_id} — {names[env_id].get('category', '')}".rstrip(" —")
        items.append((env_id, label, env_id == active))
    return items


def run_plugin(argv: list[str]) -> None:
    """plugin://service.gateos.bridge/ — directory of environments."""
    action = ""
    env = ""
    for arg in argv[1:]:
        if arg.startswith("action="):
            action = arg.split("=", 1)[1]
        elif arg.startswith("env="):
            env = arg.split("=", 1)[1]

    if action == "switch" and env:
        _confirm_and_switch(env)
        return

    items = _env_items()
    if not items:
        xbmc.log("[gateos.bridge] no environments reported by the API",
                 xbmc.LOGWARNING)
        if xbmcgui:
            xbmcgui.Dialog().notification(
                "Gate-OS", "Control API unreachable or empty", xbmcgui.NOTIFICATION_INFO,
                4000)
        return

    labels = [f"{label}{'  (active)' if active else ''}"
              for _, label, active in items]
    if xbmcgui:
        choice = xbmcgui.Dialog().select("Gate-OS environments", labels)
    else:
        choice = -1
    if choice < 0 or choice >= len(items):
        return
    env_id = items[choice][0]
    xbmc.executebuiltin(
        f"ActivateWindow(busydialog,noclose)")
    try:
        _confirm_and_switch(env_id)
    finally:
        xbmc.executebuiltin("ActivateWindow(busydialog,close)")


def _confirm_and_switch(env_id: str) -> None:
    state = enter_state(env_id) or {}
    st = state.get("state") or state.get("status") or ""
    if st in ("not_installed", "unavailable"):
        if xbmcgui:
            xbmcgui.Dialog().ok(
                "Gate-OS",
                f"{env_id} is {st.replace('_', ' ')} — cannot switch.")
        return
    if xbmcgui:
        ok = xbmcgui.Dialog().yesno(
            "Gate-OS",
            f"Switch the active environment to '{env_id}'?\n\n"
            "Running apps in the current environment are handled by the "
            "per-environment freeze policy.")
        if not ok:
            return
    result = switch_environment(env_id)
    if xbmcgui:
        if result is not None:
            xbmcgui.Dialog().notification(
                "Gate-OS", f"Switch to {env_id} requested",
                xbmcgui.NOTIFICATION_INFO, 4000)
        else:
            xbmcgui.Dialog().notification(
                "Gate-OS", f"Switch to {env_id} failed (API unreachable?)",
                xbmcgui.NOTIFICATION_ERROR, 5000)


if __name__ == "__service__":  # Kodi service addon entry point
    run_service()
elif __name__ == "__main__":  # plugin://service.gateos.bridge/
    run_plugin(sys.argv)
