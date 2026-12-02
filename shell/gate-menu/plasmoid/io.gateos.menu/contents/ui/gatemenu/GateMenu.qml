import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "L10n.js" as L10n

// Root of the Gate Menu. Host-agnostic: it imports nothing from org.kde.*.
//
// Browse-versus-switch rule (docs/decisions/ADR-0003-gate-menu-shell.md):
//   * selecting an environment in the sidebar only changes `browsedEnv`;
//   * a switch starts only from gotoEnvironment() or from activating an app tile
//     whose requiresEnvironment is true while another environment is being browsed;
//   * both paths go through the "confirming" phase first.
Item {
    id: menu

    // ---- host-facing API ---------------------------------------------------
    property string mode: "fullscreen"                 // "fullscreen" | "popup"
    property string activeEnv: "everyday"              // environment that is really running
    property url menuRoot: "file:///usr/share/gateos/menus/"
    property url iconBase: Qt.resolvedUrl("../../icons/")
    property string localeName: Qt.locale().name
    property alias controlApi: api

    signal closeRequested()
    signal launchRequested(string desktopId)
    signal actionRequested(string action, string target)
    signal switchCompleted(string envId)

    // ---- state ---------------------------------------------------------------
    property string browsedEnv: activeEnv
    // browsing: looking at the active env. previewing: looking at another one.
    // confirming: sheet is up. switching: request in flight.
    property string phase: "browsing"
    property var pending: null          // {type: "switch"|"power", env, launch, action}
    property string failure: ""
    property bool sidebarExpanded: false

    readonly property bool rtl: Qt.application.layoutDirection === Qt.RightToLeft
    readonly property var current: store.menus[browsedEnv] !== undefined ? store.menus[browsedEnv] : null
    readonly property var fallbackTheme: ({
        accent: "#d9583f", accentStrong: "#a9342b", onAccent: "#fffdf8",
        surface: "#fffdf8", onSurface: "#17202a", line: "#d8d0c3"
    })
    readonly property var theme: current ? current.theme : fallbackTheme

    LayoutMirroring.enabled: rtl
    LayoutMirroring.childrenInherit: true
    focus: true

    function tr(textObject) { return L10n.text(textObject, localeName) }
    function chrome(name, arg) { return L10n.chromeText(name, localeName, arg) }

    function envLabel(envId) {
        var entries = current ? current.sidebar.entries : []
        for (var i = 0; i < entries.length; ++i)
            if (entries[i].id === envId)
                return tr(entries[i].label)
        return envId
    }

    // Sidebar click. Browse only: no API call, no process, no unit.
    function selectEnvironment(envId) {
        if (phase === "confirming" || phase === "switching")
            return
        failure = ""
        browsedEnv = envId
        store.load(envId)
        phase = envId === activeEnv ? "browsing" : "previewing"
    }

    // The explicit "go to this environment" button.
    function gotoEnvironment() {
        if (phase !== "previewing")
            return
        pending = {type: "switch", env: browsedEnv, launch: ""}
        phase = "confirming"
    }

    function activateTile(tile) {
        if (tile.kind === "app") {
            if (tile.requiresEnvironment && browsedEnv !== activeEnv) {
                pending = {type: "switch", env: browsedEnv, launch: tile.desktopId}
                phase = "confirming"
            } else {
                launchRequested(tile.desktopId)
            }
        } else if (tile.kind === "action") {
            actionRequested(tile.action, tile.target || "")
        }
        // folder and live tiles are not interactive in this skeleton.
    }

    function bottomAction(action) {
        if (action === "back-to-desktop")
            closeRequested()
        else
            actionRequested(action, "")
    }

    function powerAction(action) {
        if (action === "lock" || action === "suspend") {
            actionRequested(action, "")
            return
        }
        pending = {type: "power", action: action}
        phase = "confirming"
    }

    function confirm() {
        if (phase !== "confirming" || !pending)
            return
        if (pending.type === "power") {
            actionRequested(pending.action, "")
            pending = null
            phase = browsedEnv === activeEnv ? "browsing" : "previewing"
            return
        }
        phase = "switching"
        api.switchEnvironment(pending.env)
    }

    function cancel() {
        if (phase !== "confirming")
            return
        pending = null
        phase = browsedEnv === activeEnv ? "browsing" : "previewing"
    }

    Keys.onEscapePressed: {
        if (phase === "confirming")
            cancel()
        else if (phase !== "switching")
            closeRequested()
    }

    MenuStore {
        id: store
        root: menu.menuRoot
        onFailed: function (envId, reason) {
            if (envId === menu.browsedEnv)
                menu.failure = menu.chrome("loadFailed")
        }
    }

    ControlApiClient {
        id: api
        onSwitched: function (envId) {
            var launch = menu.pending ? menu.pending.launch : ""
            menu.pending = null
            menu.activeEnv = envId
            menu.phase = "browsing"
            menu.switchCompleted(envId)
            if (launch !== "")
                menu.launchRequested(launch)
        }
        onSwitchFailed: function (envId, reason) {
            // The orchestrator rolls back on its own. Stay on the previewed menu and say so.
            menu.pending = null
            menu.phase = "previewing"
            menu.failure = menu.chrome("failed", menu.envLabel(envId))
        }
    }

    Component.onCompleted: store.load(browsedEnv)

    Rectangle {
        anchors.fill: parent
        color: menu.theme.surface

        RowLayout {
            anchors.fill: parent
            spacing: 0

            EnvironmentSidebar {
                Layout.fillHeight: true
                entries: menu.current ? menu.current.sidebar.entries : []
                browsedEnv: menu.browsedEnv
                activeEnv: menu.activeEnv
                expanded: menu.sidebarExpanded
                theme: menu.theme
                localeName: menu.localeName
                iconBase: menu.iconBase
                onToggleExpanded: menu.sidebarExpanded = !menu.sidebarExpanded
                onEnvironmentSelected: function (envId) { menu.selectEnvironment(envId) }
            }

            ColumnLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                spacing: 0

                // Header: title, "still in" banner and the explicit go-to button.
                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: headerRow.implicitHeight + 16
                    color: "transparent"

                    RowLayout {
                        id: headerRow
                        anchors.fill: parent
                        anchors.margins: 8
                        spacing: 12

                        ColumnLayout {
                            Layout.fillWidth: true
                            Label {
                                text: menu.current ? menu.tr(menu.current.meta.title) : menu.browsedEnv
                                color: menu.theme.onSurface
                                font.pixelSize: 24
                                font.bold: true
                            }
                            Label {
                                visible: menu.phase === "previewing"
                                text: menu.chrome("stillIn", menu.envLabel(menu.activeEnv))
                                color: menu.theme.onSurface
                                opacity: 0.8
                            }
                            Label {
                                visible: menu.failure !== ""
                                text: menu.failure
                                color: menu.theme.accentStrong
                                wrapMode: Text.WordWrap
                                Layout.fillWidth: true
                            }
                        }

                        Button {
                            id: gotoButton
                            visible: menu.phase === "previewing" || menu.phase === "confirming"
                            enabled: menu.phase === "previewing"
                            text: menu.current ? menu.tr(menu.current.sidebar.gotoButton.label) : menu.chrome("goto")
                            onClicked: menu.gotoEnvironment()
                            contentItem: Label {
                                text: gotoButton.text
                                color: menu.theme.onAccent
                                horizontalAlignment: Text.AlignHCenter
                            }
                            background: Rectangle {
                                radius: 6
                                color: gotoButton.enabled ? menu.theme.accentStrong : menu.theme.line
                            }
                        }
                    }
                }

                Flickable {
                    id: scroller
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    clip: true
                    contentWidth: width
                    contentHeight: groupColumn.implicitHeight + 16
                    boundsBehavior: Flickable.StopAtBounds

                    Column {
                        id: groupColumn
                        x: 8
                        width: scroller.width - 16
                        spacing: 16

                        Repeater {
                            model: menu.current ? menu.current.groups : []
                            GroupView {
                                required property var modelData
                                width: groupColumn.width
                                group: modelData
                                menuData: menu.current
                                theme: menu.theme
                                localeName: menu.localeName
                                iconBase: menu.iconBase
                                onTileActivated: function (tile) { menu.activateTile(tile) }
                            }
                        }
                    }
                }

                BottomRegion {
                    Layout.fillWidth: true
                    items: menu.current ? menu.current.bottomRegion.items : []
                    showLabels: menu.current ? menu.current.bottomRegion.showLabels : true
                    theme: menu.theme
                    localeName: menu.localeName
                    iconBase: menu.iconBase
                    onActionTriggered: function (action) { menu.bottomAction(action) }
                    onPowerTriggered: function (action) { menu.powerAction(action) }
                }
            }
        }
    }

    ConfirmSheet {
        anchors.fill: parent
        visible: menu.phase === "confirming" || menu.phase === "switching"
        busy: menu.phase === "switching"
        theme: menu.theme
        title: menu.pending
               ? (menu.pending.type === "power"
                  ? menu.chrome("powerTitle", menu.chrome(menu.pending.action))
                  : menu.chrome("switchTitle", menu.envLabel(menu.pending.env)))
               : ""
        body: menu.pending && menu.pending.type === "switch"
              ? (menu.phase === "switching"
                 ? menu.chrome("switching", menu.envLabel(menu.pending.env))
                 : menu.chrome("switchBody", menu.envLabel(menu.pending.env)))
              : ""
        confirmText: menu.chrome("confirm")
        cancelText: menu.chrome("cancel")
        onAccepted: menu.confirm()
        onRejected: menu.cancel()
    }
}
