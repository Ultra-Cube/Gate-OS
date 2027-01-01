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
import "L10n.js" as L10n

// One tile group. `presentation` selects the arrangement:
//   grid / wall -> wrapped grid, list -> one tile per row, shelf -> horizontally scrolling row.
// Groups whose source is recents or frequent have no tiles in menu.json; this skeleton shows their
// emptyState text until the recents service exists.
Column {
    id: view

    property var group
    property var menuData
    property var theme
    property string localeName: "en_US"
    property url iconBase
    property var providerRuntime: null
    property bool rtl: false
    property bool hideTitle: false
    // EditMode: tiles show edit badges and taps route to the edit sheet; the
    // group title gains a small edit button for group-level actions.
    property bool editMode: false
    // Per-environment squircle plate forwarded to each MenuTile.
    property url squircleSource: ""

    signal tileActivated(var tile)
    signal tileLongPressed(var tile)
    signal groupEditRequested(var group)

    readonly property int unit: menuData && menuData.layout && menuData.layout.gridUnitPx ? menuData.layout.gridUnitPx : 88
    readonly property int gap: menuData && menuData.layout && menuData.layout.gapPx !== undefined ? menuData.layout.gapPx : 8
    readonly property string presentation: group && group.presentation ? group.presentation : "grid"
    readonly property var tiles: group && group.tiles ? group.tiles : []
    // User overrides may collapse a group (menu model sets _collapsed).
    readonly property bool collapsed: group && group._collapsed === true

    spacing: 8

    Row {
        visible: !view.hideTitle
        spacing: 6

        Label {
            text: L10n.text(view.group.title, view.localeName)
            color: view.theme.onSurface
            font.bold: true
            font.pixelSize: 16
            // Heading level for screen readers.
            Accessible.role: Accessible.Heading
        }

        // Group-level edit affordance (collapse/reorder) — EditMode only.
        Rectangle {
            visible: view.editMode
            width: 20
            height: 20
            radius: 10
            color: view.theme.line
            Text {
                anchors.centerIn: parent
                text: "✎"
                color: view.theme.onSurface
                font.pixelSize: 10
            }
            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: view.groupEditRequested(view.group)
            }
        }
    }

    Label {
        visible: !view.collapsed && view.tiles.length === 0
        text: view.group.emptyState ? L10n.text(view.group.emptyState, view.localeName) : ""
        color: view.theme.onSurface
        opacity: 0.7
    }

    Loader {
        width: view.width
        visible: !view.collapsed && view.tiles.length > 0
        sourceComponent: view.presentation === "shelf" ? shelf : flow
    }

    Component {
        id: flow
        Flow {
            id: flowBox
            width: view.width
            spacing: view.gap
            // Spatial keyboard navigation. The Flow is row-major; `cols`
            // approximates the visual column count from tile width. In RTL the
            // visual left/right targets swap because Flow mirrors placement.
            readonly property int cols: view.presentation === "list"
                ? 1
                : Math.max(1, Math.floor(width / (view.unit * 2 + view.gap)))
            Repeater {
                model: view.tiles
                MenuTile {
                    required property var modelData
                    // Bind Repeater context explicitly; implicit `index` is
                    // not visible in every nested Qt 5.15 delegate expression.
                    required property int index
                    readonly property int cols: flowBox.cols
                    tile: modelData
                    unit: view.unit
                    gap: view.gap
                    rowMode: view.presentation === "list"
                    maxWidth: view.width
                    theme: view.theme
                    localeName: view.localeName
                    iconBase: view.iconBase
                    providerRuntime: view.providerRuntime
                    editMode: view.editMode
                    squircleSource: view.squircleSource
                    // Left/right move within the row (wrapping to the adjacent
                    // row's edge); up/down jump a whole row. Visual order is
                    // mirrored under RTL.
                    KeyNavigation.left: {
                        var leftIdx = index % cols === 0 ? index + cols - 1 : index - 1
                        var rightIdx = index % cols === cols - 1 ? index - cols + 1 : index + 1
                        var target = view.rtl ? rightIdx : leftIdx
                        return target >= 0 && target < view.tiles.length ? flowBox.children[target] : null
                    }
                    KeyNavigation.right: {
                        var leftIdx = index % cols === 0 ? index + cols - 1 : index - 1
                        var rightIdx = index % cols === cols - 1 ? index - cols + 1 : index + 1
                        var target = view.rtl ? leftIdx : rightIdx
                        return target >= 0 && target < view.tiles.length ? flowBox.children[target] : null
                    }
                    KeyNavigation.up: index - cols >= 0 ? flowBox.children[index - cols] : null
                    KeyNavigation.down: index + cols < view.tiles.length ? flowBox.children[index + cols] : null
                    KeyNavigation.tab: index + 1 < view.tiles.length ? flowBox.children[index + 1] : null
                    onActivated: function (t) { view.tileActivated(t) }
                    onLongPressed: function (t) { view.tileLongPressed(t) }
                }
            }
        }
    }

    Component {
        id: shelf
        Flickable {
            width: view.width
            height: shelfRow.implicitHeight
            contentWidth: shelfRow.implicitWidth
            contentHeight: shelfRow.implicitHeight
            clip: true
            flickableDirection: Flickable.HorizontalFlick
            Row {
                id: shelfRow
                spacing: view.gap
                Repeater {
                    model: view.tiles
                    MenuTile {
                        required property var modelData
                        required property int index
                        tile: modelData
                        unit: view.unit
                        gap: view.gap
                        maxWidth: 100000
                        theme: view.theme
                        localeName: view.localeName
                        iconBase: view.iconBase
                        providerRuntime: view.providerRuntime
                        editMode: view.editMode
                        squircleSource: view.squircleSource
                        // Horizontal shelf: arrows walk the row; RTL mirrors.
                        KeyNavigation.left: {
                            var t = view.rtl ? index + 1 : index - 1
                            return t >= 0 && t < view.tiles.length ? shelfRow.children[t] : null
                        }
                        KeyNavigation.right: {
                            var t = view.rtl ? index - 1 : index + 1
                            return t >= 0 && t < view.tiles.length ? shelfRow.children[t] : null
                        }
                        KeyNavigation.tab: index + 1 < view.tiles.length ? shelfRow.children[index + 1] : null
                        onActivated: function (t) { view.tileActivated(t) }
                        onLongPressed: function (t) { view.tileLongPressed(t) }
                    }
                }
            }
        }
    }
}
