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
import "L10n.js" as L10n
import "Icons.js" as Icons

// Renders menu.json `sections` for the all-apps/widgets views and the
// `controlStrip`. Every data-driven area has loading/empty/error states;
// provider-bound content shows its placeholder until a provider runtime
// exists (see gateos_manager.menu.providers).
Item {
    id: view

    property var sections: []
    property var controlStrip: []
    property var providers: []
    property var menuData
    property var theme
    property var providerRuntime: null
    property string localeName: "en_US"
    property url iconBase

    signal itemActivated(var item)
    signal controlTriggered(string controlId, var value)

    function tr(t) { return L10n.text(t, localeName) }
    function providerFor(id) {
        var list = providers || []
        for (var i = 0; i < list.length; ++i)
            if (list[i].id === id)
                return list[i]
        return null
    }
    // A provider counts as live when the menu declares it builtin/external
    // AND enabled. When the API annotates declarations with `runtime`, a
    // provider whose last fetch failed is not live (stale cache still is).
    function providerLive(id) {
        var p = providerFor(id)
        if (p === null || p.enabled !== true)
            return false
        if (p.status !== "builtin" && p.status !== "external")
            return false
        if (p.runtime && p.runtime.state === "error")
            return false
        return true
    }
    // True once the provider produced an ok/stale result — the placeholder
    // badge hides only then, not merely because the provider is enabled.
    function providerHasData(id) {
        if (!providerRuntime)
            return false
        var r = providerRuntime.resultFor(id)
        return !!(r && (r.state === "ok" || r.state === "stale"))
    }
    // Items for a section: provider payload wins when it carries an `items`
    // array (top-level or under <providerId>); otherwise the menu's static
    // placeholder items render. Provider items are normalised to the same
    // {id,label,sub,icon,action,desktopId} shape section cells already use.
    function sectionItems(sd) {
        var staticItems = (sd && sd.items) ? sd.items : []
        if (!sd || !sd.provider || !providerRuntime)
            return staticItems
        var r = providerRuntime.resultFor(sd.provider)
        if (!r || (r.state !== "ok" && r.state !== "stale") || !r.data)
            return staticItems
        var data = r.data
        var list = null
        if (data && Array.isArray(data.items))
            list = data.items
        else if (data && data[sd.provider] && Array.isArray(data[sd.provider].items))
            list = data[sd.provider].items
        if (list === null)
            return staticItems
        var out = []
        for (var i = 0; i < list.length; ++i) {
            var it = list[i]
            if (!it || typeof it !== "object")
                continue
            var label = it.label !== undefined ? it.label : (it.title !== undefined ? it.title : it.name)
            var sub = it.sub !== undefined ? it.sub : (it.detail !== undefined ? it.detail : it.artist)
            out.push({
                id: it.id || String(label || i),
                kind: it.kind || "app",
                label: (label && typeof label === "object") ? label : {en: String(label || ""), ar: String(label || "")},
                sub: (sub && typeof sub === "object") ? sub : (sub ? {en: String(sub), ar: String(sub)} : undefined),
                icon: it.icon,
                action: it.action,
                desktopId: it.desktopId,
                _provider: true
            })
        }
        return out
    }

    Flickable {
        anchors.fill: parent
        clip: true
        contentWidth: width
        contentHeight: column.implicitHeight + 16
        boundsBehavior: Flickable.StopAtBounds

        ColumnLayout {
            id: column
            x: 8
            width: view.width - 16
            spacing: 16

            // ---- control strip (quick controls specific to this env) ----
            Rectangle {
                visible: view.controlStrip.length > 0
                Layout.fillWidth: true
                implicitHeight: stripRow.implicitHeight + 12
                radius: 12
                color: Qt.rgba(0, 0, 0, 0.04)
                border.color: view.theme.line
                border.width: 1

                RowLayout {
                    id: stripRow
                    anchors.fill: parent
                    anchors.margins: 6
                    spacing: 8

                    Repeater {
                        model: view.controlStrip

                        Rectangle {
                            id: ctrl
                            required property var modelData
                            readonly property bool supported: {
                                if (!modelData.requires)
                                    return true
                                var p = view.providerFor(modelData.requires)
                                return p !== null && p.enabled === true &&
                                       (p.status === "builtin" || p.status === "external")
                            }
                            visible: supported
                            implicitWidth: ctrlRow.implicitWidth + 16
                            implicitHeight: 36
                            radius: 8
                            color: "transparent"
                            border.color: view.theme.line
                            border.width: 1

                            Row {
                                id: ctrlRow
                                anchors.centerIn: parent
                                spacing: 6
                                Text {
                                    text: view.tr(ctrl.modelData.label)
                                    color: view.theme.onSurface
                                    font.pixelSize: 12
                                    anchors.verticalCenter: parent.verticalCenter
                                }
                                // Toggle/segmented render as a simple chip for now;
                                // the real control backend binds via controlTriggered.
                                Rectangle {
                                    width: 28; height: 16; radius: 8
                                    color: view.theme.accent
                                    anchors.verticalCenter: parent.verticalCenter
                                }
                            }
                            MouseArea {
                                anchors.fill: parent
                                enabled: ctrl.supported
                                cursorShape: Qt.PointingHandCursor
                                onClicked: view.controlTriggered(ctrl.modelData.id, ctrl.modelData.action || "")
                            }
                        }
                    }
                }
            }

            Repeater {
                model: view.sections

                // Each section type gets a compact renderer; provider-bound
                // sections show a placeholder card until the runtime exists.
                Loader {
                    required property var modelData
                    width: column.width
                    height: item ? item.implicitHeight : 0
                    sourceComponent: sectionDelegate
                    property var sectionData: modelData
                }
            }

            // Empty state when the menu has no sections for this view.
            Label {
                visible: view.sections.length === 0
                Layout.fillWidth: true
                text: ""
                color: view.theme.onSurface
                opacity: 0.6
            }
        }
    }

    Component {
        id: sectionDelegate

        Item {
            id: sec
            height: implicitHeight
            property var sectionData: parent ? parent.sectionData : ({})
            readonly property string stype: sectionData ? sectionData.type : ""
            readonly property bool live: sectionData && sectionData.provider ? view.providerHasData(sectionData.provider) : false

            // Body height plus the title row (~26 px + spacing) when the section has a title.
            // Cells are 84 px high inside 10 px margins, so widgetRow needs 104 and appGrid
            // rows 94 px each; the old values clipped cells through the frame (CI art43).
            readonly property int titleH: sectionData && sectionData.title ? 30 : 0
            implicitHeight: titleH + bodyHeight
            readonly property int bodyHeight: {
                if (stype === "hero") return 180
                if (stype === "statStrip") return 56
                if (stype === "widgetRow") return 108
                if (stype === "searchBar") return 44
                if (stype === "appGrid") return Math.max(1, Math.ceil(view.sectionItems(sectionData).length / 6)) * 94 + 20
                return 140   // posterRow / mediaRow / tileGroup default
            }

            ColumnLayout {
                anchors.fill: parent
                spacing: 6

                RowLayout {
                    Layout.fillWidth: true
                    visible: sec.sectionData && sec.sectionData.title
                    Label {
                        Layout.fillWidth: true
                        elide: Text.ElideRight
                        text: view.tr(sec.sectionData.title)
                        color: view.theme.onSurface
                        font.bold: true
                        font.pixelSize: 15
                    }
                    Label {
                        visible: !!(sec.sectionData && sec.sectionData.seeAll)
                        text: sec.sectionData && sec.sectionData.seeAll
                              ? view.tr(sec.sectionData.seeAll) + " ›" : ""
                        color: view.theme.accentStrong
                        font.pixelSize: 12
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    radius: 12
                    color: "transparent"
                    border.color: view.theme.line
                    border.width: 1

                    // Provider placeholder badge while the bound provider has
                    // no ok/stale result yet (loading, unconfigured, error).
                    Rectangle {
                        visible: !!(sec.sectionData && sec.sectionData.provider
                                    && !view.providerHasData(sec.sectionData.provider))
                        anchors.top: parent.top
                        anchors.right: parent.right
                        anchors.margins: 6
                        width: phRow.implicitWidth + 10
                        height: 20
                        radius: 10
                        color: Qt.rgba(0, 0, 0, 0.08)
                        Row {
                            id: phRow
                            anchors.centerIn: parent
                            spacing: 4
                            Text { text: "◌"; color: view.theme.onSurface; opacity: 0.6; font.pixelSize: 10 }
                            Text {
                                text: sec.sectionData && sec.sectionData.provider
                                      ? sec.sectionData.provider : ""
                                color: view.theme.onSurface
                                opacity: 0.6
                                font.pixelSize: 10
                            }
                        }
                    }

                    Label {
                        anchors.centerIn: parent
                        visible: view.sectionItems(sec.sectionData).length === 0
                        text: sec.sectionData && sec.sectionData.placeholder
                              ? view.tr(sec.sectionData.placeholder)
                              : (sec.sectionData && sec.sectionData.emptyState
                                 ? view.tr(sec.sectionData.emptyState) : "")
                        color: view.theme.onSurface
                        opacity: 0.55
                        wrapMode: Text.WordWrap
                        width: parent.width - 32
                        horizontalAlignment: Text.AlignHCenter
                    }

                    // Horizontal poster/item row for row-like sections.
                    Flickable {
                        anchors.fill: parent
                        anchors.margins: 8
                        visible: sec.stype === "posterRow" || sec.stype === "mediaRow" || sec.stype === "hero" || sec.stype === "tileGroup"
                        clip: true
                        contentWidth: row.implicitWidth
                        contentHeight: height
                        boundsBehavior: Flickable.StopAtBounds

                        Row {
                            id: row
                            height: parent.height
                            spacing: 10

                            Repeater {
                                model: view.sectionItems(sec.sectionData)
                                Rectangle {
                                    id: card
                                    required property var modelData
                                    width: sec.stype === "hero" ? 220 : 140
                                    height: parent.height
                                    radius: 10
                                    color: Qt.rgba(0, 0, 0, 0.05)
                                    border.color: view.theme.line
                                    border.width: 1

                                    Column {
                                        anchors.centerIn: parent
                                        spacing: 4
                                        width: parent.width - 12
                                        Text {
                                            width: parent.width
                                            text: view.tr(card.modelData.label)
                                            color: view.theme.onSurface
                                            font.pixelSize: 12
                                            wrapMode: Text.WordWrap
                                            horizontalAlignment: Text.AlignHCenter
                                        }
                                        Text {
                                            width: parent.width
                                            visible: !!card.modelData.sub
                                            text: card.modelData.sub ? view.tr(card.modelData.sub) : ""
                                            color: view.theme.onSurface
                                            opacity: 0.6
                                            font.pixelSize: 10
                                            wrapMode: Text.WordWrap
                                            horizontalAlignment: Text.AlignHCenter
                                        }
                                    }
                                    MouseArea {
                                        anchors.fill: parent
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: view.itemActivated(card.modelData)
                                    }
                                }
                            }
                        }
                    }

                    // Grid for appGrid / widgetRow sections.
                    Grid {
                        anchors.fill: parent
                        anchors.margins: 10
                        visible: sec.stype === "appGrid" || sec.stype === "widgetRow" || sec.stype === "statStrip"
                        columns: sec.stype === "statStrip" ? Math.max(1, view.sectionItems(sec.sectionData).length) : 6
                        spacing: 10

                        Repeater {
                            model: view.sectionItems(sec.sectionData)
                            Rectangle {
                                id: cell
                                required property var modelData
                                width: sec.stype === "statStrip" ? (view.width - 60) / Math.max(1, (sec.sectionData.items || []).length) - 10 : 76
                                height: sec.stype === "statStrip" ? 36 : 84
                                radius: 12
                                color: Qt.rgba(0, 0, 0, 0.05)
                                border.color: view.theme.line
                                border.width: 1

                                Column {
                                    anchors.centerIn: parent
                                    spacing: 2
                                    // Explicit width: a Column with no width gave its Text children width 0,
                                    // so cells rendered as empty rounded rectangles.
                                    width: cell.width - 8
                                    Text {
                                        width: parent.width
                                        text: view.tr(cell.modelData.label)
                                        color: view.theme.onSurface
                                        font.pixelSize: 11
                                        wrapMode: Text.WordWrap
                                        horizontalAlignment: Text.AlignHCenter
                                        elide: Text.ElideRight
                                    }
                                }
                                MouseArea {
                                    anchors.fill: parent
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: view.itemActivated(cell.modelData)
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
