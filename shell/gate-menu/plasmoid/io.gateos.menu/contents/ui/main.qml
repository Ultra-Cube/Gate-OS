// Plasma shim for the Gate Menu, written for Plasma 5.27 / Qt 5.15 (Ubuntu 24.04 noble).
// Everything that is not Plasma-specific lives in ./gatemenu (no org.kde.* imports there).
// To move to another host (or Plasma 6, which uses a PlasmoidItem root and unversioned imports), replace only this file.
import QtQuick 2.15
import QtQuick.Layouts 1.15
import org.kde.plasma.plasmoid 2.0
import "gatemenu"

Item {
    id: root

    // TODO: read the active environment from the Control API (GET /environments, switch events).
    property string activeEnv: "everyday"

    // Popup is the default surface. Full-screen mode is a separate surface; see README (unverified).
    Plasmoid.preferredRepresentation: Plasmoid.compactRepresentation
    Plasmoid.toolTipMainText: "Gate Menu"
    Plasmoid.toolTipSubText: root.activeEnv

    Plasmoid.compactRepresentation: Component {
        MouseArea {
            implicitWidth: 32
            implicitHeight: 32
            acceptedButtons: Qt.LeftButton
            onClicked: plasmoid.expanded = !plasmoid.expanded
            Image {
                anchors.fill: parent
                anchors.margins: 4
                source: Qt.resolvedUrl("../icons/menu.svg")
                fillMode: Image.PreserveAspectFit
            }
        }
    }

    Plasmoid.fullRepresentation: Component {
        GateMenu {
            mode: "popup"
            implicitWidth: 720
            implicitHeight: 720
            Layout.minimumWidth: 720
            Layout.minimumHeight: 720
            activeEnv: root.activeEnv
            onCloseRequested: plasmoid.expanded = false
            onLaunchRequested: function (desktopId) {
                // TODO: launch through the launch service (GM-15), never via a command string.
                console.log("gate-menu: launch", desktopId)
                plasmoid.expanded = false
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