#!/bin/sh
# ╔══════════════════════════════════════════════════════════════════════════╗
# ║                                                                          ║
# ║   ██████╗  █████╗ ████████╗███████╗     ██████╗ ███████╗                 ║
# ║  ██╔════╝ ██╔══██╗╚══██╔══╝██╔════╝    ██╔═══██╗██╔════╝                 ║
# ║  ██║  ███╗███████║   ██║   █████╗      ██║   ██║███████╗                 ║
# ║  ██║   ██║██╔══██║   ██║   ██╔══╝      ██║   ██║╚════██║                 ║
# ║  ╚██████╔╝██║  ██║   ██║   ███████╗    ╚██████╔╝███████║                 ║
# ║   ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝     ╚═════╝ ╚══════╝                 ║
# ║                                                                          ║
# ║ Project   : Gate OS — Modular Operating System                           ║
# ║ Developer : Ultra Cube Tech — ucubetech.com                              ║
# ║ Team      : Ultra Zone Team — ultra-zone.ucubetech.com                   ║
# ║ GitHub Org: github.com/Ultra-Cube                                        ║
# ║ Repository: github.com/Ultra-Cube/Gate-OS                                ║
# ║ Copyright : (c) Ultra Cube Tech — All rights reserved                    ║
# ║ [UCUBETECH-COPYRIGHT]                                                    ║
# ║                                                                          ║
# ╚══════════════════════════════════════════════════════════════════════════╝

# Add the Gate Menu widget to the first Plasma panel, once per user.
#
# Why this and not a plasma-org.kde.plasma.desktop-appletsrc: when that file
# exists Plasma uses it instead of the stock layout, so seeding it means
# reproducing the whole default panel (containment ids, geometry, every applet)
# by hand, which cannot be checked without a Plasma host. Running a small
# script through plasmashell's evaluateScript D-Bus method leaves the stock
# layout alone and only appends one widget.
#
# Verified in CI (run 47094295711): the widget appears at the right end of the
# first panel. If seeding ever fails, the panel is simply unchanged.
#
# Super key (P5-11): the plasmoid metadata declares X-Plasma-Provides
# org.kde.plasma.launchermenu and this script removes the stock Kickoff widget,
# so the kwin ModifierOnlyShortcuts Meta binding (see etc/xdg/kwinrc) activates
# the Gate Menu. Not yet verified on an ISO.
#
# The widget also gets the global shortcut Meta+Alt+G. It opens the Gate Menu
# from the keyboard, which is also how the boot test opens the menu to take a
# screenshot of it.
set -u

PLASMOID_ID=io.gateos.menu
STATE_DIR="${XDG_STATE_HOME:-$HOME/.local/state}/gateos"
MARKER="${STATE_DIR}/gate-menu-seeded"

[ -f "$MARKER" ] && exit 0
command -v dbus-send >/dev/null 2>&1 || exit 0

SHORTCUT="Meta+Alt+G"
SCRIPT="var menu = null;
var ps = panels();
for (var i = 0; i < ps.length; i++) {
    var ws = ps[i].widgets();
    for (var j = 0; j < ws.length; j++) {
        if (ws[j].type == '${PLASMOID_ID}') { menu = ws[j]; }
    }
}
if (!menu && ps.length > 0) { menu = ps[0].addWidget('${PLASMOID_ID}'); }
if (menu) {
    menu.globalShortcut = '${SHORTCUT}';
    /* A bare Super press asks plasmashell for the first applet that provides
       org.kde.plasma.launchermenu. Gate Menu declares it; the stock Kickoff
       also does, so remove Kickoff from the panels to make Super open Gate Menu
       every time. Only done once the Gate Menu widget exists. */
    for (var k = 0; k < ps.length; k++) {
        var pw = ps[k].widgets();
        for (var m = 0; m < pw.length; m++) {
            if (pw[m].type == 'org.kde.plasma.kickoff') { pw[m].remove(); }
        }
    }
}"

tries=0
while [ "$tries" -lt 30 ]; do
    if dbus-send --session --print-reply --dest=org.kde.plasmashell \
            /PlasmaShell org.kde.PlasmaShell.evaluateScript "string:${SCRIPT}" >/dev/null 2>&1; then
        mkdir -p "$STATE_DIR" && : > "$MARKER"
        exit 0
    fi
    tries=$((tries + 1))
    sleep 2
done
exit 0