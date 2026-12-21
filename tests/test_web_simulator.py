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

"""Static checks for the web/gate-menu concept simulator (stdlib + pytest only)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIM = ROOT / "web" / "gate-menu"
FILES = ["index.html", "app.js", "style.css", "README.md"]
ENVS = ["everyday", "gaming", "dev", "design", "media", "security", "business"]
MENU_DIRS = {"dev": "development"}


def _text(name: str) -> str:
    return (SIM / name).read_text(encoding="utf-8")


def _menus() -> dict[str, dict]:
    out = {}
    for env in ENVS:
        path = ROOT / "menus" / MENU_DIRS.get(env, env) / "menu.json"
        out[env] = json.loads(path.read_text(encoding="utf-8"))
    return out


def _walk_icons(node):
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "icon" and isinstance(value, str):
                yield value
            else:
                yield from _walk_icons(value)
    elif isinstance(node, list):
        for item in node:
            yield from _walk_icons(item)


def test_files_exist():
    for name in FILES:
        assert (SIM / name).is_file(), name


def test_lf_line_endings():
    for name in FILES:
        assert b"\r" not in (SIM / name).read_bytes(), name


def test_no_external_network_references():
    for name in FILES:
        text = _text(name)
        found = re.findall(r"https?://[^\s\"'`)>]+", text)
        # README may mention the local dev URL only.
        found = [u for u in found if not (name == "README.md" and u.startswith("http://localhost"))]
        assert not found, f"{name}: {found}"
        assert "//cdn" not in text and "@import" not in text
        assert "@font-face" not in text


def test_no_third_party_loaders():
    for name in ("index.html", "app.js"):
        text = _text(name)
        assert not re.search(r"<script[^>]+src=[\"'](?!app\.js)", text)
        assert "XMLHttpRequest" not in text and "WebSocket" not in text


def test_all_environments_referenced():
    js = _text("app.js")
    for env in ENVS:
        assert re.search(rf"\b{env}\b", js), env
    assert "development" in js  # dev id maps to menus/development


def test_menu_files_fetched_relatively():
    js = _text("app.js")
    assert "../../menus" in js and "menu.json" in js
    assert "../../assets/icons" in js and "ICONS.manifest.json" in js


def test_rtl_handling():
    assert 'dir="ltr"' in _text("index.html")
    js = _text("app.js")
    assert re.search(r'dir\s*=\s*state\.lang === "ar" \? "rtl"', js)
    # logical properties so the sidebar flips with direction
    css = _text("style.css")
    assert "border-inline-end" in css


def test_required_behaviour_markers():
    js = _text("app.js")
    css = _text("style.css")
    assert "prefers-reduced-motion" in css
    assert ":focus-visible" in css
    for key in ("ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Escape"):
        assert key in js
    assert "browsing" in js and "active" in js
    assert "showModal" in js


def test_css_colours_are_tokens():
    tokens = json.loads((ROOT / "docs" / "design" / "tokens.json").read_text(encoding="utf-8"))
    allowed = {v.lower() for v in tokens["color"].values()}
    used = {h.lower() for h in re.findall(r"#[0-9a-fA-F]{6}\b", _text("style.css"))}
    assert used, "style.css declares no colours"
    assert used <= allowed, used - allowed


def test_every_menu_icon_resolves():
    manifest = json.loads((ROOT / "assets" / "icons" / "ICONS.manifest.json").read_text(encoding="utf-8"))
    files = {i["id"]: i["file"] for i in manifest["icons"]}
    for env, menu in _menus().items():
        for ref in set(_walk_icons(menu)):
            if ref.startswith("gateos:"):
                assert ref in files, f"{env}: {ref} missing from manifest"
                assert (ROOT / "assets" / "icons" / files[ref]).is_file(), f"{env}: {ref} file missing"
            else:
                # theme: and app: have no file; the simulator draws a glyph.
                assert ref.startswith(("theme:", "app:")), f"{env}: {ref}"
    # icons the simulator itself asks for
    for ref in ("gateos:menu", "gateos:goto"):
        assert ref in files and (ROOT / "assets" / "icons" / files[ref]).is_file()
    js = _text("app.js")
    assert '"gateos:menu"' in js and '"gateos:goto"' in js


def test_icons_are_original_pack_only():
    manifest = json.loads((ROOT / "assets" / "icons" / "ICONS.manifest.json").read_text(encoding="utf-8"))
    assert all(i["pack"] == "gateos" for i in manifest["icons"])
