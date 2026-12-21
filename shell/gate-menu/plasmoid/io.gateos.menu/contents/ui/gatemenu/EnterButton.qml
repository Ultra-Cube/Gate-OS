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

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Controls.impl 2.15
import QtQuick.Layouts 1.15

// EnterButton — the single entry point to a real environment switch.
// Mirrors gateos_manager.menu.enter.EnterButton (the canonical state machine,
// unit-tested in tests/test_menu_enter.py). States:
//   not_installed | idle | confirming | switching | active | failed | unavailable
// The component is dumb: the host computes `buttonState` and `detail`, and reacts to
// pressed()/retry()/details() signals.
Rectangle {
    id: btn

    property string buttonState: "idle"
    property string label: ""
    property string detail: ""
    property bool busy: false
    property var theme

    signal pressed()
    signal retry()
    signal details()

    readonly property bool enabled_: buttonState === "idle" || buttonState === "not_installed" || buttonState === "failed"
    implicitWidth: Math.max(contentLayout.implicitWidth + 24, 140)
    implicitHeight: 48
    radius: 8
    color: {
        if (buttonState === "active") return Qt.darker(theme.accent, 1.2)
        if (!enabled_) return Qt.rgba(0, 0, 0, 0.12)
        if (buttonState === "failed") return theme.accentStrong
        return theme.accentStrong
    }
    border.width: buttonState === "unavailable" ? 1 : 0
    border.color: theme.line

    RowLayout {
        id: contentLayout
        anchors.fill: parent
        anchors.leftMargin: 12
        anchors.rightMargin: 12
        spacing: 8
        BusyIndicator {
            visible: btn.busy || btn.buttonState === "switching" || btn.buttonState === "confirming"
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
            if (btn.buttonState === "failed")
                btn.retry()
            else
                btn.pressed()
        }
    }

    // Details affordance for failed/unavailable states.
    Rectangle {
        visible: btn.buttonState === "failed" || btn.buttonState === "unavailable"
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
    Accessible.description: btn.buttonState + (btn.detail !== "" ? " — " + btn.detail : "")
}
