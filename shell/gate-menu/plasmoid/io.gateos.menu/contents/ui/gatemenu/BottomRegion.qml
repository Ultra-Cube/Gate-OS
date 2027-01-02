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
import QtQml 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "L10n.js" as L10n
import "Icons.js" as Icons

// Fixed bottom region: user, files, settings, power (plus back-to-desktop).
// It is part of every environment's menu and is not editable by overrides.
Rectangle {
    id: region

    property var items: []
    property bool showLabels: true
    property var theme
    property string localeName: "en_US"
    property url iconBase

    signal actionTriggered(string action)
    signal powerTriggered(string action)
    // Update badge (N8-05): dot plus text, shown only while the Control API reports one.
    property bool updateBadge: false
    property string updateText: ""
    signal updateClicked()

    implicitHeight: 56
    color: theme.surface

    Rectangle {
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        height: 1
        color: region.theme.line
    }

    RowLayout {
        anchors.fill: parent
        anchors.margins: 8
        spacing: 8

        Repeater {
            model: region.items

            Button {
                id: item
                required property var modelData
                flat: true
                text: L10n.text(modelData.label, region.localeName)
                icon.source: Icons.source(modelData.icon, region.iconBase)
                icon.color: region.theme.onSurface
                display: region.showLabels ? AbstractButton.TextBesideIcon : AbstractButton.IconOnly
                Accessible.name: text
                onClicked: {
                    if (modelData.action === "power")
                        powerMenu.popup()
                    else
                        region.actionTriggered(modelData.action)
                }

                Menu {
                    id: powerMenu
                    // A plain Repeater does not populate a Menu; Instantiator + insertItem does.
                    Instantiator {
                        model: item.modelData.submenu ? item.modelData.submenu : []
                        delegate: MenuItem {
                            required property string modelData
                            text: L10n.chromeText(modelData, region.localeName)
                            onTriggered: region.powerTriggered(modelData)
                        }
                        onObjectAdded: function (index, object) { powerMenu.insertItem(index, object) }
                        onObjectRemoved: function (index, object) { powerMenu.removeItem(object) }
                    }
                }
            }
        }

        Item { Layout.fillWidth: true }
        Button {
            id: updateButton
            visible: region.updateBadge
            flat: true
            text: region.updateText
            Accessible.name: region.updateText
            onClicked: region.updateClicked()
            contentItem: RowLayout {
                spacing: 6
                Rectangle {
                    Layout.preferredWidth: 8
                    Layout.preferredHeight: 8
                    radius: 4
                    color: region.theme.accent
                }
                Label {
                    text: updateButton.text
                    color: region.theme.onSurface
                }
            }
        }
    }
}
