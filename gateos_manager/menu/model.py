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

"""Menu document loading and user-override overlay.

A shipped ``menu.json`` is the default; the user's sparse overlay (validated by
``schemas/menu-overrides.schema.json``) records only deviations: tile order,
hidden tiles/groups, renames, resizes, added tiles, sidebar/group ordering and
theme tweaks. Deleting the overlay restores the shipped menu — updates to the
defaults never clobber user edits because the two are merged at load time.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

SCHEMA_VERSION_V1 = "gateos.menu.v1"
SCHEMA_VERSION_V1_1 = "gateos.menu.v1.1"
KNOWN_VERSIONS = frozenset({SCHEMA_VERSION_V1, SCHEMA_VERSION_V1_1})


def load_menu(path: str | Path) -> dict[str, Any]:
    """Load and minimally sanity-check a menu.json document."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise ValueError("menu document must be an object")
    if doc.get("schemaVersion") not in KNOWN_VERSIONS:
        raise ValueError(f"unsupported schemaVersion {doc.get('schemaVersion')!r}")
    if not doc.get("environment"):
        raise ValueError("menu document lacks environment")
    return doc


def load_menus_dir(root: str | Path, env_dirs: dict[str, str] | None = None) -> dict[str, dict[str, Any]]:
    """Load every ``<dir>/menu.json`` under ``root``.

    ``env_dirs`` maps environment id -> directory name where they differ
    (e.g. ``{"dev": "development"}``); the manifest ``spec.menu.ref`` stays
    authoritative for the real shell.
    """
    root = Path(root)
    env_dirs = env_dirs or {}
    menus: dict[str, dict[str, Any]] = {}
    for menu_path in sorted(root.glob("*/menu.json")):
        doc = load_menu(menu_path)
        env = doc["environment"]
        expected_dir = env_dirs.get(env, env)
        if menu_path.parent.name != expected_dir:
            raise ValueError(f"{menu_path}: directory {menu_path.parent.name!r} does not match environment {env!r} (expected {expected_dir!r})")
        menus[env] = doc
    return menus


def _by_id(items: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {item["id"]: item for item in items if isinstance(item, dict) and "id" in item}


def _apply_tile_patch(tile: dict[str, Any], patch: dict[str, Any]) -> None:
    """Apply one tile-level patch (size/label/icon/pinned)."""
    if "size" in patch:
        tile["size"] = patch["size"]
    if "label" in patch:
        tile["label"] = {"key": tile.get("label", {}).get("key", tile.get("id", "")),
                         "en": patch["label"], "ar": patch["label"]}
    if "icon" in patch:
        tile["icon"] = patch["icon"]
    if patch.get("pinned") is False:
        tile["_unpinned"] = True


def apply_overrides(menu: dict[str, Any], overrides: dict[str, Any] | None) -> dict[str, Any]:
    """Merge a ``menu-overrides.v1`` patch over a shipped menu document.

    The patch is sparse: only ids present in the override are touched, so a
    shipped update that adds or reorders default tiles never loses user edits.
    """
    if not overrides:
        return menu

    merged = json.loads(json.dumps(menu))  # deep copy; menus are plain JSON

    # Ordering of sidebar entries and groups.
    sidebar_order = overrides.get("sidebarOrder")
    if isinstance(sidebar_order, list) and merged.get("sidebar", {}).get("entries"):
        entries = _by_id(merged["sidebar"]["entries"])
        ordered = [entries[i] for i in sidebar_order if i in entries]
        ordered += [e for e in merged["sidebar"]["entries"] if e.get("id") not in set(sidebar_order)]
        merged["sidebar"]["entries"] = ordered

    group_order = overrides.get("groupOrder")
    groups = merged.get("groups") or []
    if isinstance(group_order, list) and groups:
        by_id = _by_id(groups)
        ordered = [by_id[i] for i in group_order if i in by_id]
        ordered += [g for g in groups if g.get("id") not in set(group_order)]
        merged["groups"] = ordered

    group_patches = overrides.get("groups") or {}
    for group in merged.get("groups", []) or []:
        gid = group.get("id")
        patch = group_patches.get(gid)
        if not patch:
            continue
        if patch.get("title"):
            group["title"] = {"key": group.get("title", {}).get("key", gid),
                              "en": patch["title"], "ar": patch["title"]}
        if patch.get("collapsed") is not None:
            group["_collapsed"] = bool(patch["collapsed"])

        hidden_tiles = set(patch.get("hidden", []) or [])

        tiles = group.get("tiles") or []
        tile_patches = patch.get("tiles") or {}
        for tile in tiles:
            tid = tile.get("id")
            tp = tile_patches.get(tid)
            if tp:
                _apply_tile_patch(tile, tp)
            # Recurse one level into folders.
            for child in tile.get("children", []) or []:
                ctid = child.get("id")
                ctp = tile_patches.get(ctid)
                if ctp:
                    _apply_tile_patch(child, ctp)
        for tile in tiles:
            tid = tile.get("id")
            if tid in hidden_tiles:
                tile["_hidden"] = True
            for child in tile.get("children", []) or []:
                if child.get("id") in hidden_tiles:
                    child["_hidden"] = True

        # Hidden tiles must actually leave the document — marking alone would
        # still render them. Folders keep only visible children.
        def _visible(t: dict[str, Any]) -> bool:
            return not t.get("_hidden")

        for tile in tiles:
            if tile.get("children"):
                tile["children"] = [c for c in tile["children"] if _visible(c)]
        # A folder emptied by hiding loses its reason to exist.
        tiles = [t for t in tiles if _visible(t) and not (t.get("kind") == "folder" and not t.get("children"))]
        group["tiles"] = tiles

        # Explicit tile order, then appended user tiles, then leftovers.
        tile_order = patch.get("tileOrder")
        added = patch.get("added") or []
        if tile_order or added:
            new_tiles = list(added)
            for t in new_tiles:
                t["_added"] = True
            all_tiles = tiles + new_tiles
            all_by_id = _by_id(all_tiles)
            if tile_order:
                ordered = [all_by_id[i] for i in tile_order if i in all_by_id]
                ordered += [t for t in all_tiles if t.get("id") not in set(tile_order)]
                group["tiles"] = ordered
            else:
                group["tiles"] = all_tiles

    theme_patch = overrides.get("themeOverrides") or {}
    if theme_patch and merged.get("theme"):
        for key in ("density", "tileStyle"):
            if key in theme_patch:
                merged["theme"][key] = theme_patch[key]

    merged["_overridesApplied"] = True
    merged["_baseRevision"] = overrides.get("baseRevision")
    return merged


def load_with_overrides(menu_path: str | Path, overrides_path: str | Path | None = None) -> dict[str, Any]:
    """Load a menu and its user overlay (when the file exists).

    The shipped ``userOverrides`` field names the per-user file
    (``~/...``); an explicit ``overrides_path`` wins for tests and tooling.
    """
    menu = load_menu(menu_path)
    if overrides_path is None:
        spec = menu.get("userOverrides")
        if isinstance(spec, str) and spec.startswith("~/"):
            # The API runs as the gateosd service account; on the ISO the
            # interactive user's home is injected via GATEOS_USER_HOME so
            # overrides land in the desktop user's ~/.local/share/gateos.
            home = os.environ.get("GATEOS_USER_HOME")
            base = Path(home) if home else Path.home()
            overrides_path = base / spec[2:]
    if overrides_path is not None:
        op = Path(overrides_path)
        if op.is_file():
            overrides = json.loads(op.read_text(encoding="utf-8"))
            menu = apply_overrides(menu, overrides)
    return menu
