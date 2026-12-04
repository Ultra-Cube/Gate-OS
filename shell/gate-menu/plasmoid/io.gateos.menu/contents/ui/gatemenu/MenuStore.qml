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

    signal loaded(string envId)
    signal failed(string envId, string reason)

    function load(envId) {
        if (menus[envId] !== undefined) {
            loaded(envId)
            return
        }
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
            if (!doc || (doc.schemaVersion !== "gateos.menu.v1" && doc.schemaVersion !== "gateos.menu.v1.1") || doc.environment !== envId) {
                failed(envId, "unexpected menu document")
                return
            }
            var next = {}
            for (var k in menus)
                next[k] = menus[k]
            next[envId] = doc
            menus = next
            loaded(envId)
        }
        xhr.open("GET", base + dir + "/menu.json")
        xhr.send()
    }
}
