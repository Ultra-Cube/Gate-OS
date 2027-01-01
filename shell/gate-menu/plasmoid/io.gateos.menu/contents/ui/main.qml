// ╔══════════════════════════════════════════════════════════════════════════╗
// ║                                                                          ║
// ║   ██████╗  █████╗ ████████╗███████╗     ██████╗ ███████╗                 ║
// ║  ██╔════╝ ██╔══██╗╚══██╔══╝██╔════╝    ██╔═══██╗██╔════╝                 ║
// ║  ██║  ███╗███████║   ██║   █████╗      ██║   ██║███████╗                 ║
// ║  ██║   ██║██╔══██║   ██║   ██╔══╝      ██║   ██║╚════██║                 ║
// ║  ╚██████╔╝██║  ██║   ██║   ███████╗    ╚██████╔╝███████║                 ║
// ║   ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝     ╚═════╝ ╚══════╝                 ║
// ║                                                                          ║
// ║ Project   : Gate OS — Modular Operating System                           ║
// ║ Developer : Ultra Cube Tech — ucubetech.com                              ║
// ║ Team      : Ultra Zone Team — ultra-zone.ucubetech.com                   ║
// ║ GitHub Org: github.com/Ultra-Cube                                        ║
// ║ Repository: github.com/Ultra-Cube/Gate-OS                                ║
// ║ Copyright : (c) Ultra Cube Tech — All rights reserved                    ║
// ║ [UCUBETECH-COPYRIGHT]                                                    ║
// ║                                                                          ║
// ╚══════════════════════════════════════════════════════════════════════════╝

// Plasma shim for the Gate Menu, written for Plasma 5.27 / Qt 5.15 (Ubuntu 24.04 noble).
// Everything that is not Plasma-specific lives in ./gatemenu (no org.kde.* imports there).
// To move to another host (or Plasma 6, which uses a PlasmoidItem root and unversioned imports), replace only this file.
import QtQuick 2.15
import QtQuick.Window 2.15
import org.kde.plasma.plasmoid 2.0
import org.kde.plasma.core 2.0 as PlasmaCore
import "gatemenu"

Item {
    id: root

    // TODO: read the active environment from the Control API (GET /environments, switch events).
    property string activeEnv: "everyday"
    property bool menuOpen: false

    Plasmoid.preferredRepresentation: Plasmoid.compactRepresentation
    // Declare the launcher shortcut with the applet itself so Plasma registers
    // it when the QML applet loads. The one-time panel seed also sets this for
    // existing sessions, but a script-side assignment alone was not enough to
    // make the shortcut fire in the live ISO (CI run 100).
    // Declaring the shortcut as a property binding fails on Plasma 5.27 with
    // 'unsupported type QKeySequence' and the whole applet does not load (CI
    // screenshot, run 119). A script assignment converts the string correctly.
    Component.onCompleted: Plasmoid.globalShortcut = "Meta+Alt+G"
    Plasmoid.toolTipMainText: "Gate Menu"
    Plasmoid.toolTipSubText: root.activeEnv

    // Plasma's global shortcut toggles expanded. Route that activation to the
    // full-screen dialog, then collapse the otherwise-empty applet popup.
    Plasmoid.fullRepresentation: Component {
        Item {
            implicitWidth: 1
            implicitHeight: 1
        }
    }

    Connections {
        target: plasmoid
        onExpandedChanged: {
            if (plasmoid.expanded) {
                root.menuOpen = true
                plasmoid.expanded = false
            }
        }
        // The global shortcut emits activated(); handle it directly as well, so
        // the menu opens even if Plasma does not toggle "expanded" for an applet
        // whose full representation is a placeholder.
        // Open only (not toggle): Plasma may also set expanded for the same key
        // press, and a toggle here would then close what that handler opened.
        onActivated: root.menuOpen = true
    }

    Plasmoid.compactRepresentation: Component {
        MouseArea {
            id: launcherButton
            implicitWidth: 48
            implicitHeight: 48
            acceptedButtons: Qt.LeftButton
            property real gestureStartY: 0
            property bool gestureOpened: false

            onPressed: function (mouse) {
                gestureStartY = mouse.y
                gestureOpened = false
            }
            onPositionChanged: function (mouse) {
                if (pressed && !gestureOpened && gestureStartY - mouse.y >= 24) {
                    gestureOpened = true
                    root.menuOpen = true
                }
            }
            onCanceled: gestureOpened = false
            onClicked: {
                if (!gestureOpened)
                    root.menuOpen = !root.menuOpen
                gestureOpened = false
            }
            Image {
                anchors.fill: parent
                anchors.margins: 8
                source: Qt.resolvedUrl("../icons/menu.svg")
                fillMode: Image.PreserveAspectFit
            }
        }
    }

    // Use Plasma 5's full-screen dialog location for this host surface. Keep
    // Plasma-specific APIs here; GateMenu and all view logic stay in the
    // Plasma-free QML module.
    PlasmaCore.Dialog {
        id: overlay

        visualParent: root
        location: PlasmaCore.Types.FullScreen
        type: PlasmaCore.Dialog.Normal
        visibility: Window.FullScreen
        hideOnWindowDeactivate: false
        visible: root.menuOpen

        onVisibleChanged: {
            if (visible) {
                menu.forceActiveFocus()
            } else {
                root.menuOpen = false
            }
        }

        // PlasmaCore.Dialog sizes its window from mainItem, so mainItem must not
        // anchor to the dialog: that is a size loop ("Possible anchor loop
        // detected on fill", CI run 139 serial log) and the window stays empty.
        // Give the menu the screen size explicitly instead.
        GateMenu {
            id: menu
            width: Screen.width
            height: Screen.height
            mode: "fullscreen"
            activeEnv: root.activeEnv
            onCloseRequested: root.menuOpen = false
            onLaunchRequested: function (desktopId) {
                // TODO: launch through the launch service (GM-15), never via a command string.
                console.log("gate-menu: launch", desktopId)
                root.menuOpen = false
            }
            onActionRequested: function (action, target) {
                console.log("gate-menu: action", action, target)
            }
            onSwitchCompleted: function (envId) {
                root.activeEnv = envId
            }
        }
    }
}
