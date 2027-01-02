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
"""Static checks for the Gate Menu visual polish fixes (CI art43 screenshots)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "shell/gate-menu/plasmoid/io.gateos.menu/contents/ui/gatemenu"


def _src(name: str) -> str:
    return (UI / name).read_text(encoding="utf-8")


def test_tile_has_single_icon_item_with_fallback() -> None:
    src = _src("MenuTile.qml")
    assert src.count("IconImage {") == 1
    # The squircle plate lives in the content item, not in a guessed-offset background image.
    background = src[src.index("background:"):]
    background = background[: background.index("// EditMode badge")]
    assert "Image {" not in background
    assert "verticalCenterOffset" not in src
    # Fallback glyph while the icon is unresolved.
    assert "tileIcon.status === Image.Ready" in src
    assert "visible: !body.iconReady" in src
    # Icon box is laid out in a layout above the label, so they cannot overlap.
    assert "GridLayout {" in src
    assert "elide: Text.ElideRight" in src
    assert "import QtQuick.Layouts 1.15" in src


def test_bottom_region_text_follows_theme() -> None:
    src = _src("BottomRegion.qml")
    assert "palette.buttonText: region.theme.onSurface" in src
    assert "contentItem: IconLabel {" in src
    assert re.search(r"color: region\.theme\.onSurface\s*\n\s*}", src)


def test_view_switch_reports_implicit_width() -> None:
    src = _src("ViewSwitch.qml")
    assert "implicitWidth: segments.implicitWidth" in src
    assert "Layout.minimumWidth: implicitWidth" in src


def test_header_fits_width() -> None:
    src = _src("GateMenu.qml")
    header = src[src.index("// Header: title"):src.index("// First-frame placeholder")]
    assert "Layout.minimumWidth: 0" in header
    assert header.count("elide: Text.ElideRight") >= 3
    assert "Layout.minimumWidth: 120" in header


def test_first_frame_shows_loading_and_reload_keeps_document() -> None:
    gm = _src("GateMenu.qml")
    assert "visible: !menu.current" in gm
    assert 'menu.chrome("loading")' in gm
    assert "store.clear()" not in gm
    assert "store.reload(menu.browsedEnv)" in gm
    store = _src("MenuStore.qml")
    assert "function reload(envId)" in store
    assert "reloading" in store
    assert "loading:" in _src("L10n.js")


def test_sections_cells_have_width_and_fit() -> None:
    src = _src("SectionsView.qml")
    assert "width: cell.width - 8" in src
    assert "readonly property int titleH" in src
    assert 'if (stype === "widgetRow") return 108' in src


def test_gatemenu_stays_plasma_free() -> None:
    for qml in UI.glob("*.qml"):
        assert not re.search(r"^\s*import\s+org\.kde", qml.read_text(encoding="utf-8"), re.M), qml.name


def test_pinned_main_qml_fixes_untouched() -> None:
    main = (UI.parent / "main.qml").read_text(encoding="utf-8")
    assert 'Component.onCompleted: Plasmoid.globalShortcut = "Meta+Alt+G"' in main
    assert "width: Screen.width" in main
    assert "height: Screen.height" in main
    assert "onActivated: root.menuOpen = true" in main
    assert "menu.controlApi.launchDesktop(desktopId)" in main
