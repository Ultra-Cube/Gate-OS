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

// Thin client for the existing Control API (gateos_manager/api/server.py).
// The menu never switches environments itself: it asks POST /switch/{name} and
// waits for the answer. Authentication is injected by the host shim.
QtObject {
    id: api

    // For example "http://127.0.0.1:<port>". Empty means "not configured".
    property string baseUrl: ""
    // Value for the x-token header. Supplied by the host, never stored in menu.json.
    property string token: ""
    property int timeoutMs: 20000
    // Per-user session credential written by the Plasma env script
    // (iso/config/includes.chroot/etc/xdg/plasma-workspace/env/85-gateos-api-session.sh).
    // Read over file:// — allowed because the session exports
    // QML_XHR_ALLOW_FILE_READ=1. Explicit baseUrl/token always win.
    property url sessionUrl: "file:///home/gateos/.config/gateos/session.json"

    signal sessionLoaded()

    Component.onCompleted: _loadSession()

    function _loadSession() {
        if (baseUrl !== "" || token !== "")
            return
        var xhr = new XMLHttpRequest()
        xhr.timeout = timeoutMs
        xhr.onreadystatechange = function () {
            if (xhr.readyState !== XMLHttpRequest.DONE)
                return
            // file:// reports status 0 on success (same convention as MenuStore).
            if (xhr.status !== 0 && xhr.status !== 200)
                return
            var doc
            try {
                doc = JSON.parse(xhr.responseText)
            } catch (e) {
                return
            }
            if (doc && doc.baseUrl && doc.token) {
                baseUrl = doc.baseUrl
                token = doc.token
                sessionLoaded()
            }
        }
        xhr.open("GET", sessionUrl.toString())
        xhr.send()
    }

    signal switched(string envId)
    signal switchFailed(string envId, string reason)

    // Read endpoints consumed by MenuStore / EnterButton / provider tiles.
    signal menuReceived(string envId, var doc)
    signal enterStateReceived(string envId, var state)
    signal providersReceived(string envId, var providers)
    signal providerDataReceived(string envId, string providerId, var result)
    signal installedAppsReceived(var ids)
    signal updateStatusReceived(bool badge, string version)
    signal requestFailed(string path, string reason)

    // Generic authenticated GET. onOk receives the parsed JSON body.
    function _get(path, onOk) {
        if (baseUrl === "" || token === "") {
            requestFailed(path, "control API is not configured")
            return
        }
        var xhr = new XMLHttpRequest()
        xhr.timeout = timeoutMs
        xhr.onreadystatechange = function () {
            if (xhr.readyState !== XMLHttpRequest.DONE)
                return
            if (xhr.status !== 200) {
                requestFailed(path, xhr.status === 0 ? "no response" : "http " + xhr.status)
                return
            }
            var body
            try {
                body = JSON.parse(xhr.responseText)
            } catch (e) {
                requestFailed(path, "invalid json")
                return
            }
            onOk(body)
        }
        xhr.open("GET", baseUrl + path)
        xhr.setRequestHeader("x-token", token)
        xhr.send()
    }

    function fetchMenu(envId) {
        _get("/menu/" + encodeURIComponent(envId), function (doc) {
            menuReceived(envId, doc)
        })
    }

    function fetchEnterState(envId) {
        _get("/menu/" + encodeURIComponent(envId) + "/enter-state", function (state) {
            enterStateReceived(envId, state)
        })
    }

    function fetchProviders(envId) {
        _get("/menu/" + encodeURIComponent(envId) + "/providers", function (body) {
            providersReceived(envId, body.providers || [])
        })
    }

    // Authenticated request with an optional JSON body. onOk receives the
    // parsed JSON body; failures go to requestFailed like the GET path.
    function _send(method, path, body, onOk) {
        if (baseUrl === "" || token === "") {
            requestFailed(path, "control API is not configured")
            return
        }
        var xhr = new XMLHttpRequest()
        xhr.timeout = timeoutMs
        xhr.onreadystatechange = function () {
            if (xhr.readyState !== XMLHttpRequest.DONE)
                return
            if (xhr.status !== 200) {
                requestFailed(path, xhr.status === 0 ? "no response" : "http " + xhr.status)
                return
            }
            var parsed
            try {
                parsed = JSON.parse(xhr.responseText)
            } catch (e) {
                requestFailed(path, "invalid json")
                return
            }
            onOk(parsed)
        }
        xhr.open(method, baseUrl + path)
        xhr.setRequestHeader("x-token", token)
        if (body !== undefined) {
            xhr.setRequestHeader("Content-Type", "application/json")
            xhr.send(JSON.stringify(body))
        } else {
            xhr.send()
        }
    }

    // Authenticated POST returning the parsed JSON body (no status mapping —
    // callers inspect the payload, e.g. provider refresh results).
    function _post(path, onOk) {
        _send("POST", path, undefined, onOk)
    }

    // Launch an installed application through the Control API launch service
    // (POST /menu/launch, GM-15). Only a .desktop id is sent, never a command
    // string; the server validates and resolves it again. The id is checked
    // here with the same pattern so obviously bad input never leaves QML.
    function launchDesktop(desktopId) {
        var id = String(desktopId)
        if (!/^[A-Za-z0-9][A-Za-z0-9._-]*(\.desktop)?$/.test(id)) {
            requestFailed("/menu/launch", "invalid desktop id")
            return
        }
        _send("POST", "/menu/launch", {desktop_id: id}, function (body) {
            if (!body || body.ok !== true)
                requestFailed("/menu/launch", body && body.error ? String(body.error) : "launch failed")
        })
    }

    // GET /update/status (no network on the server side). The menu reads only
    // `badge` and `notification.version`; it never starts or applies an update.
    function getUpdateStatus() {
        _get("/update/status", function (body) {
            var note = body && body.notification ? body.notification : null
            updateStatusReceived(body && body.badge === true,
                                 note && note.version ? String(note.version) : "")
        })
    }

    function fetchInstalledApps() {
        _get("/apps/installed", function (body) {
            installedAppsReceived(body.installed || [])
        })
    }

    // Explicit provider fetch — the renderer calls this only while the menu
    // is visible, honouring each provider's refresh.interval_s.
    function fetchProvider(envId, providerId) {
        _post("/menu/" + encodeURIComponent(envId) + "/providers/" +
              encodeURIComponent(providerId) + "/refresh", function (body) {
            providerDataReceived(envId, providerId, body.result || {})
        })
    }

    // Grant/revoke opt-in consent for a permissioned provider. The server
    // persists the choice and returns the fresh runtime result, which is
    // routed through the same providerDataReceived signal as a refresh.
    function setProviderConsent(envId, providerId, granted) {
        _send("POST", "/menu/" + encodeURIComponent(envId) + "/providers/" +
              encodeURIComponent(providerId) + "/consent",
              {granted: granted === true}, function (body) {
            providerDataReceived(envId, providerId, body.result || {})
        })
    }

    // ---- user overrides (EditMode) ------------------------------------------
    // The draft is a sparse gateos.menu-overrides.v1 patch. preview merges it
    // server-side without writing; save persists it. Both return the merged
    // menu document, which the caller feeds back into MenuStore.replace().

    function fetchOverrides(envId, onOk) {
        _get("/menu/" + encodeURIComponent(envId) + "/overrides", onOk)
    }

    function previewOverrides(envId, draft, onOk) {
        _send("POST", "/menu/" + encodeURIComponent(envId) + "/overrides/preview", draft, onOk)
    }

    function saveOverrides(envId, draft, onOk) {
        _send("PUT", "/menu/" + encodeURIComponent(envId) + "/overrides", draft, onOk)
    }

    function switchEnvironment(envId) {
        if (baseUrl === "" || token === "") {
            switchFailed(envId, "control API is not configured")
            return
        }
        var xhr = new XMLHttpRequest()
        xhr.timeout = timeoutMs
        xhr.onreadystatechange = function () {
            if (xhr.readyState !== XMLHttpRequest.DONE)
                return
            if (xhr.status !== 200) {
                switchFailed(envId, xhr.status === 0 ? "no response" : "http " + xhr.status)
                return
            }
            // HTTP 200 does not mean success: the body carries the orchestrator status
            // (SwitchResponse.status, for example "ok", "error" or "rolled_back").
            var status = ""
            try {
                status = JSON.parse(xhr.responseText).status
            } catch (e) {
                status = "unparseable response"
            }
            if (status === "ok" || status === "success")
                switched(envId)
            else
                switchFailed(envId, String(status))
        }
        xhr.open("POST", baseUrl + "/switch/" + encodeURIComponent(envId))
        xhr.setRequestHeader("x-token", token)
        xhr.send()
    }
}
