import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Controls.impl 2.15
import QtQuick.Layouts 1.15

// EnterButton — the single entry point to a real environment switch.
// Mirrors gateos_manager.menu.enter.EnterButton (the canonical state machine,
// unit-tested in tests/test_menu_enter.py). States:
//   not_installed | idle | confirming | switching | active | failed | unavailable
// The component is dumb: the host computes `state` and `detail`, and reacts to
// pressed()/retry()/details() signals.
Rectangle {
    id: btn

    property string state: "idle"
    property string label: ""
    property string detail: ""
    property bool busy: false
    property var theme

    signal pressed()
    signal retry()
    signal details()

    readonly property bool enabled_: state === "idle" || state === "not_installed" || state === "failed"
    implicitWidth: Math.max(implicitContentWidth + 24, 140)
    implicitHeight: 44   // >= 48dp touch target scaled by density
    radius: 8
    color: {
        if (state === "active") return Qt.darker(theme.accent, 1.2)
        if (!enabled_) return Qt.rgba(0, 0, 0, 0.12)
        if (state === "failed") return theme.accentStrong
        return theme.accentStrong
    }
    border.width: state === "unavailable" ? 1 : 0
    border.color: theme.line

    contentItem: RowLayout {
        spacing: 8
        BusyIndicator {
            visible: btn.busy || btn.state === "switching" || btn.state === "confirming"
            running: visible
            implicitWidth: 20; implicitHeight: 20
            palette.windowText: btn.theme.onAccent
        }
        Label {
            Layout.fillWidth: true
            text: btn.label
            color: btn.theme.onAccent
            font.bold: true
            horizontalAlignment: Text.AlignHCenter
            elide: Text.ElideRight
        }
    }

    MouseArea {
        anchors.fill: parent
        enabled: btn.enabled_ && !btn.busy
        cursorShape: enabled ? Qt.PointingHandCursor : Qt.ForbiddenCursor
        onClicked: {
            if (btn.state === "failed")
                btn.retry()
            else
                btn.pressed()
        }
    }

    // Details affordance for failed/unavailable states.
    Rectangle {
        visible: btn.state === "failed" || btn.state === "unavailable"
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        width: 28; height: 28; radius: 14
        color: "transparent"
        border.color: btn.theme.onAccent
        border.width: 1
        Text {
            anchors.centerIn: parent
            text: "i"
            color: btn.theme.onAccent
            font.bold: true
        }
        MouseArea {
            anchors.fill: parent
            onClicked: btn.details()
        }
    }

    Accessible.role: Accessible.Button
    Accessible.name: btn.label
    Accessible.description: btn.state + (btn.detail !== "" ? " — " + btn.detail : "")
}
