#!/bin/sh
# Add the Gate Menu widget to the first Plasma panel, once per user.
#
# Why this and not a plasma-org.kde.plasma.desktop-appletsrc: when that file
# exists Plasma uses it instead of the stock layout, so seeding it means
# reproducing the whole default panel (containment ids, geometry, every applet)
# by hand, which cannot be checked without a Plasma host. Running a small
# script through plasmashell's evaluateScript D-Bus method leaves the stock
# layout alone and only appends one widget.
#
# UNVERIFIED on a real session. If it fails the panel is simply unchanged.
set -u

PLASMOID_ID=io.gateos.menu
STATE_DIR="${XDG_STATE_HOME:-$HOME/.local/state}/gateos"
MARKER="${STATE_DIR}/gate-menu-seeded"

[ -f "$MARKER" ] && exit 0
command -v dbus-send >/dev/null 2>&1 || exit 0

SCRIPT="var found = false;
var ps = panels();
for (var i = 0; i < ps.length; i++) {
    var ws = ps[i].widgets();
    for (var j = 0; j < ws.length; j++) {
        if (ws[j].type == '${PLASMOID_ID}') { found = true; }
    }
}
if (!found && ps.length > 0) { ps[0].addWidget('${PLASMOID_ID}'); }"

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