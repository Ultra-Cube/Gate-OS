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

"""Gate Menu schemas, menu definitions, manifest links and icon references."""
from __future__ import annotations

import copy
import json
import re
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

ROOT = Path(__file__).resolve().parents[1]
MENU_SCHEMA_PATH = ROOT / "schemas" / "menu.schema.json"
OVERRIDES_SCHEMA_PATH = ROOT / "schemas" / "menu-overrides.schema.json"
MENUS_DIR = ROOT / "menus"
MANIFESTS_DIR = ROOT / "examples" / "environments"
ICONS_DIR = ROOT / "assets" / "icons"
TOKENS_PATH = ROOT / "docs" / "design" / "tokens.json"

ENV_IDS = ["everyday", "gaming", "dev", "design", "media", "security", "business"]
TEMPLATES = {
    "everyday": "calm-grid",
    "gaming": "game-grid",
    "dev": "dev-board",
    "design": "project-shelf",
    "media": "media-wall",
    "security": "terminal-screen",
    "business": "exec-board",
}
ARABIC = re.compile(r"[\u0600-\u06FF]")


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


MENU_SCHEMA = _load(MENU_SCHEMA_PATH)
OVERRIDES_SCHEMA = _load(OVERRIDES_SCHEMA_PATH)
REGISTRY = Registry().with_resources([
    (MENU_SCHEMA["$id"], Resource(MENU_SCHEMA, DRAFT202012)),
    (OVERRIDES_SCHEMA["$id"], Resource(OVERRIDES_SCHEMA, DRAFT202012)),
])
MENU_VALIDATOR = Draft202012Validator(MENU_SCHEMA, registry=REGISTRY)
OVERRIDES_VALIDATOR = Draft202012Validator(OVERRIDES_SCHEMA, registry=REGISTRY)
TOKENS = _load(TOKENS_PATH)
TOKEN_COLORS = {v.lower() for v in TOKENS["color"].values()}

MENU_FILES = sorted(MENUS_DIR.glob("*/menu.json"))
MANIFEST_FILES = sorted(MANIFESTS_DIR.glob("*.yaml"))


def _menus():
    return {_load(p)["environment"]: _load(p) for p in MENU_FILES}


def _errors(validator, doc):
    return sorted(e.message for e in validator.iter_errors(doc))


def _texts(node, path=""):
    """Yield (path, text-object) for every localizable text object."""
    if isinstance(node, dict):
        if {"key", "en", "ar"} <= node.keys():
            yield path, node
        else:
            for k, v in node.items():
                yield from _texts(v, f"{path}/{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _texts(v, f"{path}/{i}")


def _tiles(menu):
    for group in menu["groups"]:
        for tile in group.get("tiles", []):
            yield tile
            for child in tile.get("children", []):
                yield child


def _luminance(hex_color: str) -> float:
    rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast(a: str, b: str) -> float:
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


# ---------------------------------------------------------------- schemas

def test_schemas_are_valid_draft_2020_12():
    Draft202012Validator.check_schema(MENU_SCHEMA)
    Draft202012Validator.check_schema(OVERRIDES_SCHEMA)
    assert MENU_SCHEMA["$id"].endswith("/menu.v1.1.json")
    assert OVERRIDES_SCHEMA["$id"].endswith("/menu-overrides.v1.json")


def test_seven_menu_files_exist():
    assert sorted(_menus()) == sorted(ENV_IDS)


# ---------------------------------------------------------------- menu files

@pytest.mark.parametrize("path", MENU_FILES, ids=lambda p: p.parent.name)
def test_menu_validates(path):
    assert _errors(MENU_VALIDATOR, _load(path)) == []


@pytest.mark.parametrize("path", MENU_FILES, ids=lambda p: p.parent.name)
def test_menu_has_english_and_arabic_everywhere(path):
    menu = _load(path)
    found = list(_texts(menu))
    assert len(found) > 20
    for where, text in found:
        assert text["en"].strip() and not ARABIC.search(text["en"]), (where, text)
        assert ARABIC.search(text["ar"]), (where, text)


@pytest.mark.parametrize("path", MENU_FILES, ids=lambda p: p.parent.name)
def test_menu_template_matches_environment(path):
    menu = _load(path)
    assert menu["theme"]["template"] == TEMPLATES[menu["environment"]]


@pytest.mark.parametrize("path", MENU_FILES, ids=lambda p: p.parent.name)
def test_menu_colors_come_from_design_tokens_and_are_legible(path):
    theme = _load(path)["theme"]
    for key in ("accent", "accentStrong", "onAccent", "surface", "onSurface", "line"):
        if key in theme:
            assert theme[key].lower() in TOKEN_COLORS, (key, theme[key])
    assert _contrast(theme["onSurface"], theme["surface"]) >= 4.5
    assert _contrast(theme["onAccent"], theme["accentStrong"]) >= 4.5
    assert _contrast(theme["accent"], theme["surface"]) >= 3.0


@pytest.mark.parametrize("path", MENU_FILES, ids=lambda p: p.parent.name)
def test_menu_ids_are_unique_and_live_tiles_have_placeholder_providers(path):
    menu = _load(path)
    group_ids = [g["id"] for g in menu["groups"]]
    assert len(group_ids) == len(set(group_ids))
    tile_ids = [t["id"] for t in _tiles(menu)]
    assert len(tile_ids) == len(set(tile_ids))
    providers = {p["id"]: p for p in menu.get("providers", [])}
    assert len(providers) == len(menu.get("providers", []))
    for provider in providers.values():
        # placeholder providers must stay disabled; builtin/external ones may
        # be enabled once the runtime and contract tests exist.
        assert provider["status"] in ("placeholder", "builtin", "external")
        if provider["status"] == "placeholder":
            assert provider["enabled"] is False
        else:
            assert provider["enabled"] is True
    live_tiles = [t for t in _tiles(menu) if t["kind"] == "live"]
    for tile in live_tiles:
        assert tile["providerId"] in providers, tile["id"]
    # Providers may also be referenced by v1.1 sections and control-strip controls.
    section_refs = {s["provider"] for s in menu.get("sections", []) if s.get("provider")}
    control_refs = set()
    for ctrl in menu.get("controlStrip", []) or []:
        for key in ("provider", "requires"):
            if ctrl.get(key):
                control_refs.add(ctrl[key])
    used = {t["providerId"] for t in live_tiles} | section_refs | control_refs
    for provider_id in providers:
        assert provider_id in used, f"unused provider {provider_id}"


@pytest.mark.parametrize("path", MENU_FILES, ids=lambda p: p.parent.name)
def test_menu_icons_resolve_to_vendored_files(path):
    manifest = _load(ICONS_DIR / "ICONS.manifest.json")
    known = {i["id"] for i in manifest["icons"]}
    menu = _load(path)

    def icons(node):
        if isinstance(node, dict):
            for k, v in node.items():
                if k == "icon" and isinstance(v, str):
                    yield v
                else:
                    yield from icons(v)
        elif isinstance(node, list):
            for v in node:
                yield from icons(v)

    used = {i for i in icons(menu) if i.startswith("gateos:")}
    assert used, "menu should use at least the sidebar icons"
    assert used <= known, used - known


def test_icon_manifest_matches_files_and_has_no_third_party_vendoring():
    import hashlib

    manifest = _load(ICONS_DIR / "ICONS.manifest.json")
    files = {p.name for p in (ICONS_DIR / "svg").glob("*.svg")}
    assert files == {Path(i["file"]).name for i in manifest["icons"]}
    for icon in manifest["icons"]:
        data = (ICONS_DIR / icon["file"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == icon["sha256"]
        assert icon["pack"] == "gateos"
        assert not re.search(rb"<script|<image|<foreignObject|xlink:href|data:", data)
        assert b"\r" not in data
    assert all(p["thirdParty"] is False for p in manifest["packs"])
    assert all(c["status"] == "candidate-not-vendored" for c in manifest["candidates"])


def test_sidebar_is_identical_in_all_menus_and_bottom_region_is_complete():
    menus = _menus()
    reference = menus["everyday"]["sidebar"]["entries"]
    for env, menu in menus.items():
        assert menu["sidebar"]["entries"] == reference, env
        assert menu["sidebar"]["selectionBehavior"] == "browse"
        actions = {i["action"] for i in menu["bottomRegion"]["items"]}
        assert {"open-user", "open-files", "open-settings", "power"} <= actions, env
        assert "back-to-desktop" in actions, env


def test_proprietary_apps_are_marked_user_installed():
    seen = []
    for menu in _menus().values():
        for tile in _tiles(menu):
            if tile["kind"] == "app" and tile["provenance"] == "proprietary":
                seen.append(tile["id"])
                assert tile["distribution"] == "user-installed"
                assert tile["visibleWhen"]["appInstalled"] == tile["desktopId"]
    assert {"steam", "burp-suite"} <= set(seen)


def test_no_brand_icons_or_store_logos_are_referenced():
    banned = re.compile(r"apple|windows|microsoft|google|play-?store|app-?store|android", re.I)
    for env, menu in _menus().items():
        for tile in _tiles(menu):
            assert not banned.search(tile.get("icon", "")), (env, tile["id"])
            assert not banned.search(tile["id"]), (env, tile["id"])
    for icon in (ICONS_DIR / "svg").glob("*.svg"):
        assert not banned.search(icon.stem)


# ---------------------------------------------------------------- manifests

def test_every_environment_has_a_manifest_with_a_resolving_menu_ref():
    by_name = {}
    for path in MANIFEST_FILES:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        by_name[doc["metadata"]["name"]] = doc
    assert sorted(by_name) == sorted(ENV_IDS)
    menus = _menus()
    for name, doc in by_name.items():
        ref = doc["spec"]["menu"]["ref"]
        assert re.fullmatch(r"[a-z0-9-]{3,32}/menu\.json", ref), ref
        target = MENUS_DIR / ref
        assert target.is_file(), f"{name}: {ref} does not exist"
        assert _load(target)["environment"] == name
        assert menus[name]["environment"] == name


def test_manifests_still_pass_the_environment_manifest_loader():
    from gateos_manager.manifest.loader import load_manifest

    schema = ROOT / "docs" / "architecture" / "schemas" / "environment-manifest.schema.yaml"
    for path in MANIFEST_FILES:
        assert load_manifest(path, schema)["kind"] == "Environment"


# ---------------------------------------------------------------- negative cases

@pytest.fixture()
def menu():
    return copy.deepcopy(_menus()["everyday"])


def _first_tile(doc, kind):
    return next(t for t in _tiles(doc) if t["kind"] == kind)


def _mutate_nested_folder(doc):
    folder = _first_tile(doc, "folder")
    folder["children"].append({"id": "inner", "kind": "folder", "size": "folder", "label": folder["label"], "children": folder["children"][:1]})


def _drop_power(doc):
    doc["bottomRegion"]["items"] = [i for i in doc["bottomRegion"]["items"] if i["action"] != "power"]


def _drop_to_three(doc):
    doc["bottomRegion"]["items"] = doc["bottomRegion"]["items"][:3]


def _drop_files(doc):
    doc["bottomRegion"]["items"] = [i for i in doc["bottomRegion"]["items"] if i["action"] != "open-files"]


def _six_sidebar(doc):
    doc["sidebar"]["entries"].pop()


def _duplicate_sidebar(doc):
    doc["sidebar"]["entries"][6] = copy.deepcopy(doc["sidebar"]["entries"][0])


def _switch_on_select(doc):
    doc["sidebar"]["selectionBehavior"] = "switch"


def _no_confirm(doc):
    doc["sidebar"]["gotoButton"]["confirm"] = False


def _missing_arabic(doc):
    del doc["meta"]["title"]["ar"]


def _bad_key(doc):
    doc["meta"]["title"]["key"] = "Env.Everyday"


def _unknown_tile_property(doc):
    _first_tile(doc, "app")["exec"] = "rm -rf /"


def _command_line_desktop_id(doc):
    _first_tile(doc, "app")["desktopId"] = "firefox; rm -rf /"


def _proprietary_bundled(doc):
    tile = _first_tile(doc, "app")
    tile["provenance"] = "proprietary"
    tile["distribution"] = "bundled"


def _live_without_placeholder(doc):
    del _first_tile(doc, "live")["placeholder"]


def _unknown_component(doc):
    _first_tile(doc, "live")["component"] = "iframe"


def _enabled_provider(doc):
    # A placeholder provider must never be enabled (schema if/then rule).
    doc["providers"][0]["status"] = "placeholder"
    doc["providers"][0]["enabled"] = True


def _icon_path(doc):
    _first_tile(doc, "app")["icon"] = "/usr/share/icons/evil.svg"


def _bad_color(doc):
    doc["theme"]["accent"] = "red"


def _unknown_template(doc):
    doc["theme"]["template"] = "neon"


def _unknown_env(doc):
    doc["environment"] = "gamingg"


def _static_group_without_tiles(doc):
    del doc["groups"][0]["tiles"]


def _unknown_top_level(doc):
    doc["script"] = "alert(1)"


NEGATIVE = [
    _mutate_nested_folder, _drop_power, _drop_to_three, _drop_files, _six_sidebar, _duplicate_sidebar,
    _switch_on_select, _no_confirm, _missing_arabic, _bad_key, _unknown_tile_property, _command_line_desktop_id,
    _proprietary_bundled, _live_without_placeholder, _unknown_component, _enabled_provider, _icon_path,
    _bad_color, _unknown_template, _unknown_env, _static_group_without_tiles, _unknown_top_level,
]


@pytest.mark.parametrize("mutate", NEGATIVE, ids=lambda f: f.__name__.lstrip("_"))
def test_invalid_menu_is_rejected(menu, mutate):
    assert _errors(MENU_VALIDATOR, menu) == []
    mutate(menu)
    assert _errors(MENU_VALIDATOR, menu), f"{mutate.__name__} should be rejected"


@pytest.mark.parametrize("key", ["app.fileManager", "everyday.group.recentFiles", "a1.b2.cD3"])
def test_camel_case_i18n_keys_are_accepted(menu, key):
    menu["meta"]["title"]["key"] = key
    assert _errors(MENU_VALIDATOR, menu) == []


def test_extra_locale_is_optional_but_must_be_a_string(menu):
    menu["meta"]["title"]["fr"] = "Quotidien"
    assert _errors(MENU_VALIDATOR, menu) == []
    menu["meta"]["title"]["fr"] = 5
    assert _errors(MENU_VALIDATOR, menu)


@pytest.mark.parametrize("path", MENU_FILES, ids=lambda p: p.parent.name)
def test_v11_blocks_present(path):
    """Gate Shell v2: every environment declares the common-frame blocks."""
    menu = _load(path)
    assert menu["schemaVersion"] == "gateos.menu.v1.1"
    header = menu["header"]
    assert header["enter"]["label"]["en"] and header["enter"]["label"]["ar"]
    assert header["enter"]["confirm"]
    assert menu["views"]
    assert menu["search"]["enabled"] is True
    assert menu["pinnedToTaskbar"]
    assert menu["userOverrides"].startswith("~/")
    # Sections and control strip are the per-environment templates (E1-E7).
    assert menu.get("sections"), "no sections"
    assert menu.get("controlStrip"), "no controlStrip"
    for section in menu["sections"]:
        assert section["type"] in {
            "hero", "posterRow", "tileGroup", "widgetRow", "statStrip",
            "appGrid", "searchBar", "mediaRow"}
    for ctrl in menu["controlStrip"]:
        assert ctrl["type"] in {"toggle", "segmented", "slider", "menuButton", "button"}


# ---------------------------------------------------------------- overrides

VALID_OVERRIDE = {
    "schemaVersion": "gateos.menu-overrides.v1",
    "environment": "everyday",
    "baseRevision": 1,
    "groupOrder": ["essentials", "pinned"],
    "groups": {
        "pinned": {
            "tileOrder": ["mail", "browser"],
            "hidden": ["documents"],
            "collapsed": False,
            "tiles": {"browser": {"size": "large", "label": "Web"}},
            "added": [{
                "id": "notes", "kind": "app", "size": "medium",
                "label": {"key": "user.notes", "en": "Notes", "ar": "ملاحظات"},
                "desktopId": "org.kde.kate.desktop", "provenance": "open-source", "distribution": "bundled",
            }],
        }
    },
    "themeOverrides": {"density": "compact"},
}


def test_valid_override_is_accepted():
    assert _errors(OVERRIDES_VALIDATOR, VALID_OVERRIDE) == []


@pytest.mark.parametrize("mutate", [
    lambda d: d.pop("baseRevision"),
    lambda d: d.update(baseRevision=0),
    lambda d: d.update(environment="nope"),
    lambda d: d.update(bottomRegion={"items": []}),
    lambda d: d["groups"]["pinned"].update(tileOrder=["a1", "a1"]),
    lambda d: d["groups"]["pinned"]["added"][0].update(kind="folder"),
    lambda d: d["groups"]["pinned"]["added"][0].update(exec="sh"),
    lambda d: d["groups"]["pinned"]["tiles"]["browser"].update(desktopId="evil.desktop"),
    lambda d: d["themeOverrides"].update(accent="#ffffff"),
], ids=["no-base", "zero-base", "bad-env", "bottom-region", "dup-order", "folder-added", "exec-added", "retarget", "accent"])
def test_invalid_override_is_rejected(mutate):
    doc = copy.deepcopy(VALID_OVERRIDE)
    mutate(doc)
    assert _errors(OVERRIDES_VALIDATOR, doc)


def test_text_files_use_lf_only():
    paths = [MENU_SCHEMA_PATH, OVERRIDES_SCHEMA_PATH, *MENU_FILES, *MANIFEST_FILES, ICONS_DIR / "ICONS.manifest.json"]
    for path in paths:
        assert b"\r" not in path.read_bytes(), path


# ---------------------------------------------------------------- shell skeleton (static checks only)

SHELL_DIR = ROOT / "shell" / "gate-menu"
MODULE_DIR = SHELL_DIR / "plasmoid" / "io.gateos.menu" / "contents" / "ui" / "gatemenu"


def test_view_module_is_plasma_free_and_listed_in_qmldir():
    qml_files = sorted(MODULE_DIR.glob("*.qml"))
    assert qml_files
    for path in [*qml_files, *MODULE_DIR.glob("*.js")]:
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*import\s+org\.kde", text, re.M), path.name
    qmldir = (MODULE_DIR / "qmldir").read_text(encoding="utf-8")
    for path in qml_files:
        assert f"{path.stem} 0.1 {path.name}" in qmldir, path.name


def test_only_the_shim_imports_plasma():
    main = SHELL_DIR / "plasmoid" / "io.gateos.menu" / "contents" / "ui" / "main.qml"
    assert "import org.kde.plasma.plasmoid" in main.read_text(encoding="utf-8")


def test_package_metadata_is_well_formed():
    applet = _load(SHELL_DIR / "plasmoid" / "io.gateos.menu" / "metadata.json")
    assert applet["KPackageStructure"] == "Plasma/Applet"
    assert applet["KPlugin"]["Id"] == "io.gateos.menu"
    assert applet["X-Plasma-API"] == "declarativeappletscript"  # Plasma 5.27 on noble, not Plasma 6
    laf = _load(SHELL_DIR / "lookandfeel" / "io.gateos.lookandfeel" / "metadata.json")
    assert laf["KPackageStructure"] == "Plasma/LookAndFeel"
    assert laf["KPlugin"]["Id"] == "io.gateos.lookandfeel"


def test_shell_sources_use_lf_only():
    for path in SHELL_DIR.rglob("*"):
        if path.is_file():
            assert b"\r" not in path.read_bytes(), path
