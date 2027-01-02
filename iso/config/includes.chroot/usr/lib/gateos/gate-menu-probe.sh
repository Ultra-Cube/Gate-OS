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

# Gate Menu runtime probe. NON-GATING diagnostic, not part of the six-marker
# boot contract (ci-markers.sh). Runs in the live user session and reports
# whether the io.gateos.menu plasmoid is installed and loaded by plasmashell.
#
#   GATEOS-MENU: installed <yes|no>
#   GATEOS-MENU: plasmashell <running|absent>
#   GATEOS-MENU: in-panel <yes|no|unknown>
#   GATEOS-MENU: menus <count>
#   GATEOS-MENU: qml-errors <count|unknown> [first message]
#
# qml-errors is what separates a working menu from Plasma's error placeholder:
# a failed applet keeps its plugin id, so in-panel alone cannot tell them apart.
# It counts plasmashell log lines that name this plasmoid's own QML files.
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
# Extra log sources for tests; semicolon-separated file paths (a colon would
# split Windows drive letters when the tests run under Git bash).
LOG_FILES="${GATEOS_MENU_LOG_FILES:-}"
SETTLE="${GATEOS_MENU_SETTLE:-15}"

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

# qml-errors: plasmashell writes QML load errors to its stderr, which reaches
# the user journal on Plasma 5.27 Wayland, and to the session logs on X11.
# Only lines naming this plasmoid's directory count, so unrelated Plasma noise
# cannot produce a false alarm.
collect_logs() {
    if command -v journalctl >/dev/null 2>&1 && [ -z "$LOG_FILES" ]; then
        journalctl --user -b --no-pager -o cat 2>/dev/null
        journalctl -b --no-pager -o cat _COMM=plasmashell 2>/dev/null
    fi
    for lf in "$HOME/.local/share/sddm/wayland-session.log" \
              "$HOME/.local/share/sddm/xorg-session.log" \
              "$HOME/.xsession-errors"; do
        [ -z "$LOG_FILES" ] && [ -r "$lf" ] && cat "$lf" 2>/dev/null
    done
    old_ifs=$IFS; IFS=';'
    for lf in $LOG_FILES; do
        [ -r "$lf" ] && cat "$lf" 2>/dev/null
    done
    IFS=$old_ifs
}

qml_errors=unknown
first_error=""
if [ "$shell" = running ] || [ -n "$LOG_FILES" ]; then
    # Give the applet time to finish loading after it appears in the panel.
    [ -z "$LOG_FILES" ] && sleep "$SETTLE"
    matches=$(collect_logs | grep -F "plasmoids/${PLASMOID_ID}/" \
        | grep -Ei 'error|warning|unavailable|not (a type|defined|installed)|cannot|failed' || true)
    if [ -n "$matches" ]; then
        qml_errors=$(printf '%s\n' "$matches" | sort -u | wc -l | tr -d ' ')
        first_error=$(printf '%s\n' "$matches" | head -1 \
            | sed "s#.*plasmoids/${PLASMOID_ID}/##" | cut -c1-200)
    else
        qml_errors=0
    fi
fi
menus=0
if [ -d "$MENUS_DIR" ]; then
    menus=$(find "$MENUS_DIR" -name menu.json 2>/dev/null | wc -l | tr -d ' ')
fi

# shortcut: is a plasmashell "activate widget" action registered with
# kglobalaccel? Separates "the key never reached the applet" from "the menu
# opened but drew nothing".
shortcut=unknown
if [ "$shell" = running ] && command -v qdbus >/dev/null 2>&1; then
    names=$(qdbus org.kde.kglobalaccel /component/plasmashell \
        org.kde.kglobalaccel.Component.shortcutNames 2>/dev/null || true)
    if printf '%s\n' "$names" | grep -q '^activate widget'; then
        shortcut="registered $(printf '%s\n' "$names" | grep '^activate widget' | head -1)"
    elif [ -n "$names" ]; then
        shortcut=none
    fi
fi

say "GATEOS-MENU: installed ${installed}"
say "GATEOS-MENU: plasmashell ${shell}"
say "GATEOS-MENU: in-panel ${inpanel}"
say "GATEOS-MENU: menus ${menus:-0}"
if [ -n "$first_error" ]; then
    say "GATEOS-MENU: qml-errors ${qml_errors} ${first_error}"
else
    say "GATEOS-MENU: qml-errors ${qml_errors}"
fi
say "GATEOS-MENU: shortcut ${shortcut}"
exit 0
