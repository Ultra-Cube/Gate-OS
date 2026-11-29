// Plasma shim for the Gate Menu. Everything that is not Plasma-specific lives in ./gatemenu
// (no org.kde.* imports there). To move to another host, replace only this file.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import "gatemenu"

PlasmoidItem {
    id: root

    // TODO: read the active environment from the Control API (GET /environments, switch events).
    property string activeEnv: "everyday"

    // Popup is the default surface. Full-screen mode is a separate surface; see README (unverified).
    preferredRepresentation: compactRepresentation
    switchWidth: Infinity
    switchHeight: Infinity

    toolTipMainText: "Gate Menu"
    toolTipSubText: root.activeEnv

    compactRepresentation: MouseArea {
        implicitWidth: 32
        implicitHeight: 32
        acceptedButtons: Qt.LeftButton
        onClicked: root.expanded = !root.expanded

        Image {
            anchors.fill: parent
            anchors.margins: 4
            source: Qt.resolvedUrl("../icons/menu.svg")
            fillMode: Image.PreserveAspectFit
        }
    }

    fullRepresentation: GateMenu {
        mode: "popup"
        implicitWidth: 720
        implicitHeight: 720
        activeEnv: root.activeEnv
        onCloseRequested: root.expanded = false
        onLaunchRequested: function (desktopId) {
            // TODO: launch through the launch service (GM-15), never via a command string.
            console.log("gate-menu: launch", desktopId)
            root.expanded = false
        }
        onActionRequested: function (action, target) {
            console.log("gate-menu: action", action, target)
        }
        onSwitchCompleted: function (envId) {
            root.activeEnv = envId
        }
    }
}
