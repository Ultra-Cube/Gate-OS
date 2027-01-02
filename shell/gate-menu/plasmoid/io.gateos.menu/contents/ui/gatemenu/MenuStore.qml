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

// Loads menu.json files. Parsing a file never starts a process, container or service,
// which is what makes browsing free. Full schema validation belongs to the loader
// service (GM-05); this store only checks the two fields it relies on.
QtObject {
    id: store

    // Directory that holds <dir>/menu.json for every environment.
    property url root: "file:///usr/share/gateos/menus/"
    // Environment id -> directory, where they differ (manifest spec.menu.ref is authoritative).
    property var dirFor: ({"dev": "development"})
    // Parsed menus by environment id. Reassigned (never mutated) so bindings update.
    property var menus: ({})
    // Optional ControlApiClient. When its baseUrl is set the store prefers
    // GET /menu/{env} (which applies user overrides server-side) and only
    // falls back to file:// when the API is unconfigured or unreachable.
    property var apiClient: null

    signal loaded(string envId)
    signal failed(string envId, string reason)

    function _accept(envId, doc) {
        if (!doc || (doc.schemaVersion !== "gateos.menu.v1" && doc.schemaVersion !== "gateos.menu.v1.1") || doc.environment !== envId) {
            failed(envId, "unexpected menu document")
            return
        }
        var next = {}
        for (var k in menus)
            next[k] = menus[k]
        next[envId] = doc
        menus = next
        if (reloading[envId]) {
            var r = {}
            for (var rk in reloading)
                if (rk !== envId)
                    r[rk] = true
            reloading = r
        }
        loaded(envId)
    }

    // Replace an already-loaded document with a server-merged preview (EditMode
    // calls this after every draft mutation). Same validation as _accept.
    function replace(envId, doc) {
        _accept(envId, doc)
    }

    // Drop every cached document (e.g. when the control API session becomes
    // available after file:// fallback loads) so menus refetch merged.
    function clear() {
        menus = ({})
    }

    // Drop a cached document so the next load() refetches it (edit cancel).
    function invalidate(envId) {
        if (menus[envId] === undefined)
            return
        var next = {}
        for (var k in menus)
            if (k !== envId)
                next[k] = menus[k]
        menus = next
    }

    // Environments being refetched while their previous document stays on screen.
    property var reloading: ({})
    // Refetch without dropping the cached document: clear() made `current` null for the
    // round trip, so a menu opened right after the API session arrived showed only the header
    // (CI art43 02-menu-everyday.png). The stale document is replaced when the new one lands,
    // and kept if the refetch fails.
    function reload(envId) {
        var next = {}
        for (var k in reloading)
            next[k] = true
        next[envId] = true
        reloading = next
        if (apiClient && apiClient.baseUrl !== "")
            apiClient.fetchMenu(envId)
        else
            _loadFromFile(envId)
    }
    function load(envId) {
        if (menus[envId] !== undefined) {
            loaded(envId)
            return
        }
        if (apiClient && apiClient.baseUrl !== "") {
            apiClient.fetchMenu(envId)
            return
        }
        _loadFromFile(envId)
    }

    function _loadFromFile(envId) {
        var dir = dirFor[envId] || envId
        var base = root.toString()
        if (base.charAt(base.length - 1) !== "/")
            base += "/"
        var xhr = new XMLHttpRequest()
        xhr.onreadystatechange = function () {
            if (xhr.readyState !== XMLHttpRequest.DONE)
                return
            // file:// requests report status 0 on success. Qt also needs
            // QML_XHR_ALLOW_FILE_READ=1 to allow them (see README).
            if (xhr.status !== 0 && xhr.status !== 200) {
                failed(envId, "http " + xhr.status)
                return
            }
            var doc
            try {
                doc = JSON.parse(xhr.responseText)
            } catch (e) {
                failed(envId, "invalid json")
                return
            }
            _accept(envId, doc)
        }
        xhr.open("GET", base + dir + "/menu.json")
        xhr.send()
    }

    Component.onCompleted: {
        if (apiClient) {
            apiClient.menuReceived.connect(function (envId, doc) {
                if (envId === "" || (menus[envId] !== undefined && !reloading[envId]))
                    return
                _accept(envId, doc)
            })
            apiClient.requestFailed.connect(function (path, reason) {
                // API unreachable: retry once through the file:// fallback.
                // Only bare /menu/{env} fetches fall back; enter-state and
                // providers failures must not trigger a menu reload.
                var parts = path.split("/")
                if (parts.length === 3 && parts[1] === "menu") {
                    var envId = decodeURIComponent(parts[2])
                    if (menus[envId] === undefined || reloading[envId])
                        _loadFromFile(envId)
                }
            })
        }
    }
}
