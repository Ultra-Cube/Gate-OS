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

// EditMode action sheet: lists the mutations available for one tile or one
// group. Actions are plain {id, label, enabled} objects supplied by the
// caller; the sheet only reports which id was picked. While `busy` the list
// is replaced by a progress indicator (used while a preview/save is in
// flight so a second mutation cannot race the first).
Item {
    id: sheet

    property string title
    property var actions: []
    property bool busy: false
    property string dismissText: "✕"
    property var theme
    // Text-entry mode: when promptText is non-empty the action list is
    // replaced by a single-line field pre-filled with promptInitial; Enter
    // or the confirm button emits textSubmitted.
    property string promptText: ""
    property string promptInitial: ""
    property string confirmText: "✓"

    signal actionTriggered(string actionId)
    signal textSubmitted(string text)
    signal dismissed()

    // Swallow input behind the sheet.
    MouseArea {
        anchors.fill: parent
        onClicked: if (!sheet.busy) sheet.dismissed()
    }

    Rectangle {
        anchors.fill: parent
        color: "#17202a"
        opacity: 0.45
    }

    Rectangle {
        anchors.centerIn: parent
        width: Math.min(parent.width - 48, 400)
        height: Math.min(column.implicitHeight + 32, parent.height - 48)
        radius: 8
        color: sheet.theme.surface
        border.color: sheet.theme.line

        MouseArea { anchors.fill: parent }   // clicks inside the card do not dismiss

        ColumnLayout {
            id: column
            anchors.fill: parent
            anchors.margins: 16
            spacing: 8

            Label {
                Layout.fillWidth: true
                text: sheet.title
                color: sheet.theme.onSurface
                font.bold: true
                font.pixelSize: 18
                wrapMode: Text.WordWrap
                Accessible.role: Accessible.Heading
            }

            ProgressBar {
                Layout.fillWidth: true
                visible: sheet.busy
                indeterminate: true
            }

            // -- text prompt mode ------------------------------------------------
            Label {
                Layout.fillWidth: true
                visible: sheet.promptText !== "" && !sheet.busy
                text: sheet.promptText
                color: sheet.theme.onSurface
                font.pixelSize: 14
                wrapMode: Text.WordWrap
            }

            TextField {
                id: promptField
                Layout.fillWidth: true
                visible: sheet.promptText !== "" && !sheet.busy
                text: sheet.promptInitial
                color: sheet.theme.onSurface
                placeholderTextColor: sheet.theme.onSurface
                opacity: 0.6
                selectByMouse: true
                Accessible.name: sheet.promptText
                onVisibleChanged: if (visible) { selectAll(); forceActiveFocus() }
                Keys.onPressed: function (event) {
                    if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
                        sheet.textSubmitted(text)
                        event.accepted = true
                    }
                }
            }

            RowLayout {
                Layout.fillWidth: true
                visible: sheet.promptText !== "" && !sheet.busy
                Item { Layout.fillWidth: true }
                Button {
                    text: sheet.confirmText
                    Accessible.name: sheet.confirmText
                    onClicked: sheet.textSubmitted(promptField.text)
                }
            }

            Flickable {
                Layout.fillWidth: true
                Layout.fillHeight: true
                visible: !sheet.busy && sheet.promptText === ""
                contentHeight: actionCol.implicitHeight
                clip: true

                ColumnLayout {
                    id: actionCol
                    width: parent.width
                    spacing: 6

                    Repeater {
                        model: sheet.actions
                        Button {
                            required property var modelData
                            Layout.fillWidth: true
                            text: modelData.label
                            enabled: modelData.enabled !== false
                            opacity: enabled ? 1.0 : 0.45
                            Accessible.name: text
                            onClicked: sheet.actionTriggered(modelData.id)
                        }
                    }
                }
            }

            Button {
                Layout.alignment: Qt.AlignRight
                visible: !sheet.busy
                text: sheet.dismissText
                Accessible.name: sheet.dismissText
                onClicked: sheet.dismissed()
            }
        }
    }
}
