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

"""Menu model tests: loading, directory/env matching, override overlay."""
from __future__ import annotations

import json

import pytest

from gateos_manager.menu.model import (
    KNOWN_VERSIONS,
    SCHEMA_VERSION_V1_1,
    apply_overrides,
    load_menu,
    load_menus_dir,
    load_with_overrides,
)

ENVS = ["everyday", "gaming", "dev", "design", "media", "security", "business"]


def _menu(**kw):
    base = {
        "schemaVersion": "gateos.menu.v1",
        "environment": "everyday",
        "revision": 1,
        "meta": {"title": {"key": "t", "en": "E", "ar": "E"},
                 "description": {"key": "d", "en": "D", "ar": "D"},
                 "license": "GPL-3.0-or-later"},
        "theme": {"template": "calm-grid", "accent": "#d9583f", "accentStrong": "#a9342b",
                  "onAccent": "#fffdf8", "surface": "#fffdf8", "onSurface": "#17202a"},
        "sidebar": {"selectionBehavior": "browse", "entries": [
            {"id": e, "label": {"key": f"e.{e}", "en": e, "ar": e}, "icon": "theme:x"}
            for e in ENVS
        ]},
        "groups": [{"id": "g1", "title": {"key": "g", "en": "G", "ar": "G"}, "source": "static",
                    "tiles": [
                        {"id": "t1", "kind": "app", "size": "medium",
                         "label": {"key": "t1", "en": "T1", "ar": "T1"},
                         "desktopId": "a.desktop", "provenance": "open-source",
                         "distribution": "bundled"},
                        {"id": "t2", "kind": "app", "size": "small",
                         "label": {"key": "t2", "en": "T2", "ar": "T2"},
                         "desktopId": "b.desktop", "provenance": "open-source",
                         "distribution": "bundled"},
                    ]}],
        "bottomRegion": {"items": [
            {"id": f"b{i}", "action": a, "label": {"key": f"b{i}", "en": a, "ar": a}, "icon": "theme:x"}
            for i, a in enumerate(["open-user", "open-files", "open-settings", "power"])
        ]},
    }
    base.update(kw)
    return base


def _override(**kw):
    base = {"schemaVersion": "gateos.menu-overrides.v1", "environment": "everyday", "baseRevision": 1}
    base.update(kw)
    return base


def test_load_menu_accepts_v1_and_v1_1(tmp_path):
    for version in KNOWN_VERSIONS:
        p = tmp_path / "menu.json"
        p.write_text(json.dumps(_menu(schemaVersion=version)), encoding="utf-8")
        assert load_menu(p)["schemaVersion"] == version


def test_load_menu_rejects_unknown_version(tmp_path):
    p = tmp_path / "menu.json"
    p.write_text(json.dumps(_menu(schemaVersion="gateos.menu.v9")), encoding="utf-8")
    with pytest.raises(ValueError, match="schemaVersion"):
        load_menu(p)


def test_load_menus_dir_maps_env_ids(tmp_path):
    for env, dirname in [("everyday", "everyday"), ("dev", "development")]:
        d = tmp_path / dirname
        d.mkdir()
        (d / "menu.json").write_text(json.dumps(_menu(environment=env)), encoding="utf-8")
    menus = load_menus_dir(tmp_path, {"dev": "development"})
    assert set(menus) == {"everyday", "dev"}


def test_load_menus_dir_rejects_dir_env_mismatch(tmp_path):
    d = tmp_path / "wrong"
    d.mkdir()
    (d / "menu.json").write_text(json.dumps(_menu(environment="everyday")), encoding="utf-8")
    with pytest.raises(ValueError, match="does not match"):
        load_menus_dir(tmp_path)


def test_override_hidden_tile_is_removed():
    out = apply_overrides(_menu(), _override(groups={"g1": {"hidden": ["t2"]}}))
    ids = [t["id"] for t in out["groups"][0]["tiles"]]
    assert ids == ["t1"]


def test_override_hidden_inside_folder_children():
    menu = _menu()
    menu["groups"][0]["tiles"][0]["kind"] = "folder"
    menu["groups"][0]["tiles"][0]["children"] = [
        {"id": "c1", "kind": "app", "size": "small",
         "label": {"key": "c1", "en": "C1", "ar": "C1"},
         "desktopId": "c.desktop", "provenance": "open-source", "distribution": "bundled"},
        {"id": "c2", "kind": "app", "size": "small",
         "label": {"key": "c2", "en": "C2", "ar": "C2"},
         "desktopId": "d.desktop", "provenance": "open-source", "distribution": "bundled"}]
    out = apply_overrides(menu, _override(groups={"g1": {"hidden": ["c1"]}}))
    children = out["groups"][0]["tiles"][0]["children"]
    assert [c["id"] for c in children] == ["c2"]


def test_override_hiding_last_folder_child_drops_folder():
    menu = _menu()
    menu["groups"][0]["tiles"][0]["kind"] = "folder"
    menu["groups"][0]["tiles"][0]["children"] = [
        {"id": "c1", "kind": "app", "size": "small",
         "label": {"key": "c1", "en": "C1", "ar": "C1"},
         "desktopId": "c.desktop", "provenance": "open-source", "distribution": "bundled"}]
    out = apply_overrides(menu, _override(groups={"g1": {"hidden": ["c1"]}}))
    # t1 folder emptied -> dropped; only t2 remains.
    assert [t["id"] for t in out["groups"][0]["tiles"]] == ["t2"]


def test_override_rename_and_resize_tile():
    out = apply_overrides(_menu(), _override(groups={"g1": {"tiles": {"t1": {"size": "large", "label": "Renamed"}}}}))
    tile = out["groups"][0]["tiles"][0]
    assert tile["size"] == "large"
    assert tile["label"]["en"] == "Renamed"
    assert tile["label"]["ar"] == "Renamed"


def test_override_group_rename_and_collapse():
    out = apply_overrides(_menu(), _override(groups={"g1": {"title": "My Group", "collapsed": True}}))
    group = out["groups"][0]
    assert group["title"]["en"] == "My Group"
    assert group["_collapsed"] is True


def test_override_tile_order():
    out = apply_overrides(_menu(), _override(groups={"g1": {"tileOrder": ["t2", "t1"]}}))
    assert [t["id"] for t in out["groups"][0]["tiles"]] == ["t2", "t1"]


def test_override_added_tile_appended():
    new_tile = {"id": "t3", "kind": "app", "size": "small",
                "label": {"key": "t3", "en": "T3", "ar": "T3"},
                "desktopId": "c.desktop", "provenance": "open-source", "distribution": "bundled"}
    out = apply_overrides(_menu(), _override(groups={"g1": {"added": [new_tile]}}))
    ids = [t["id"] for t in out["groups"][0]["tiles"]]
    assert ids == ["t1", "t2", "t3"]
    assert out["groups"][0]["tiles"][2].get("_added") is True


def test_override_group_order():
    menu = _menu()
    menu["groups"].append({"id": "g2", "title": {"key": "g2", "en": "G2", "ar": "G2"},
                           "source": "static", "tiles": []})
    out = apply_overrides(menu, _override(groupOrder=["g2", "g1"]))
    assert [g["id"] for g in out["groups"]] == ["g2", "g1"]


def test_override_sidebar_order():
    out = apply_overrides(_menu(), _override(sidebarOrder=["gaming", "everyday"]))
    ids = [e["id"] for e in out["sidebar"]["entries"]]
    assert ids[:2] == ["gaming", "everyday"]
    assert set(ids) == set(ENVS)


def test_override_theme_overrides():
    menu = _menu()
    menu["theme"]["density"] = "regular"
    menu["theme"]["tileStyle"] = "flat"
    out = apply_overrides(menu, _override(themeOverrides={"density": "compact", "tileStyle": "elevated"}))
    assert out["theme"]["density"] == "compact"
    assert out["theme"]["tileStyle"] == "elevated"


def test_apply_overrides_does_not_mutate_shipped():
    menu = _menu()
    apply_overrides(menu, _override(groups={"g1": {"hidden": ["t2"]}}))
    assert "_hidden" not in menu["groups"][0]["tiles"][1]


def test_apply_overrides_none_is_identity():
    menu = _menu()
    assert apply_overrides(menu, None) is menu
    assert apply_overrides(menu, {}) is menu


def test_load_with_overrides_merges_file(tmp_path):
    mpath = tmp_path / "menu.json"
    mpath.write_text(json.dumps(_menu()), encoding="utf-8")
    opath = tmp_path / "user.json"
    opath.write_text(json.dumps(_override(groups={"g1": {"hidden": ["t2"]}})), encoding="utf-8")
    loaded = load_with_overrides(mpath, overrides_path=opath)
    assert [t["id"] for t in loaded["groups"][0]["tiles"]] == ["t1"]
    assert loaded["_baseRevision"] == 1


def test_load_with_overrides_missing_file_is_shipped(tmp_path):
    mpath = tmp_path / "menu.json"
    mpath.write_text(json.dumps(_menu()), encoding="utf-8")
    loaded = load_with_overrides(mpath, overrides_path=tmp_path / "missing.json")
    assert "_overridesApplied" not in loaded


def test_v1_1_blocks_round_trip():
    menu = _menu(
        schemaVersion=SCHEMA_VERSION_V1_1,
        header={"enter": {"label": {"key": "enter.gaming", "en": "Enter Gaming", "ar": "ادخل"}},
                "estimate": {"ramGb": [4, 8], "gpu": "recommended"}},
        views=["pinned", "all-apps", "widgets"],
        sections=[{"id": "hero", "type": "hero", "provider": "games.lastPlayed"}],
        controlStrip=[{"id": "perf", "type": "segmented",
                       "label": {"key": "c", "en": "Perf", "ar": "أ"},
                       "options": ["balanced", "performance"], "action": "profile.apply"}],
        pinnedToTaskbar=["t1"],
        userOverrides="~/.local/share/gateos/menu/everyday.user.json",
    )
    out = apply_overrides(menu, None)
    assert out["header"]["estimate"]["ramGb"] == [4, 8]
    assert out["sections"][0]["type"] == "hero"
    assert out["controlStrip"][0]["action"] == "profile.apply"
