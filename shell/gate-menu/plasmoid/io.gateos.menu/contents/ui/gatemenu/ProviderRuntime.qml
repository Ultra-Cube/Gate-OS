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

// Holds live provider results for the menu that is currently being browsed.
// Fetching is explicit and visibility-driven: GateMenu calls sync() only when
// a menu document is on screen, and each provider is fetched at most once per
// refresh interval. Nothing polls while the menu is closed.
QtObject {
    id: rt

    property var apiClient: null      // ControlApiClient
    property string envId: ""
    // pid -> last ProviderResult wire object ({state, data, error, ...}).
    // Reassigned (never mutated) so QML bindings re-evaluate.
    property var results: ({})
    property var lastFetch: ({})

    property var _client: null

    function attach(client) {
        if (_client === client)
            return
        _client = client
        if (!client)
            return
        client.providerDataReceived.connect(function (env, pid, result) {
            if (env !== rt.envId)
                return
            var next = {}
            for (var k in rt.results)
                next[k] = rt.results[k]
            next[pid] = result
            rt.results = next
        })
    }

    function resultFor(pid) {
        return results[pid] || null
    }

    // Resolve a dotted binding ("data.items.0.value" style, per tileLive.binding)
    // against the provider payload. Returns "" when unavailable.
    function resolve(pid, binding) {
        var r = results[pid]
        if (!r || r.data === undefined || r.data === null)
            return ""
        var cur = r.data
        var parts = String(binding || "").split(".")
        for (var i = 0; i < parts.length; ++i) {
            if (cur === null || cur === undefined)
                return ""
            cur = cur[parts[i]]
        }
        if (cur === null || cur === undefined)
            return ""
        if (typeof cur === "object")
            return JSON.stringify(cur)
        return String(cur)
    }

    function refresh(pid) {
        if (!apiClient || apiClient.baseUrl === "" || envId === "")
            return
        apiClient.fetchProvider(envId, pid)
    }

    // A provider blocked only by missing opt-in consent (network/accounts/
    // location/...). The tile turns into a consent affordance in that state.
    function needsConsent(pid) {
        var r = results[pid]
        return r !== null && r !== undefined &&
            r.state === "unconfigured" && /consent/i.test(r.error || "")
    }

    // Grant consent, then re-fetch so the tile flips to ok/stale/error.
    function grantConsent(pid) {
        if (!apiClient || apiClient.baseUrl === "" || envId === "")
            return
        apiClient.setProviderConsent(envId, pid, true)
    }

    // Fetch every enabled builtin/external provider that has no fresh result.
    // `providers` is the menu document's providers array.
    function sync(providers) {
        if (!apiClient || apiClient.baseUrl === "" || envId === "")
            return
        var now = Date.now()
        var fetched = {}
        for (var k in lastFetch)
            fetched[k] = lastFetch[k]
        var list = providers || []
        for (var i = 0; i < list.length; ++i) {
            var p = list[i]
            if (!p || !p.enabled)
                continue
            if (p.status !== "builtin" && p.status !== "external")
                continue
            if (results[p.id])
                continue
            var interval = 15000   // minimum spacing between fetches per provider
            if (now - (fetched[p.id] || 0) < interval)
                continue
            fetched[p.id] = now
            refresh(p.id)
        }
        lastFetch = fetched
    }

    // Drop cached results when the browsed environment changes.
    onEnvIdChanged: {
        results = ({})
        lastFetch = ({})
    }
}
