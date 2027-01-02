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
import QtQuick.Layouts 1.15

// Segmented Pinned | All apps | Widgets switch. The active view is persisted
// per environment by the host (user overrides).
Rectangle {
    id: sw

    property var views: ["pinned"]
    property string currentView: "pinned"
    property var theme
    property string localeName: "en_US"

    signal viewSelected(string view)

    // Without an implicit width the switch had width 0 inside the header RowLayout, so its
    // segments were drawn outside it, over the Edit button and past the right edge (CI art43).
    implicitWidth: segments.implicitWidth + 6
    implicitHeight: 36
    Layout.minimumWidth: implicitWidth
    radius: 18
    color: Qt.rgba(0, 0, 0, 0.06)
    border.color: sw.theme.line
    border.width: 1

    Row {
        id: segments
        anchors.fill: parent
        anchors.margins: 3
        spacing: 2

        Repeater {
            model: sw.views

            Rectangle {
                id: seg
                required property var modelData
                readonly property bool active: modelData === sw.currentView
                width: Math.max(44, label.implicitWidth + 20)
                height: parent.height
                radius: 15
                color: active ? sw.theme.accentStrong : "transparent"

                Label {
                    id: label
                    anchors.centerIn: parent
                    text: modelData === "pinned" ? "▦" : modelData === "all-apps" ? "⊞" : "◫"
                    color: seg.active ? sw.theme.onAccent : sw.theme.onSurface
                    font.pixelSize: 13
                    Accessible.name: modelData
                }
                MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor
                    onClicked: sw.viewSelected(modelData)
                }
            }
        }
    }
}
