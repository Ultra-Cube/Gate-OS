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
    property var pending: null          // {type: "switch"|"power"|"setup", env, launch, action}
    property string failure: ""
    property bool sidebarExpanded: false
    // Host-provided environment facts for the EnterButton state machine:
    //   envId -> {installed, available, unavailable_reason, setup_supported}
    property var envFacts: ({})
    // Per-environment view preference (pinned | all-apps | widgets).
    property string currentView: "pinned"
    property var viewPrefs: ({})
    property string searchQuery: ""

    readonly property bool rtl: Qt.application.layoutDirection === Qt.RightToLeft
    // desktopIds reported installed by the control API; null = unknown (API
    // not configured) in which case visibleWhen.appInstalled is not applied.
    property var installedApps: null

    readonly property var current: _filteredMenu(store.menus[browsedEnv] !== undefined ? store.menus[browsedEnv] : null)
    readonly property var fallbackTheme: ({
        accent: "#d9583f", accentStrong: "#a9342b", onAccent: "#fffdf8",
        surface: "#fffdf8", onSurface: "#17202a", line: "#d8d0c3"
    })
    readonly property var theme: current ? current.theme : fallbackTheme
    readonly property var menuViews: current && current.views ? current.views : ["pinned"]
    readonly property bool hasSections: current && current.sections && current.sections.length > 0

    // EnterButton state — mirrors gateos_manager.menu.enter.EnterButton.
    readonly property string enterState: {
        if (phase === "switching") return "switching"
        if (phase === "confirming") return "confirming"
        if (browsedEnv === activeEnv) return "active"
        var f = envFacts[browsedEnv] || {}
        if (f.available === false) return "unavailable"
        if (f.installed === false)
            return f.setup_supported === false ? "unavailable" : "not_installed"
        if (failure !== "") return "failed"
        return "idle"
    }
    readonly property string enterDetail: {
        if (enterState === "unavailable") {
            var f = envFacts[browsedEnv] || {}
            return f.unavailable_reason || ""
        }
        if (enterState === "failed") return failure
        return ""
    }
    readonly property string enterLabel: {
        var h = current && current.header ? current.header.enter : null
        if (enterState === "not_installed" && h && h.setupLabel)
            return tr(h.setupLabel)
        if (enterState === "idle" && h && h.label)
            return tr(h.label)
        if (enterState === "active") return chrome("enterActive", envLabel(browsedEnv))
        if (enterState === "failed") return chrome("enterRetry")
        if (enterState === "unavailable") return chrome("enterUnavailable")
        if (enterState === "switching") return chrome("switching", envLabel(browsedEnv))
        return chrome("goto")
    }

    LayoutMirroring.enabled: rtl
    LayoutMirroring.childrenInherit: true
    focus: true

    function tr(textObject) { return L10n.text(textObject, localeName) }
    function chrome(name, arg) { return L10n.chromeText(name, localeName, arg) }

    // ---- visibleWhen evaluation ---------------------------------------------
    // Only appInstalled and providerAvailable are enforceable today;
    // inputDevice/online have no host signal yet and are treated as met.
    function _providerDecl(envMenu, pid) {
        var list = envMenu && envMenu.providers ? envMenu.providers : []
        for (var i = 0; i < list.length; ++i)
            if (list[i].id === pid)
                return list[i]
        return null
    }

    function _condOk(envMenu, cond) {
        if (!cond)
            return true
        if (cond.appInstalled && installedApps !== null &&
                installedApps.indexOf(cond.appInstalled) < 0)
            return false
        if (cond.providerAvailable) {
            var p = _providerDecl(envMenu, cond.providerAvailable)
            if (!p || p.enabled !== true)
                return false
        }
        return true
    }

    function _filterTileArray(envMenu, tiles) {
        var out = []
        for (var i = 0; i < tiles.length; ++i) {
            var t = tiles[i]
            if (!_condOk(envMenu, t.visibleWhen))
                continue
            if (t.kind === "folder" && t.children)
                t = Object.assign({}, t, {children: _filterTileArray(envMenu, t.children)})
            out.push(t)
        }
        return out
    }

    // Shallow-clone the menu with visibleWhen-invisible tiles removed. The
    // clone is rebuilt on every evaluation; QML bindings handle the churn.
    function _filteredMenu(m) {
        if (!m)
            return null
        var groups = []
        var srcGroups = m.groups || []
        for (var g = 0; g < srcGroups.length; ++g) {
            var grp = srcGroups[g]
            groups.push(Object.assign({}, grp, {
                tiles: grp.tiles ? _filterTileArray(m, grp.tiles) : grp.tiles
            }))
        }
        var out = Object.assign({}, m, {groups: groups})
        if (m.sections) {
            out.sections = m.sections.map(function (s) {
                if (!s.items)
                    return s
                return Object.assign({}, s, {items: _filterTileArray(m, s.items)})
            })
        }
        if (m.bottomRegion && m.bottomRegion.items) {
            out.bottomRegion = Object.assign({}, m.bottomRegion, {
                items: _filterTileArray(m, m.bottomRegion.items)
            })
        }
        return out
    }

    function envLabel(envId) {
        var entries = current ? current.sidebar.entries : []
        for (var i = 0; i < entries.length; ++i)
            if (entries[i].id === envId)
                return tr(entries[i].label)
        return envId
    }

    // ---- local search -------------------------------------------------------
    // Flatten every tile (groups + one-level folder children) for matching.
    function _flattenTiles(m) {
        var out = []
        var groups = m && m.groups ? m.groups : []
        for (var g = 0; g < groups.length; ++g) {
            var tiles = groups[g].tiles || []
            for (var i = 0; i < tiles.length; ++i) {
                var t = tiles[i]
                out.push(t)
                if (t.kind === "folder" && t.children)
                    for (var c = 0; c < t.children.length; ++c)
                        out.push(t.children[c])
            }
        }
        return out
    }

    function _tileMatches(t, q) {
        var haystacks = [t.id, t.desktopId || ""]
        var label = t.label || {}
        haystacks.push(label.en || "", label.ar || "", label.key || "")
        var blob = haystacks.join(" ").toLowerCase()
        return blob.indexOf(q) >= 0
    }

    readonly property string trimmedQuery: searchQuery ? searchQuery.trim().toLowerCase() : ""
    readonly property bool searching: trimmedQuery !== ""
    readonly property bool searchEverywhere: current && current.search &&
        current.search.scopes && current.search.scopes.indexOf("everywhere") >= 0

    function _envLabelFor(envMenu, envId) {
        var entries = envMenu && envMenu.sidebar ? envMenu.sidebar.entries : []
        for (var i = 0; i < entries.length; ++i)
            if (entries[i].id === envId)
                return tr(entries[i].label)
        return envId
    }

    // When the query is non-empty and the menu allows "everywhere", make sure
    // every environment's menu document is loaded so cross-env results exist.
    function _ensureSearchScopeMenus() {
        if (!searching || !searchEverywhere || !current)
            return
        var entries = current.sidebar && current.sidebar.entries ? current.sidebar.entries : []
        for (var i = 0; i < entries.length; ++i)
            store.load(entries[i].id)
    }
    onTrimmedQueryChanged: _ensureSearchScopeMenus()

    // Results grouped per environment (browsed env first). Cross-env tiles are
    // tagged _resultEnv so activation can route through the switch flow.
    readonly property var searchGroups: {
        if (!searching)
            return []
        var envIds = [browsedEnv]
        if (searchEverywhere && current && current.sidebar && current.sidebar.entries) {
            envIds = []
            var entries = current.sidebar.entries
            for (var i = 0; i < entries.length; ++i)
                envIds.push(entries[i].id)
            // Browsed env first for stable, expected ordering.
            envIds = [browsedEnv].concat(envIds.filter(function (e) { return e !== browsedEnv }))
        }
        var groups = []
        for (var e = 0; e < envIds.length; ++e) {
            var envId = envIds[e]
            var m = _filteredMenu(store.menus[envId] !== undefined ? store.menus[envId] : null)
            if (!m)
                continue
            var matches = []
            var tiles = _flattenTiles(m)
            for (var i = 0; i < tiles.length; ++i) {
                var t = tiles[i]
                if ((t.kind === "app" || t.kind === "live" || t.kind === "folder") && _tileMatches(t, trimmedQuery))
                    matches.push(Object.assign({}, t, {_resultEnv: envId}))
            }
            if (matches.length)
                groups.push({
                    id: "sr-" + envId,
                    title: {key: "sr." + envId, en: _envLabelFor(m, envId), ar: _envLabelFor(m, envId)},
                    presentation: "grid",
                    tiles: matches
                })
        }
        return groups
    }
    readonly property int searchResultCount: {
        var n = 0
        for (var i = 0; i < searchGroups.length; ++i)
            n += searchGroups[i].tiles.length
        return n
    }

    // Sidebar click. Browse only: no API call, no process, no unit.
    function defaultViewFor(envId) {
        var m = store.menus[envId]
        var declared = m && m.views ? m.views : ["pinned"]
        var remembered = viewPrefs[envId]
        if (remembered && declared.indexOf(remembered) >= 0)
            return remembered
        // Sections-driven views need sections; fall back to pinned when empty.
        var hasSections = m && m.sections && m.sections.length > 0
        for (var i = 0; i < declared.length; ++i) {
            var v = declared[i]
            if (v === "pinned" || hasSections)
                return v
        }
        return "pinned"
    }

    // Fold an API enter-state snapshot into envFacts so enterState/enterDetail
    // stay computed locally (single source of truth for labels).
    function applyEnterSnapshot(envId, snap) {
        if (!snap || !snap.facts)
            return
        var next = {}
        for (var k in envFacts)
            next[k] = envFacts[k]
        next[envId] = snap.facts
        envFacts = next
    }

    function selectEnvironment(envId) {
        if (phase === "confirming" || phase === "switching")
            return
        failure = ""
        browsedEnv = envId
        store.load(envId)
        api.fetchEnterState(envId)
        phase = envId === activeEnv ? "browsing" : "previewing"
        currentView = defaultViewFor(envId)
    }

    // The explicit "go to this environment" button.
    function gotoEnvironment() {
        if (phase !== "previewing")
            return
        pending = {type: "switch", env: browsedEnv, launch: ""}
        phase = "confirming"
    }

    // EnterButton press. Browse stays free; only idle/failed begin a confirm,
    // not_installed begins the on-demand setup flow, active returns to desktop.
    function onEnterPressed() {
        if (enterState === "idle" || enterState === "failed") {
            gotoEnvironment()
        } else if (enterState === "not_installed") {
            pending = {type: "setup", env: browsedEnv, launch: ""}
            phase = "confirming"
        } else if (enterState === "active") {
            actionRequested("back-to-desktop", "")
        }
    }

    function onEnterRetry() {
        failure = ""
        gotoEnvironment()
    }

    function onEnterDetails() {
        actionRequested("enter-details", browsedEnv + (enterDetail !== "" ? ":" + enterDetail : ""))
    }

    function selectView(viewId) {
        currentView = viewId
        var prefs = {}
        for (var k in viewPrefs) prefs[k] = viewPrefs[k]
        prefs[browsedEnv] = viewId
        viewPrefs = prefs
    }

    function activateTile(tile) {
        if (tile.kind === "app") {
            // Cross-environment search result: the tile belongs to another
            // env — confirm a switch that also launches the app.
            if (tile._resultEnv && tile._resultEnv !== activeEnv) {
                pending = {type: "switch", env: tile._resultEnv, launch: tile.desktopId}
                phase = "confirming"
            } else if (tile.requiresEnvironment && browsedEnv !== activeEnv) {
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

    // Section items (hero/poster/app-grid cells) activate like app tiles when
    // they carry a desktopId; everything else is a host action.
    function activateSectionItem(item) {
        if (!item)
            return
        if (item.desktopId) {
            activateTile({kind: "app", desktopId: item.desktopId,
                          requiresEnvironment: item.requiresEnvironment === true})
        } else if (item.action) {
            actionRequested(item.action, item.id || "")
        }
    }

    function controlAction(controlId, action) {
        // ControlStrip actions go through the orchestrator/launcher; the menu
        // never executes them directly.
        actionRequested("control:" + controlId, action || "")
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
        if (pending.type === "setup") {
            // On-demand bundle download is owned by the host/orchestrator.
            // Emit the request; the button returns to idle/not_installed via envFacts.
            actionRequested("env-setup", pending.env)
            pending = null
            phase = browsedEnv === activeEnv ? "browsing" : "previewing"
            return
        }
        phase = "switching"
        api.switchEnvironment(pending.env)
    }

    // ConfirmSheet body: lists what starts/pauses/stops from header.enter.confirm.
    function confirmBody() {
        if (!pending || pending.type !== "switch")
            return ""
        if (phase === "switching")
            return chrome("switching", envLabel(pending.env))
        var h = current && current.header ? current.header.enter : null
        var cf = h && h.confirm ? h.confirm : {}
        var lines = [chrome("switchBody", envLabel(pending.env))]
        function names(arr) {
            var out = []
            for (var i = 0; i < (arr || []).length; ++i)
                out.push(envLabel(arr[i]) !== arr[i] ? envLabel(arr[i]) : arr[i])
            return out.join(", ")
        }
        if (cf.starts && cf.starts.length) lines.push(chrome("confirmStarts", names(cf.starts)))
        if (cf.pauses && cf.pauses.length) lines.push(chrome("confirmPauses", names(cf.pauses)))
        if (cf.stops && cf.stops.length) lines.push(chrome("confirmStops", names(cf.stops)))
        lines.push(chrome("rollbackNote"))
        return lines.join("\n")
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
        apiClient: api
        onFailed: function (envId, reason) {
            if (envId === menu.browsedEnv)
                menu.failure = menu.chrome("loadFailed")
        }
        onLoaded: function (envId) {
            // Menu is on screen: kick off explicit provider fetches (visibility-driven,
            // never polling while closed).
            if (envId === menu.browsedEnv && menu.current)
                providerRuntime.sync(menu.current.providers || [])
        }
    }

    ProviderRuntime {
        id: providerRuntime
        apiClient: api
        envId: menu.browsedEnv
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
        onEnterStateReceived: function (envId, snap) {
            menu.applyEnterSnapshot(envId, snap)
        }
        onInstalledAppsReceived: function (ids) {
            menu.installedApps = ids
        }
        onSwitchFailed: function (envId, reason) {
            // The orchestrator rolls back on its own. Stay on the previewed menu and say so.
            menu.pending = null
            menu.phase = "previewing"
            menu.failure = menu.chrome("failed", menu.envLabel(envId))
        }
    }

    Component.onCompleted: {
        providerRuntime.attach(api)
        store.load(browsedEnv)
        api.fetchEnterState(browsedEnv)
        api.fetchInstalledApps()
        currentView = defaultViewFor(browsedEnv)
    }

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

                // Header: title, status, search scope, view switch and EnterButton.
                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: headerCol.implicitHeight + 16
                    color: "transparent"

                    ColumnLayout {
                        id: headerCol
                        anchors.fill: parent
                        anchors.margins: 8
                        spacing: 8

                        RowLayout {
                            Layout.fillWidth: true
                            spacing: 12

                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 2
                                Label {
                                    text: menu.current && menu.current.header && menu.current.header.title
                                          ? menu.tr(menu.current.header.title)
                                          : (menu.current ? menu.tr(menu.current.meta.title) : menu.browsedEnv)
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
                                    visible: menu.current && menu.current.header && menu.current.header.subtitle
                                    text: menu.current ? menu.tr(menu.current.header.subtitle) : ""
                                    color: menu.theme.onSurface
                                    opacity: 0.65
                                    font.pixelSize: 12
                                }
                                Label {
                                    visible: menu.failure !== ""
                                    text: menu.failure
                                    color: menu.theme.accentStrong
                                    wrapMode: Text.WordWrap
                                    Layout.fillWidth: true
                                }
                            }

                            // Resource estimate chip (ram/gpu) when declared.
                            Rectangle {
                                visible: menu.current && menu.current.header && menu.current.header.estimate
                                implicitWidth: estText.implicitWidth + 16
                                implicitHeight: 24
                                radius: 12
                                color: Qt.rgba(0, 0, 0, 0.06)
                                border.color: menu.theme.line
                                border.width: 1
                                Text {
                                    id: estText
                                    anchors.centerIn: parent
                                    text: {
                                        var e = menu.current.header.estimate
                                        var ram = e.ramGb ? e.ramGb[0] + "–" + e.ramGb[1] + " GB" : ""
                                        return ram + (e.gpu && e.gpu !== "none" ? " · GPU " + e.gpu : "")
                                    }
                                    color: menu.theme.onSurface
                                    opacity: 0.7
                                    font.pixelSize: 11
                                }
                            }

                            // Optional status chip (e.g. "not installed",
                            // "update available") declared in header.statusChip.
                            Rectangle {
                                visible: menu.current && menu.current.header && menu.current.header.statusChip
                                implicitWidth: chipText.implicitWidth + 16
                                implicitHeight: 24
                                radius: 12
                                color: Qt.rgba(0, 0, 0, 0.06)
                                border.color: menu.theme.accent
                                border.width: 1
                                Text {
                                    id: chipText
                                    anchors.centerIn: parent
                                    text: menu.current ? menu.tr(menu.current.header.statusChip) : ""
                                    color: menu.theme.accentStrong
                                    font.pixelSize: 11
                                }
                            }

                            EnterButton {
                                id: enterBtn
                                state: menu.enterState
                                label: menu.enterLabel
                                detail: menu.enterDetail
                                busy: menu.phase === "switching"
                                theme: menu.theme
                                onPressed: menu.onEnterPressed()
                                onRetry: menu.onEnterRetry()
                                onDetails: menu.onEnterDetails()
                            }
                        }

                        RowLayout {
                            Layout.fillWidth: true
                            spacing: 10

                            SearchBar {
                                Layout.fillWidth: true
                                placeholder: menu.chrome("searchPlaceholder")
                                query: menu.searchQuery
                                theme: menu.theme
                                askUltraAI: menu.current && menu.current.search ? menu.current.search.askUltraAI === true : false
                                onQueryChanged: function (q) { menu.searchQuery = q }
                                onActivated: function () { menu.actionRequested("menu-search", menu.searchQuery) }
                            }

                            ViewSwitch {
                                visible: menu.menuViews.length > 1
                                views: menu.menuViews
                                currentView: menu.currentView
                                theme: menu.theme
                                localeName: menu.localeName
                                onViewSelected: function (v) { menu.selectView(v) }
                            }
                        }
                    }
                }

                // Pinned view = named tile groups; other views render sections.
                Flickable {
                    id: scroller
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    clip: true
                    visible: (menu.currentView === "pinned" || !menu.hasSections) && !menu.searching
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
                                providerRuntime: providerRuntime
                                rtl: menu.rtl
                                onTileActivated: function (tile) { menu.activateTile(tile) }
                            }
                        }
                    }
                }

                SectionsView {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    visible: menu.currentView !== "pinned" && menu.hasSections && !menu.searching
                    sections: menu.current ? menu.current.sections : []
                    controlStrip: menu.current ? (menu.current.controlStrip || []) : []
                    providers: menu.current ? (menu.current.providers || []) : []
                    providerRuntime: providerRuntime
                    menuData: menu.current
                    theme: menu.theme
                    localeName: menu.localeName
                    iconBase: menu.iconBase
                    onItemActivated: function (item) { menu.activateSectionItem(item) }
                    onControlTriggered: function (id, action) { menu.controlAction(id, action) }
                }

                // Local search results: matching tiles from every group,
                // rendered through the same GroupView tile path.
                Flickable {
                    id: searchResultsView
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    clip: true
                    visible: menu.searching
                    contentWidth: width
                    contentHeight: searchColumn.implicitHeight + 16
                    boundsBehavior: Flickable.StopAtBounds

                    Column {
                        id: searchColumn
                        x: 8
                        width: searchResultsView.width - 16
                        spacing: 8

                        Label {
                            visible: menu.searchResultCount === 0
                            text: menu.chrome("searchEmpty")
                            color: menu.theme.onSurface
                            opacity: 0.6
                        }

                        Repeater {
                            model: menu.searchGroups
                            GroupView {
                                required property var modelData
                                width: searchColumn.width
                                group: modelData
                                menuData: menu.current
                                theme: menu.theme
                                localeName: menu.localeName
                                iconBase: menu.iconBase
                                providerRuntime: providerRuntime
                                rtl: menu.rtl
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
        body: menu.confirmBody()
        confirmText: menu.chrome("confirm")
        cancelText: menu.chrome("cancel")
        onAccepted: menu.confirm()
        onRejected: menu.cancel()
    }
}
