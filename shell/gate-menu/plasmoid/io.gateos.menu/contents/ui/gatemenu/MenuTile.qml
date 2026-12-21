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
    // them: CI screenshot 47108350946 showed empty tiles and an empty sidebar. IconLabel is the
    // content item Qt's own styles use, so the text and icon are drawn regardless of style.
    contentItem: IconLabel {
        spacing: 6
        mirrored: root.mirrored
        display: root.display
        icon: root.icon
        text: root.text
        font: root.font
        color: root.theme.onSurface
        opacity: root.enabled ? 1.0 : 0.6
    }
    background: Item {
        Rectangle {
            anchors.fill: parent
            radius: 8
            color: root.hovered ? Qt.rgba(0, 0, 0, 0.06) : "transparent"
            border.width: root.visualFocus || root.editMode ? 2 : 1
            border.color: root.editMode ? root.theme.accentStrong
                                        : (root.visualFocus ? root.theme.accentStrong : root.theme.line)
        }
        // Squircle icon plate, centered on the icon area (grid mode only).
        Image {
            visible: !root.rowMode && root.squircleSource !== "" && status === Image.Ready
            source: root.squircleSource
            width: Math.min(56, root.unit * 0.7)
            height: width
            anchors.centerIn: parent
            // IconLabel stacks icon-over-label, so the glyph sits above the
            // tile's vertical center; nudge the plate up to meet it.
            anchors.verticalCenterOffset: -parent.height * 0.16
            fillMode: Image.PreserveAspectFit
            asynchronous: true
        }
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
