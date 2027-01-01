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

// Scoped search bar: searches this environment or everywhere. The host performs
// the actual lookup (apps/files/settings).
Rectangle {
    id: bar

    property string placeholder: ""
    property alias searchText: input.text
    property string searchScope: "environment"   // environment | everywhere
    property var theme
    property bool askUltraAI: false

    signal queryChanged(string text)
    signal scopeChanged(string scope)
    signal activated()

    implicitHeight: 44
    radius: 22
    color: Qt.rgba(0, 0, 0, 0.06)
    border.color: bar.theme.line
    border.width: 1

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 14
        anchors.rightMargin: 6
        spacing: 8

        Text {
            text: "⌕"
            color: bar.theme.onSurface
            opacity: 0.6
            font.pixelSize: 16
        }
        TextInput {
            id: input
            Layout.fillWidth: true
            clip: true
            color: bar.theme.onSurface
            font.pixelSize: 14
            verticalAlignment: TextInput.AlignVCenter
            selectByMouse: true
            onTextChanged: {
                bar.queryChanged(text)
            }
            onAccepted: bar.activated()
            Keys.onReturnPressed: bar.activated()
            Keys.onEnterPressed: bar.activated()
        }
        Text {
            visible: input.text === "" && !input.activeFocus
            Layout.fillWidth: true
            text: bar.placeholder
            color: bar.theme.onSurface
            opacity: 0.5
            font.pixelSize: 14
            verticalAlignment: Text.AlignVCenter
        }
        // Scope toggle: environment | everywhere
        Rectangle {
            width: 34; height: 34; radius: 17
            color: scopeToggleMa.containsMouse ? Qt.rgba(0,0,0,0.08) : "transparent"
            Text {
                anchors.centerIn: parent
                text: bar.searchScope === "environment" ? "⌂" : "◍"
                color: bar.theme.accentStrong
                font.pixelSize: 14
            }
            MouseArea {
                id: scopeToggleMa
                anchors.fill: parent
                hoverEnabled: true
                onClicked: {
                    bar.searchScope = bar.searchScope === "environment" ? "everywhere" : "environment"
                    bar.scopeChanged(bar.searchScope)
                }
            }
            ToolTip.visible: scopeToggleMa.containsMouse
            ToolTip.text: bar.searchScope === "environment" ? "Search: this environment" : "Search: everywhere"
        }
    }
}
