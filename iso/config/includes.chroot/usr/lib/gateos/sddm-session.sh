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

# Make the live autologin start the Plasma Wayland session.
#
# Why this exists: casper writes /etc/sddm.conf at boot with its own
# [Autologin] section, and SDDM gives /etc/sddm.conf precedence over
# /etc/sddm.conf.d/. So the Wayland choice in
# /etc/sddm.conf.d/10-gateos-autologin.conf was silently overridden, and CI run
# 47040599095 shows the live session coming up as X11 (startplasma-x11).
# This runs before the display manager and points Session= at whichever Plasma
# Wayland session file the image actually ships.
#
# Never fails the boot. With no Wayland session file, SDDM keeps casper's choice.
set -u

log() { printf 'gateos/sddm-session: %s\n' "$*"; }

CONF=/etc/sddm.conf
SESSION=""
for s in plasmawayland.desktop plasma.desktop; do
    if [ -f "/usr/share/wayland-sessions/$s" ]; then
        SESSION="$s"
        break
    fi
done
if [ -z "$SESSION" ]; then
    log "no Plasma Wayland session file in /usr/share/wayland-sessions; leaving $CONF alone"
    exit 0
fi

if [ ! -f "$CONF" ]; then
    printf '[Autologin]\nUser=gateos\nSession=%s\n' "$SESSION" > "$CONF"
    log "created $CONF with Session=$SESSION"
    exit 0
fi

if grep -q '^Session=' "$CONF"; then
    sed -i "s|^Session=.*|Session=${SESSION}|" "$CONF"
elif grep -q '^\[Autologin\]' "$CONF"; then
    sed -i "/^\[Autologin\]/a Session=${SESSION}" "$CONF"
else
    printf '\n[Autologin]\nSession=%s\n' "$SESSION" >> "$CONF"
fi
log "autologin session set to $SESSION"
exit 0
