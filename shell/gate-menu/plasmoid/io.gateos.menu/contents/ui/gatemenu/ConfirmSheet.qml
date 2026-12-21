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

// Modal confirmation / progress sheet used before any environment switch or destructive power
// action. While `busy` it shows progress and hides the buttons.
Item {
    id: sheet

    property string title
    property string body
    property string confirmText
    property string cancelText
    property bool busy: false
    property var theme

    signal accepted()
    signal rejected()

    // Swallow input behind the sheet.
    MouseArea {
        anchors.fill: parent
        onClicked: if (!sheet.busy) sheet.rejected()
    }

    Rectangle {
        anchors.fill: parent
        color: "#17202a"
        opacity: 0.45
    }

    Rectangle {
        anchors.centerIn: parent
        width: Math.min(parent.width - 48, 420)
        height: column.implicitHeight + 32
        radius: 8
        color: sheet.theme.surface
        border.color: sheet.theme.line

        MouseArea { anchors.fill: parent }   // clicks inside the card do not dismiss

        ColumnLayout {
            id: column
            anchors.fill: parent
            anchors.margins: 16
            spacing: 12

            Label {
                Layout.fillWidth: true
                text: sheet.title
                color: sheet.theme.onSurface
                font.bold: true
                font.pixelSize: 18
                wrapMode: Text.WordWrap
                Accessible.role: Accessible.Heading
            }
            Label {
                Layout.fillWidth: true
                visible: text !== ""
                text: sheet.body
                color: sheet.theme.onSurface
                wrapMode: Text.WordWrap
            }
            ProgressBar {
                Layout.fillWidth: true
                visible: sheet.busy
                indeterminate: true
            }
            RowLayout {
                Layout.fillWidth: true
                visible: !sheet.busy
                spacing: 8
                Item { Layout.fillWidth: true }
                Button {
                    text: sheet.cancelText
                    Accessible.name: sheet.cancelText
                    onClicked: sheet.rejected()
                }
                Button {
                    id: ok
                    text: sheet.confirmText
                    Accessible.name: sheet.confirmText
                    onClicked: sheet.accepted()
                    palette.buttonText: sheet.theme.onAccent
                    contentItem: IconLabel {
                        text: ok.text
                        font: ok.font
                        color: sheet.theme.onAccent
                    }
                    background: Rectangle {
                        radius: 6
                        color: sheet.theme.accentStrong
                        border.width: ok.visualFocus ? 2 : 0
                        border.color: sheet.theme.onSurface
                    }
                }
            }
        }
    }
}
