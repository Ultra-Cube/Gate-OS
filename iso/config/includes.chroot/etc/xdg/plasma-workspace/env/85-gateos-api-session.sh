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

# Sourced by startplasma for every user (system-wide env directory).
#
# Bridge the Control API credential into the desktop session. The API runs as
# `gateosd` and keeps its token at /var/lib/gateos/api.token (mode 0640, group
# `gateos` — shared by gateos-api.service's ExecStartPost). The interactive
# user can therefore read it, but QML cannot read arbitrary files: it can only
# XHR file:// URLs because 90-gateos-menu.sh exports QML_XHR_ALLOW_FILE_READ=1.
# So we materialise a per-user session file the menu (and anything else that
# runs as this user, e.g. the Kodi bridge) can consume:
#   $XDG_CONFIG_HOME/gateos/session.json  →  {"baseUrl": ..., "token": ...}
# The file is mode 600 and owned by the session user. It is rewritten on every
# login, so token rotation propagates without touching the session.
if [ -z "${GATEOS_API_URL:-}" ] && [ -r /var/lib/gateos/api.token ]; then
    gateos_session_dir="${XDG_CONFIG_HOME:-$HOME/.config}/gateos"
    gateos_session_file="$gateos_session_dir/session.json"
    gateos_session_tmp="$gateos_session_dir/.session.json.$$"
    if mkdir -p "$gateos_session_dir" 2>/dev/null \
        && printf '{"baseUrl":"http://127.0.0.1:8088","token":"%s"}\n' \
            "$(cat /var/lib/gateos/api.token 2>/dev/null)" > "$gateos_session_tmp" 2>/dev/null \
        && [ -s "$gateos_session_tmp" ]; then
        chmod 600 "$gateos_session_tmp" 2>/dev/null
        mv -f "$gateos_session_tmp" "$gateos_session_file" 2>/dev/null \
            || rm -f "$gateos_session_tmp"
    else
        rm -f "$gateos_session_tmp"
    fi
    unset gateos_session_dir gateos_session_file gateos_session_tmp
fi
