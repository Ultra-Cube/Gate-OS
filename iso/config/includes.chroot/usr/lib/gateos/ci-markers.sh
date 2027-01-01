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

# Gate-OS unattended-boot markers.
#
# Emits the six markers of the A<->B interface contract
# (docs/review/EXECUTION-PLAN.md §2) to the serial console, in order, as each
# boot stage genuinely completes. scripts/qemu-boot-test.sh asserts them as an
# ordered subsequence and maps the first missing marker to its own exit code,
# so a CI failure names the stage that broke without anyone reading the log.
#
#   GATEOS-BOOT: kernel       we are executing, so the kernel booted
#   GATEOS-BOOT: live-fs      casper mounted the squashfs root
#   GATEOS-BOOT: systemd      systemd is PID 1 and running
#   GATEOS-BOOT: session      a graphical session exists
#   GATEOS-BOOT: gateos-api   gateos-api.service became active
#   GATEOS-CI-OK              everything above succeeded
#
# Never fails the boot: every write is best-effort and the script exits 0 on a
# stage timeout after reporting which stage stalled. The boot proof, not this
# script, decides whether the build passes.
set -u

SERIAL="${GATEOS_MARKER_SERIAL:-/dev/ttyS0}"
STAGE_TIMEOUT="${GATEOS_MARKER_STAGE_TIMEOUT:-180}"
POLL=2

say() {
    # stdout reaches the console through StandardOutput=journal+console; the
    # direct serial write is the redundant path for when console= is elsewhere.
    printf '%s\n' "$1"
    if [ -w "$SERIAL" ]; then
        printf '%s\n' "$1" >>"$SERIAL" 2>/dev/null || true
    fi
}

emit()  { say "GATEOS-BOOT: $1"; }
note()  { say "gateos/markers: $1"; }
stall() { say "gateos/markers: STALLED waiting for $1 after ${STAGE_TIMEOUT}s"; exit 0; }

# wait_for <label> <shell test command>
wait_for() {
    _label="$1"
    _test="$2"
    _waited=0
    while [ "$_waited" -lt "$STAGE_TIMEOUT" ]; do
        if eval "$_test" >/dev/null 2>&1; then
            return 0
        fi
        sleep "$POLL"
        _waited=$((_waited + POLL))
    done
    stall "$_label"
}

# ── 1. kernel ───────────────────────────────────────────────────────────────
emit kernel
note "cmdline: $(cat /proc/cmdline 2>/dev/null)"

# ── 2. live filesystem ──────────────────────────────────────────────────────
# casper mounts the medium on /cdrom and the squashfs on /rofs. A system
# installed to disk has neither, so accept an ext4/btrfs root as well — the
# same script is then still useful for a post-install boot test.
live_fs_ready() {
    mountpoint -q /rofs 2>/dev/null && return 0
    mountpoint -q /cdrom 2>/dev/null && return 0
    [ -d /run/live/medium ] && return 0
    grep -qE ' / (ext4|btrfs|xfs) ' /proc/mounts 2>/dev/null && return 0
    return 1
}
wait_for 'the live filesystem' live_fs_ready
emit live-fs

# ── 3. systemd ──────────────────────────────────────────────────────────────
wait_for 'systemd' '[ -d /run/systemd/system ]'
emit systemd
note "system state: $(systemctl is-system-running 2>/dev/null || true)"

# ── 4. graphical session ────────────────────────────────────────────────────
# The display manager being active is not enough: it is active while it is
# still showing a greeter. Require a compositor socket as the real signal.
session_ready() {
    systemctl is-active --quiet display-manager.service 2>/dev/null || return 1
    for s in /run/user/*/wayland-0 /run/user/*/wayland-1; do
        [ -S "$s" ] && return 0
    done
    [ -S /tmp/.X11-unix/X0 ] && return 0
    return 1
}
wait_for 'a graphical session' session_ready
emit session
note "session: $(loginctl list-sessions --no-legend 2>/dev/null | tr '\n' ';' || true)"

# ── 5. Gate-OS control API ──────────────────────────────────────────────────
wait_for 'gateos-api.service' 'systemctl is-active --quiet gateos-api.service'
emit gateos-api
note "api: $(systemctl show -p ActiveState -p SubState --value gateos-api.service 2>/dev/null | tr '\n' ' ')"

# ── 6. overall verdict ──────────────────────────────────────────────────────
say 'GATEOS-CI-OK'
exit 0
