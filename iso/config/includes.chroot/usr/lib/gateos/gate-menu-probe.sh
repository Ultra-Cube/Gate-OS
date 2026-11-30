#!/bin/sh
# Gate Menu runtime probe. NON-GATING diagnostic, not part of the six-marker
# boot contract (ci-markers.sh). Runs in the live user session and reports
# whether the io.gateos.menu plasmoid is installed and loaded by plasmashell.
#
#   GATEOS-MENU: installed <yes|no>
#   GATEOS-MENU: plasmashell <running|absent>
#   GATEOS-MENU: in-panel <yes|no|unknown>
#   GATEOS-MENU: menus <count>
#
# Output goes to /dev/ttyS0 when the session user can write it. Otherwise it
# goes to the journal (logger -t gateos-gate-menu) and the root-side relay
# unit gateos-gate-menu-relay.service copies it to the serial port.
# Always exits 0.
set -u

PLASMOID_ID=io.gateos.menu
PLASMOID_DIR="${GATEOS_MENU_PLASMOID_DIR:-/usr/share/plasma/plasmoids/${PLASMOID_ID}}"
MENUS_DIR="${GATEOS_MENU_MENUS_DIR:-/usr/share/gateos/menus}"
SERIAL="${GATEOS_MENU_SERIAL:-/dev/ttyS0}"
WAIT_MAX="${GATEOS_MENU_WAIT:-120}"

say() {
    if [ -w "$SERIAL" ] && printf '%s\n' "$1" >>"$SERIAL" 2>/dev/null; then
        return 0
    fi
    if command -v logger >/dev/null 2>&1; then
        logger -t gateos-gate-menu -- "$1" >/dev/null 2>&1 || true
    fi
    printf '%s\n' "$1"
    return 0
}

# installed: directory plus metadata (Plasma 5.27 accepts either file)
installed=no
if [ -d "$PLASMOID_DIR" ] && { [ -f "$PLASMOID_DIR/metadata.json" ] || [ -f "$PLASMOID_DIR/metadata.desktop" ]; }; then
    installed=yes
fi

# plasmashell: wait up to WAIT_MAX seconds for the process
shell=absent
waited=0
while :; do
    if pgrep -x plasmashell >/dev/null 2>&1; then
        shell=running
        break
    fi
    [ "$waited" -ge "$WAIT_MAX" ] && break
    sleep 2
    waited=$((waited + 2))
done

# in-panel: ask plasmashell. The script prints a sentinel that is looked for in
# the D-Bus reply. UNVERIFIED that evaluateScript returns print() output on
# Plasma 5.27; anything else reports "unknown", never "no".
inpanel=unknown
if [ "$shell" = running ]; then
    JS="var n = 0;
var ps = panels();
for (var i = 0; i < ps.length; i++) {
    var ws = ps[i].widgets();
    for (var j = 0; j < ws.length; j++) {
        if (ws[j].type == '${PLASMOID_ID}') { n++; }
    }
}
print('GATEOS_INPANEL=' + n + ' PANELS=' + ps.length);"
    while :; do
        reply=""
        if command -v qdbus >/dev/null 2>&1; then
            reply=$(qdbus org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$JS" 2>/dev/null)
        fi
        if [ -z "$reply" ] && command -v dbus-send >/dev/null 2>&1; then
            reply=$(dbus-send --session --print-reply --dest=org.kde.plasmashell \
                /PlasmaShell org.kde.PlasmaShell.evaluateScript "string:${JS}" 2>/dev/null)
        fi
        case "$reply" in
            *GATEOS_INPANEL=0*PANELS=0*) ;;          # panel not created yet, retry
            *GATEOS_INPANEL=0*) inpanel=no; break ;;
            *GATEOS_INPANEL=*) inpanel=yes; break ;;
        esac
        [ "$waited" -ge "$WAIT_MAX" ] && break
        sleep 3
        waited=$((waited + 3))
    done
fi

menus=0
if [ -d "$MENUS_DIR" ]; then
    menus=$(find "$MENUS_DIR" -name menu.json 2>/dev/null | wc -l | tr -d ' ')
fi

say "GATEOS-MENU: installed ${installed}"
say "GATEOS-MENU: plasmashell ${shell}"
say "GATEOS-MENU: in-panel ${inpanel}"
say "GATEOS-MENU: menus ${menus:-0}"
exit 0
