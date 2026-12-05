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
    }

    Plasmoid.compactRepresentation: Component {
        MouseArea {
            implicitWidth: 32
            implicitHeight: 32
            acceptedButtons: Qt.LeftButton
            onClicked: root.menuOpen = !root.menuOpen
            Image {
                anchors.fill: parent
                anchors.margins: 4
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

        GateMenu {
            id: menu
            anchors.fill: parent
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