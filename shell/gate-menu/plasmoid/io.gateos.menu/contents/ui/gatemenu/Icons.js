/*
╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║   ██████╗  █████╗ ████████╗███████╗     ██████╗ ███████╗                 ║
║  ██╔════╝ ██╔══██╗╚══██╔══╝██╔════╝    ██╔═══██╗██╔════╝                 ║
║  ██║  ███╗███████║   ██║   █████╗      ██║   ██║███████╗                 ║
║  ██║   ██║██╔══██║   ██║   ██╔══╝      ██║   ██║╚════██║                 ║
║  ╚██████╔╝██║  ██║   ██║   ███████╗    ╚██████╔╝███████║                 ║
║   ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝     ╚═════╝ ╚══════╝                 ║
║                                                                          ║
║ Project   : Gate OS — Modular Operating System                           ║
║ Developer : Ultra Cube Tech — ucubetech.com                              ║
║ Team      : Ultra Zone Team — ultra-zone.ucubetech.com                   ║
║ GitHub Org: github.com/Ultra-Cube                                        ║
║ Repository: github.com/Ultra-Cube/Gate-OS                                ║
║ Copyright : (c) Ultra Cube Tech — All rights reserved                    ║
║ [UCUBETECH-COPYRIGHT]                                                    ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝
*/

.pragma library

// iconRef grammar from schemas/menu.schema.json: gateos:<name> | theme:<name> | app:
// There is deliberately no path or URL form, so a menu file cannot point at arbitrary images.

function source(ref, base) {
    if (!ref || ref.indexOf("gateos:") !== 0)
        return ""
    return base + ref.substring(7) + ".svg"
}

function themeName(ref, desktopId) {
    if (ref && ref.indexOf("theme:") === 0)
        return ref.substring(6)
    if (ref === "app:" && desktopId)
        return desktopId.replace(/\.desktop$/, "")
    return ""
}
// Only the project's own gateos: icons are single-colour masks meant to be tinted.
// Theme and application icons are full colour; tinting them paints a solid silhouette
// (CI screenshot 47188139263 showed Terminal and Calculator as black squares).
function isMask(ref) {
    return !!ref && ref.indexOf("gateos:") === 0
}
