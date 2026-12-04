"""Gate-OS bridge service for Kodi (Media environment shell-host).

Skeleton for S7. Talks to the Gate-OS control API (default
http://127.0.0.1:8080, token from the session environment — never stored in
the add-on) and to Kodi's own JSON-RPC/xbmc builtins.

Contract (PROMPT-1 5.4):
  * list/describe/switch environments via the Gate-OS API
  * launch external apps via Kodi's supported builtins (verify availability in
    the targeted Kodi version before relying on them)
  * library data (continue watching, recently added) via Kodi JSON-RPC

Nothing here modifies Kodi core or any upstream file.
"""
from __future__ import annotations

import json
import os
import urllib.request

import xbmc  # noqa: F401  (provided by Kodi at runtime)

API_BASE = os.environ.get("GATEOS_API_URL", "http://127.0.0.1:8088")
TIMEOUT = 5


def _api_token() -> str | None:
    # Credential sources, in order: an explicit session env var, the shared
    # token file (group-readable by the desktop user — see gateos-api.service
    # ExecStartPost), then the per-user session.json written by the Plasma
    # env script. Never log the value.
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


def api_get(path: str):
    token = _api_token()
    req = urllib.request.Request(API_BASE + path)
    if token:
        req.add_header("x-token", token)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
        return json.loads(res.read().decode("utf-8"))


def list_environments() -> list[dict]:
    """GET /environments — names + active flag for the TV-mode router."""
    return api_get("/environments")


def switch_environment(name: str) -> dict:
    """POST /switch/{name} — caller MUST have shown the confirmation sheet
    equivalent on the Kodi side first (same rule as the Gate Menu)."""
    token = _api_token()
    req = urllib.request.Request(
        f"{API_BASE}/switch/{name}", method="POST",
        headers={"x-token": token or ""},
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
        return json.loads(res.read().decode("utf-8"))


def run() -> None:
    xbmc.log("[gateos.bridge] service started", xbmc.LOGINFO)


if __name__ == "__service__":  # Kodi service addon entry point
    run()
