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

"""Static contract checks for the Plasma 5 Gate Menu host surface."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN_QML = (
    ROOT
    / "shell/gate-menu/plasmoid/io.gateos.menu/contents/ui/main.qml"
)
ISO_PACKAGES = ROOT / "iso/config/package-lists/desktop.list.chroot"


def test_panel_button_opens_plasma_full_screen_dialog() -> None:
    source = MAIN_QML.read_text(encoding="utf-8")

    assert "import org.kde.plasma.core 2.0 as PlasmaCore" in source
    assert "onClicked: {" in source
    assert "if (!gestureOpened)" in source
    assert "root.menuOpen = !root.menuOpen" in source
    assert "gestureStartY - mouse.y >= 24" in source
    assert "Plasmoid.fullRepresentation: Component" in source
    assert "target: plasmoid" in source
    assert "onExpandedChanged:" in source
    assert "root.menuOpen = true" in source
    assert "plasmoid.expanded = false" in source
    assert "PlasmaCore.Dialog {" in source
    assert "location: PlasmaCore.Types.FullScreen" in source
    assert "visibility: Window.FullScreen" in source
    assert "visible: root.menuOpen" in source
    assert "visualParent: root" in source
    assert "implicitWidth: 720" not in source
    assert "implicitHeight: 720" not in source
    assert "qml-module-qtquick-window2" in ISO_PACKAGES.read_text(encoding="utf-8")


def test_full_screen_host_preserves_menu_focus_and_close_flow() -> None:
    source = MAIN_QML.read_text(encoding="utf-8")

    assert 'mode: "fullscreen"' in source
    assert "menu.forceActiveFocus()" in source
    assert "onCloseRequested: root.menuOpen = false" in source
    assert "root.menuOpen = false" in source
    assert "root.activeEnv = envId" in source

def test_dialog_main_item_has_explicit_size_not_anchor_fill() -> None:
    # PlasmaCore.Dialog sizes itself from mainItem; anchors.fill there is a size
    # loop and leaves an empty window (CI run 139: 'Possible anchor loop').
    source = MAIN_QML.read_text(encoding="utf-8")
    dialog = source[source.index("PlasmaCore.Dialog {"):]
    menu = dialog[dialog.index("GateMenu {"):]
    block = menu[: menu.index("mode:")]
    assert "anchors.fill" not in block
    assert "width: Screen.width" in block
    assert "height: Screen.height" in block
    assert "onActivated: root.menuOpen = true" in source
