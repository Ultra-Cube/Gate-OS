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
import "L10n.js" as L10n
import "Icons.js" as Icons

// Seven-icon, browse-only sidebar. Clicking an entry emits environmentSelected and nothing else.
// The hamburger widens the bar so the names show. Mirroring is inherited from GateMenu, so the bar
// sits on the right edge under RTL.
Rectangle {
    id: bar

    property var entries: []
    property string browsedEnv: ""
    property string activeEnv: ""
    property bool expanded: false
    property var theme
    property string localeName: "en_US"
    property url iconBase

    signal toggleExpanded()
    signal environmentSelected(string envId)

    implicitWidth: expanded ? 240 : 72
    color: theme.surface
    Behavior on implicitWidth { NumberAnimation { duration: 120 } }

    // Divider on the inline-end edge. Anchors mirror with LayoutMirroring.
    Rectangle {
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        anchors.right: parent.right
        width: 1
        color: bar.theme.line
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 8
        spacing: 4

        Button {
            id: hamburger
            Layout.fillWidth: true
            flat: true
            icon.source: Icons.source("gateos:menu", bar.iconBase)
            icon.color: bar.theme.onSurface
            display: AbstractButton.IconOnly
            Accessible.name: "Menu"
            onClicked: bar.toggleExpanded()
        }

        Repeater {
            model: bar.entries

            Button {
                id: entry
                required property var modelData
                readonly property bool browsed: modelData.id === bar.browsedEnv
                readonly property bool active: modelData.id === bar.activeEnv

                Layout.fillWidth: true
                flat: true
                checkable: false
                text: bar.expanded ? L10n.text(modelData.label, bar.localeName) : ""
                icon.source: Icons.source(modelData.icon, bar.iconBase)
                icon.color: browsed ? bar.theme.accentStrong : bar.theme.onSurface
                display: bar.expanded ? AbstractButton.TextBesideIcon : AbstractButton.IconOnly
                Accessible.name: L10n.text(modelData.label, bar.localeName)
                ToolTip.visible: hovered && !bar.expanded
                ToolTip.text: L10n.text(modelData.label, bar.localeName)
                onClicked: bar.environmentSelected(modelData.id)

                contentItem: IconLabel {
                    spacing: 8
                    mirrored: entry.mirrored
                    display: entry.display
                    icon: entry.icon
                    text: entry.text
                    font: entry.font
                    color: bar.theme.onSurface
                    alignment: bar.expanded ? Qt.AlignLeft | Qt.AlignVCenter : Qt.AlignCenter
                }
                background: Rectangle {
                    radius: 6
                    color: entry.browsed ? Qt.rgba(0, 0, 0, 0.08) : "transparent"
                    border.width: entry.visualFocus ? 2 : 0
                    border.color: bar.theme.accentStrong
                }

                // Marks the environment that is really running.
                Rectangle {
                    visible: entry.active
                    width: 8
                    height: 8
                    radius: 4
                    color: bar.theme.accent
                    anchors.top: parent.top
                    anchors.right: parent.right
                    anchors.margins: 4
                }
            }
        }

        Item { Layout.fillHeight: true }
    }
}
