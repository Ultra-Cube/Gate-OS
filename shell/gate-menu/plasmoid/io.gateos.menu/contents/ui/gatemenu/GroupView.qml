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

    signal tileActivated(var tile)

    readonly property int unit: menuData && menuData.layout && menuData.layout.gridUnitPx ? menuData.layout.gridUnitPx : 88
    readonly property int gap: menuData && menuData.layout && menuData.layout.gapPx !== undefined ? menuData.layout.gapPx : 8
    readonly property string presentation: group && group.presentation ? group.presentation : "grid"
    readonly property var tiles: group && group.tiles ? group.tiles : []

    spacing: 8

    Label {
        text: L10n.text(view.group.title, view.localeName)
        color: view.theme.onSurface
        font.bold: true
        font.pixelSize: 16
        // Heading level for screen readers.
        Accessible.role: Accessible.Heading
    }

    Label {
        visible: view.tiles.length === 0
        text: view.group.emptyState ? L10n.text(view.group.emptyState, view.localeName) : ""
        color: view.theme.onSurface
        opacity: 0.7
    }

    Loader {
        width: view.width
        visible: view.tiles.length > 0
        sourceComponent: view.presentation === "shelf" ? shelf : flow
    }

    Component {
        id: flow
        Flow {
            width: view.width
            spacing: view.gap
            Repeater {
                model: view.tiles
                MenuTile {
                    required property var modelData
                    tile: modelData
                    unit: view.unit
                    gap: view.gap
                    rowMode: view.presentation === "list"
                    maxWidth: view.width
                    theme: view.theme
                    localeName: view.localeName
                    iconBase: view.iconBase
                    providerRuntime: view.providerRuntime
                    onActivated: function (t) { view.tileActivated(t) }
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
                        tile: modelData
                        unit: view.unit
                        gap: view.gap
                        maxWidth: 100000
                        theme: view.theme
                        localeName: view.localeName
                        iconBase: view.iconBase
                        providerRuntime: view.providerRuntime
                        onActivated: function (t) { view.tileActivated(t) }
                    }
                }
            }
        }
    }
}
