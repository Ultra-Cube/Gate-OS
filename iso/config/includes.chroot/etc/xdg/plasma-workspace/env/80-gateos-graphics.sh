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
# Choose a KWin compositing mode that works on machines without a GPU.
#
# CI run 47040599095 showed kwin_x11 segfaulting (signal 11) straight after
# OpenGL initialised on llvmpipe, the software renderer used when a VM has no
# GPU. It restarted in a loop and the screen stayed black. A machine with a
# real GPU exposes a render node (/dev/dri/renderD*); a plain VM display
# adapter (QEMU std VGA, bochs-drm) does not. Only in that case does KWin
# avoid OpenGL:
#   Wayland: QPainter, a software compositor that needs no GL
#   X11:     compositing off; windows are still drawn
# Machines with a GPU are untouched. A user can always override KWIN_COMPOSE.
if [ -z "${KWIN_COMPOSE:-}" ]; then
    gateos_has_render_node=no
    for gateos_node in /dev/dri/renderD*; do
        [ -e "$gateos_node" ] && gateos_has_render_node=yes && break
    done
    if [ "$gateos_has_render_node" = no ]; then
        if [ "${XDG_SESSION_TYPE:-}" = wayland ]; then
            export KWIN_COMPOSE=Q
        else
            export KWIN_COMPOSE=N
        fi
    fi
    unset gateos_has_render_node gateos_node
fi
