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

// One tile: app, folder, live (placeholder only) or action. Appearance comes from the theme in
// menu.json. Nothing here executes tile data: apps are identified by desktopId only.
//
// Icons use the standard Controls icon properties, so theme: and app: references resolve through
// the Qt icon theme and gateos: references load the vendored SVG. Tinting and theme lookup are
// unverified without a Qt/Plasma host (see shell/gate-menu/README.md).
Button {
    id: root

    property var tile
    property int unit: 88
    property int gap: 8
    property int maxWidth: 100000
    property bool rowMode: false
    property var theme
    property string localeName: "en_US"
    property url iconBase
    // Optional ProviderRuntime; live tiles resolve tile.binding against the
    // last fetch result and fall back to their placeholder.
    property var providerRuntime: null
    // EditMode: tiles become edit targets — accent border + pencil badge,
    // activation is routed to the edit sheet by the host instead of launching.
    property bool editMode: false
    // Optional per-environment squircle plate (assets/icons/squircle/<env>.svg,
    // staged to /usr/share/gateos/icons/squircle/). Rendered behind the icon;
    // a missing file simply shows no plate.
    property url squircleSource: ""
    property bool holdHandled: false

    signal activated(var tile)
    signal longPressed(var tile)

    // Grid units per size name (schemas/menu.schema.json tileSize).
    readonly property var units: ({
        small: [1, 1], medium: [2, 2], wide: [4, 2], large: [4, 4], hero: [6, 4], folder: [2, 2]
    })
    readonly property var span: units[tile.size] || [1, 1]
    readonly property bool isLive: tile.kind === "live"
    readonly property bool isFolder: tile.kind === "folder"
    readonly property bool proprietary: tile.kind === "app" && tile.provenance === "proprietary"
    readonly property string label: L10n.text(tile.label, localeName)
    readonly property int iconSize: rowMode ? 24 : Math.min(48, Math.max(24, unit / 2))
    readonly property var liveResult: isLive && providerRuntime ? providerRuntime.resultFor(tile.providerId) : null
    readonly property bool liveOk: liveResult !== null &&
        (liveResult.state === "ok" || liveResult.state === "stale")
    readonly property string liveValue: liveOk ? providerRuntime.resolve(tile.providerId, tile.binding) : ""
    // Consent-gated provider: the only interactive live state — tapping it
    // grants opt-in, then the provider fetches normally.
    readonly property bool liveNeedsConsent: isLive && providerRuntime !== null &&
        providerRuntime.needsConsent(tile.providerId)

    width: rowMode ? maxWidth : Math.min(maxWidth, span[0] * unit + (span[0] - 1) * gap)
    height: rowMode ? 48 : span[1] * unit + (span[1] - 1) * gap
    flat: true
    hoverEnabled: true

    // Live tiles render provider data when available, else their placeholder.
    // They stay non-interactive except while consent is missing: that state
    // is the one activation a provider is allowed to have.
    enabled: !isLive || liveNeedsConsent
    text: isLive ? label + "\n" + (liveNeedsConsent
                 ? L10n.chromeText("providerConsent", localeName)
                 : (liveValue !== "" ? liveValue : L10n.text(tile.placeholder, localeName)))
                 : (isFolder ? label + " (" + tile.children.length + ")" : label)
    display: rowMode ? AbstractButton.TextBesideIcon : AbstractButton.TextUnderIcon
    icon.source: Icons.source(tile.icon, iconBase)
    icon.name: Icons.themeName(tile.icon, tile.desktopId)
    icon.color: Icons.isMask(tile.icon) ? theme.onSurface : "transparent"
    icon.width: iconSize
    icon.height: iconSize

    Accessible.name: label
    ToolTip.visible: hovered && proprietary
    ToolTip.text: L10n.chromeText("proprietary", localeName)

    onClicked: {
        if (holdHandled) {
            holdHandled = false
            return
        }
        if (liveNeedsConsent)
            providerRuntime.grantConsent(tile.providerId)
        else
            activated(tile)
    }
    onPressed: holdHandled = false
    onCanceled: holdHandled = false
    onPressAndHold: {
        holdHandled = true
        longPressed(tile)
    }

    // The default content item draws icon + text and reads these palette roles.
    palette.buttonText: theme.onSurface

    // In the org.kde.desktop style a Button's label and icon are painted by its default
    // background. Overriding background (for the rounded tile/sidebar look) therefore removed
    // them: CI screenshot 47108350946 showed empty tiles and an empty sidebar.
    //
    // The content item is laid out by one GridLayout so the squircle plate, the icon and the
    // label can never overlap: the icon sits INSIDE the plate box (one icon item, drawn over the
    // plate) and the label is its own row. Earlier builds drew the plate in the background at a
    // guessed offset, which stacked two images on large tiles and put the label over the plate
    // on tiles whose icon did not resolve (CI art43 env-01/02/03). When the icon cannot be
    // resolved (no gateos: file, theme name not installed) a letter glyph is drawn on the plate
    // instead of leaving an empty squircle.
    contentItem: Item {
        id: body
        readonly property bool hasPlate: !root.rowMode && root.squircleSource !== ""
        readonly property int plateSize: Math.round(Math.min(56, Math.max(root.iconSize, root.unit * 0.6)))
        readonly property int boxSize: root.rowMode ? root.iconSize : (hasPlate ? plateSize : root.iconSize)
        readonly property bool iconReady: tileIcon.status === Image.Ready
        implicitWidth: layout.implicitWidth
        implicitHeight: layout.implicitHeight
        opacity: root.enabled ? 1.0 : 0.6

        GridLayout {
            id: layout
            anchors.centerIn: parent
            width: Math.min(implicitWidth, body.width - 8)
            columns: root.rowMode ? 2 : 1
            columnSpacing: 8
            rowSpacing: 4

            Item {
                id: iconBox
                Layout.alignment: Qt.AlignHCenter | Qt.AlignVCenter
                Layout.preferredWidth: body.boxSize
                Layout.preferredHeight: body.boxSize

                Image {
                    id: plate
                    anchors.fill: parent
                    visible: body.hasPlate && status === Image.Ready
                    source: body.hasPlate ? root.squircleSource : ""
                    fillMode: Image.PreserveAspectFit
                    asynchronous: true
                }
                // Fallback chip: shown only while the icon is unresolved.
                Rectangle {
                    anchors.fill: parent
                    visible: !body.iconReady && !plate.visible
                    radius: width * 0.25
                    color: root.theme.line
                }
                Text {
                    anchors.centerIn: parent
                    visible: !body.iconReady
                    text: root.label.length > 0 ? root.label.charAt(0).toUpperCase() : "?"
                    color: root.theme.onSurface
                    font.bold: true
                    font.pixelSize: Math.round(body.boxSize * 0.42)
                }
                // The single icon item for the tile (theme:/app: via icon.name, gateos: via
                // icon.source). It is inset inside the plate box, never stacked below it.
                IconImage {
                    id: tileIcon
                    anchors.centerIn: parent
                    width: root.iconSize
                    height: root.iconSize
                    name: root.icon.name
                    source: root.icon.source
                    color: root.icon.color
                    sourceSize: Qt.size(root.iconSize, root.iconSize)
                }
            }

            Label {
                id: tileLabel
                Layout.fillWidth: true
                Layout.alignment: root.rowMode ? (Qt.AlignLeft | Qt.AlignVCenter) : Qt.AlignHCenter
                text: root.text
                font: root.font
                color: root.theme.onSurface
                elide: Text.ElideRight
                wrapMode: Text.Wrap
                maximumLineCount: root.span[1] > 1 && !root.rowMode ? 3 : 1
                horizontalAlignment: root.rowMode ? Text.AlignLeft : Text.AlignHCenter
            }
        }
    }
    background: Rectangle {
        radius: 8
        color: root.hovered ? Qt.rgba(0, 0, 0, 0.06) : "transparent"
        border.width: root.visualFocus || root.editMode ? 2 : 1
        border.color: root.editMode ? root.theme.accentStrong
                                    : (root.visualFocus ? root.theme.accentStrong : root.theme.line)
    }
    // EditMode badge (top-right corner in LTR; LayoutMirroring flips it).
    Rectangle {
        visible: root.editMode
        width: 20
        height: 20
        radius: 10
        anchors.top: parent.top
        anchors.right: parent.right
        anchors.margins: 4
        color: root.theme.accentStrong
        Text {
            anchors.centerIn: parent
            text: "✎"
            color: root.theme.onAccent
            font.pixelSize: 11
        }
    }
}
