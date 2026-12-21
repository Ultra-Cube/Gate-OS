#!/usr/bin/env bash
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

#
# Gate-OS unattended boot proof.
#
# Boots a Gate-OS ISO under QEMU with no display, captures the serial console
# to a file, and asserts that the live session emits the six Gate-OS boot
# markers in order. Captures a PNG screendump through QMP on success and on
# failure. Every failure mode maps to its own exit code so a CI log names the
# stage that broke without anyone opening the serial log.
#
# Markers (A<->B interface contract, docs/review/EXECUTION-PLAN.md §2):
#   GATEOS-BOOT: kernel      -> exit 10 when missing
#   GATEOS-BOOT: live-fs     -> exit 11 when missing
#   GATEOS-BOOT: systemd     -> exit 12 when missing
#   GATEOS-BOOT: session     -> exit 13 when missing
#   GATEOS-BOOT: gateos-api  -> exit 14 when missing
#   GATEOS-CI-OK             -> exit 15 when missing
#
# Other exit codes:
#   0   all six markers seen, in order
#   2   usage error or missing prerequisite (ISO, qemu-system-x86_64, OVMF)
#   3   QEMU failed to start (bad arguments, missing accelerator, ...)
#   30  kernel panic in the serial log
#   31  casper could not find the live filesystem medium
#   32  systemd dropped to emergency / rescue mode
#   33  bootloader or firmware failure (COM32, BdsDxe, no bootable device)
#   16  every marker arrived, but the desktop was never drawn (screen < MIN_LIT % lit)
#
# Markers that appear out of order are reported as "missing" for the marker
# that broke the sequence, because the assertion is an ordered subsequence
# match over the serial log.
#
set -euo pipefail

SCRIPT_NAME="$(basename "$0")"

# ---------------------------------------------------------------------------
# Contract: the six serial markers, in the order the live session emits them,
# and the exit code reported when each one is the first that never arrived.
# ---------------------------------------------------------------------------
MARKERS=(
    'GATEOS-BOOT: kernel'
    'GATEOS-BOOT: live-fs'
    'GATEOS-BOOT: systemd'
    'GATEOS-BOOT: session'
    'GATEOS-BOOT: gateos-api'
    'GATEOS-CI-OK'
)
MARKER_EXIT_CODES=(10 11 12 13 14 15)
MARKER_STAGES=(
    'kernel did not boot (bootloader/initrd stage)'
    'casper did not mount the live filesystem'
    'systemd did not take over as PID 1'
    'the graphical session did not start'
    'gateos-api.service did not come up'
    'the live session never reported overall readiness'
)

EXIT_USAGE=2
EXIT_QEMU_START=3
EXIT_PANIC=30
EXIT_NO_MEDIUM=31
EXIT_EMERGENCY=32
EXIT_BOOTLOADER=33
# Every marker arrived but the screen stayed (almost) black. A Plasma desktop is
# about 100% lit; a black screen with a cursor is under 1%.
EXIT_BLANK_SCREEN=16
MIN_LIT="${QEMU_BOOT_MIN_LIT:-20}"

# Defaults. Overridable by flag or environment.
ISO_PATH=""
FIRMWARE="bios"
RAM_MIB="${QEMU_BOOT_RAM:-4096}"
SMP="${QEMU_BOOT_SMP:-4}"
OUT_DIR="${QEMU_BOOT_OUTPUT_DIR:-dist/qemu-boot}"
TIMEOUT_SECONDS="${QEMU_BOOT_TIMEOUT:-}"
FORCE_TCG="${QEMU_BOOT_FORCE_TCG:-false}"
POLL_INTERVAL="${QEMU_BOOT_POLL_INTERVAL:-5}"

# Timeout defaults depend on the accelerator: full emulation of a Plasma
# casper boot on a GitHub hosted runner takes 8-20 minutes (ISO-READINESS.md
# F-43), so TCG gets a much larger budget than KVM.
DEFAULT_TIMEOUT_KVM=600
DEFAULT_TIMEOUT_TCG=1800

usage() {
    cat <<USAGE
${SCRIPT_NAME} - prove that a Gate-OS ISO boots unattended.

Usage:
  ${SCRIPT_NAME} [options] <path-to-iso>
  ${SCRIPT_NAME} <path-to-iso> --uefi          # legacy positional form

Options:
  --bios              Boot with SeaBIOS (default).
  --uefi              Boot with OVMF (split OVMF_CODE_4M.fd + writable VARS copy).
  --timeout SECONDS   Overall deadline for the six markers.
                      Default: ${DEFAULT_TIMEOUT_KVM} with KVM, ${DEFAULT_TIMEOUT_TCG} with TCG.
  --ram MIB           Guest memory in MiB (default ${RAM_MIB}).
  --smp N             Guest vCPUs (default ${SMP}).
  --out DIR           Artifact directory (default ${OUT_DIR}).
  --no-kvm            Force TCG even when /dev/kvm is usable.
  -h, --help          Show this help.

Environment overrides:
  QEMU_BOOT_TIMEOUT, QEMU_BOOT_RAM, QEMU_BOOT_SMP, QEMU_BOOT_OUTPUT_DIR,
  QEMU_BOOT_FORCE_TCG, QEMU_BOOT_POLL_INTERVAL

Artifacts written to the output directory:
  <iso>.<firmware>.serial.log   serial console capture (the evidence)
  <iso>.<firmware>.qemu.log     QEMU's own stdout/stderr
  <iso>.<firmware>.screen.png   QMP screendump (.ppm on older QEMU)
  <iso>.<firmware>.qmp.log      QMP responses
  <iso>.<firmware>.summary.txt  marker table and verdict

Exit codes:
  0  success                     2  usage / missing prerequisite
  3  QEMU failed to start       10  missing 'GATEOS-BOOT: kernel'
 11  missing 'GATEOS-BOOT: live-fs'
 12  missing 'GATEOS-BOOT: systemd'
 13  missing 'GATEOS-BOOT: session'
 14  missing 'GATEOS-BOOT: gateos-api'
 15  missing 'GATEOS-CI-OK'
 30  kernel panic              31  live medium not found
 32  systemd emergency mode    33  bootloader / firmware failure
USAGE
}

log()  { printf '[qemu-boot] %s\n' "$*"; }
warn() { printf '[qemu-boot] WARNING: %s\n' "$*" >&2; }
die()  { printf '[qemu-boot] ERROR: %s\n' "$*" >&2; exit "${2:-1}"; }

# ---------------------------------------------------------------------------
# Argument parsing
# ---------------------------------------------------------------------------
while [[ $# -gt 0 ]]; do
    case "$1" in
        --uefi)    FIRMWARE="uefi"; shift ;;
        --bios)    FIRMWARE="bios"; shift ;;
        --timeout) [[ $# -ge 2 ]] || die "--timeout needs a value" "$EXIT_USAGE"
                   TIMEOUT_SECONDS="$2"; shift 2 ;;
        --ram)     [[ $# -ge 2 ]] || die "--ram needs a value" "$EXIT_USAGE"
                   RAM_MIB="$2"; shift 2 ;;
        --smp)     [[ $# -ge 2 ]] || die "--smp needs a value" "$EXIT_USAGE"
                   SMP="$2"; shift 2 ;;
        --out)     [[ $# -ge 2 ]] || die "--out needs a value" "$EXIT_USAGE"
                   OUT_DIR="$2"; shift 2 ;;
        --no-kvm)  FORCE_TCG="true"; shift ;;
        -h|--help) usage; exit 0 ;;
        --)        shift; break ;;
        -*)        usage >&2; die "unknown option: $1" "$EXIT_USAGE" ;;
        *)         [[ -z "$ISO_PATH" ]] || die "unexpected argument: $1" "$EXIT_USAGE"
                   ISO_PATH="$1"; shift ;;
    esac
done
if [[ -z "$ISO_PATH" && $# -gt 0 ]]; then
    ISO_PATH="$1"
fi

[[ -n "$ISO_PATH" ]] || { usage >&2; die "no ISO given" "$EXIT_USAGE"; }
[[ -f "$ISO_PATH" ]] || die "ISO not found: $ISO_PATH" "$EXIT_USAGE"
[[ "$RAM_MIB" =~ ^[0-9]+$ ]] || die "--ram must be an integer (MiB)" "$EXIT_USAGE"
[[ "$SMP" =~ ^[0-9]+$ ]] || die "--smp must be an integer" "$EXIT_USAGE"
command -v qemu-system-x86_64 >/dev/null 2>&1 \
    || die "qemu-system-x86_64 not found; install qemu-system-x86" "$EXIT_USAGE"
command -v timeout >/dev/null 2>&1 \
    || die "coreutils 'timeout' not found" "$EXIT_USAGE"

# ---------------------------------------------------------------------------
# Accelerator selection
# ---------------------------------------------------------------------------
ACCEL_ARGS=()
if [[ "$FORCE_TCG" != "true" && -r /dev/kvm && -w /dev/kvm ]]; then
    ACCEL="kvm"
    ACCEL_ARGS=(-accel kvm -cpu host)
    : "${TIMEOUT_SECONDS:=$DEFAULT_TIMEOUT_KVM}"
else
    ACCEL="tcg"
    # -cpu max keeps the instruction set broad enough for a noble userland.
    # Single-threaded TCG only: MTTCG support for x86 guests is not something
    # this harness can rely on across QEMU builds.
    ACCEL_ARGS=(-accel tcg -cpu max)
    : "${TIMEOUT_SECONDS:=$DEFAULT_TIMEOUT_TCG}"
fi
[[ "$TIMEOUT_SECONDS" =~ ^[0-9]+$ ]] || die "--timeout must be an integer (seconds)" "$EXIT_USAGE"

# ---------------------------------------------------------------------------
# Output paths
# ---------------------------------------------------------------------------
mkdir -p "$OUT_DIR"
OUT_DIR="$(cd "$OUT_DIR" && pwd)"
ISO_PATH="$(cd "$(dirname "$ISO_PATH")" && pwd)/$(basename "$ISO_PATH")"
BASE="$OUT_DIR/$(basename "$ISO_PATH").${FIRMWARE}"
SERIAL_LOG="${BASE}.serial.log"
QEMU_LOG="${BASE}.qemu.log"
SCREEN_PNG="${BASE}.screen.png"
SCREEN_PPM="${BASE}.screen.ppm"
QMP_LOG="${BASE}.qmp.log"
SUMMARY="${BASE}.summary.txt"
: >"$SERIAL_LOG"
: >"$QEMU_LOG"
: >"$QMP_LOG"

# ---------------------------------------------------------------------------
# Firmware: OVMF split code/vars pair. Never -bios OVMF_CODE_4M.fd: that file
# is only half of a split firmware and has no writable variable store
# (ISO-READINESS.md F-44).
# ---------------------------------------------------------------------------
FIRMWARE_ARGS=()
if [[ "$FIRMWARE" == "uefi" ]]; then
    OVMF_CODE=""
    OVMF_VARS=""
    for pair in \
        "/usr/share/OVMF/OVMF_CODE_4M.fd:/usr/share/OVMF/OVMF_VARS_4M.fd" \
        "/usr/share/OVMF/OVMF_CODE.fd:/usr/share/OVMF/OVMF_VARS.fd" \
        "/usr/share/edk2/x64/OVMF_CODE.4m.fd:/usr/share/edk2/x64/OVMF_VARS.4m.fd" \
        "/usr/share/edk2/ovmf/OVMF_CODE.fd:/usr/share/edk2/ovmf/OVMF_VARS.fd"
    do
        code="${pair%%:*}"
        vars="${pair##*:}"
        if [[ -f "$code" && -f "$vars" ]]; then
            OVMF_CODE="$code"
            OVMF_VARS="$vars"
            break
        fi
    done
    if [[ -z "$OVMF_CODE" ]]; then
        die "no split OVMF firmware found; install the 'ovmf' package" "$EXIT_USAGE"
    fi
    VARS_COPY="${BASE}.OVMF_VARS.fd"
    cp -f "$OVMF_VARS" "$VARS_COPY"
    chmod u+w "$VARS_COPY"
    FIRMWARE_ARGS=(
        -drive "if=pflash,format=raw,unit=0,readonly=on,file=${OVMF_CODE}"
        -drive "if=pflash,format=raw,unit=1,file=${VARS_COPY}"
    )
    log "UEFI firmware: ${OVMF_CODE} + writable copy of $(basename "$OVMF_VARS")"
fi

# ---------------------------------------------------------------------------
# QMP: a loopback TCP socket, so a screendump can be requested with nothing
# but bash's /dev/tcp (no socat dependency on the runner).
# ---------------------------------------------------------------------------
port_in_use() {
    local port="$1"
    if command -v ss >/dev/null 2>&1; then
        ss -ltnH 2>/dev/null | grep -qE "[:.]${port}[[:space:]]" && return 0
        return 1
    fi
    ( exec 3<>"/dev/tcp/127.0.0.1/${port}" ) >/dev/null 2>&1 && return 0
    return 1
}

QMP_PORT=0
for _ in $(seq 1 40); do
    candidate=$(( 55000 + RANDOM % 4000 ))
    if ! port_in_use "$candidate"; then
        QMP_PORT="$candidate"
        break
    fi
done
if [[ "$QMP_PORT" == "0" ]]; then
    warn "could not find a free QMP port; continuing without screendump support"
fi

QMP_ARGS=()
if [[ "$QMP_PORT" != "0" ]]; then
    QMP_ARGS=(-qmp "tcp:127.0.0.1:${QMP_PORT},server=on,wait=off")
fi

qmp_send() {
    # Opens a short-lived QMP session, negotiates capabilities, issues the
    # given commands, and records the replies. Runs in a subshell so a failed
    # redirection cannot take the whole script down.
    [[ "$QMP_PORT" != "0" ]] || return 1
    (
        exec 3<>"/dev/tcp/127.0.0.1/${QMP_PORT}" || exit 1
        printf '{"execute":"qmp_capabilities"}\n' >&3
        for cmd in "$@"; do
            printf '%s\n' "$cmd" >&3
        done
        timeout 10 cat <&3 || true
    ) >>"$QMP_LOG" 2>&1
}

screendump() {
    [[ "$QMP_PORT" != "0" ]] || return 1
    rm -f "$SCREEN_PNG" "$SCREEN_PPM"
    qmp_send "{\"execute\":\"screendump\",\"arguments\":{\"filename\":\"${SCREEN_PPM}\"}}" || true
    if [[ -s "$SCREEN_PPM" ]]; then
        if python3 "$(dirname "$0")/ci/screen_stats.py" --write-png \
            "$SCREEN_PPM" "$SCREEN_PNG"; then
            rm -f "$SCREEN_PPM"
            log "screendump converted from PPM: $SCREEN_PNG"
            return 0
        fi
    fi
    warn "screendump failed; see $QMP_LOG"
    return 1
}

# How much of the screen is lit (non-gating). The boot markers passed while the
# screen was black in run 47040599095, so the picture itself is measured.
SCREEN_STATS="not measured"
SCREEN_LIT=""
SCREEN_MEASURED=0
measure_screen() {
    [[ "$SCREEN_MEASURED" == 1 ]] && return 0
    SCREEN_MEASURED=1
    [[ "$QMP_PORT" != "0" ]] || return 0
    local ppm="${BASE}.measure.ppm"
    rm -f "$ppm"
    qmp_send "{\"execute\":\"screendump\",\"arguments\":{\"filename\":\"${ppm}\"}}" || true
    if [[ -s "$ppm" ]] && command -v python3 >/dev/null 2>&1; then
        SCREEN_STATS="$(python3 "$(dirname "$0")/ci/screen_stats.py" "$ppm" 2>&1 || true)"
    fi
    rm -f "$ppm"
    SCREEN_LIT="$(printf '%s' "$SCREEN_STATS" | sed -n 's/^lit=\([0-9]*\).*/\1/p')"
    log "screen: $SCREEN_STATS"
}

# Open the Gate Menu with its global shortcut (Meta+Alt+G, set by
# gate-menu-seed.sh) and keep a screenshot of it. Non-gating evidence.
MENU_STATS="not captured"
capture_menu() {
    [[ "$QMP_PORT" != "0" ]] || return 0
    local png="${BASE}.menu.png" ppm="${BASE}.menu.ppm"
    qmp_send '{"execute":"send-key","arguments":{"keys":[{"type":"qcode","data":"meta_l"},{"type":"qcode","data":"alt"},{"type":"qcode","data":"g"}],"hold-time":200}}' || true
    sleep "${QEMU_BOOT_MENU_SETTLE:-15}"
    qmp_send "{\"execute\":\"screendump\",\"arguments\":{\"filename\":\"${ppm}\"}}" || true
    if [[ -s "$ppm" ]] && command -v python3 >/dev/null 2>&1; then
        MENU_STATS="$(python3 "$(dirname "$0")/ci/screen_stats.py" "$ppm" 2>&1 || true)"
        if ! python3 "$(dirname "$0")/ci/screen_stats.py" --write-png "$ppm" "$png"; then
            warn "could not encode menu PPM screendump as PNG"
        fi
    fi
    rm -f "$ppm"
    log "menu screenshot: $png ($MENU_STATS)"
}

# ---------------------------------------------------------------------------
# Launch
# ---------------------------------------------------------------------------
QEMU_PID=""
cleanup() {
    if [[ -n "$QEMU_PID" ]] && kill -0 "$QEMU_PID" 2>/dev/null; then
        kill -TERM "$QEMU_PID" 2>/dev/null || true
        for _ in $(seq 1 20); do
            kill -0 "$QEMU_PID" 2>/dev/null || break
            sleep 0.5
        done
        kill -0 "$QEMU_PID" 2>/dev/null && kill -KILL "$QEMU_PID" 2>/dev/null || true
    fi
    wait "$QEMU_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

QEMU_ARGS=(
    -machine q35
    "${ACCEL_ARGS[@]}"
    -m "$RAM_MIB"
    -smp "$SMP"
    -drive "file=${ISO_PATH},media=cdrom,if=none,id=gateos-iso"
    -device ide-cd,drive=gateos-iso,bootindex=0
    -vga std
    -display none
    -monitor none
    -serial "file:${SERIAL_LOG}"
    -device virtio-rng-pci
    -rtc base=utc
    -no-reboot
)
if [[ ${#FIRMWARE_ARGS[@]} -gt 0 ]]; then
    QEMU_ARGS+=("${FIRMWARE_ARGS[@]}")
fi
if [[ ${#QMP_ARGS[@]} -gt 0 ]]; then
    QEMU_ARGS+=("${QMP_ARGS[@]}")
fi

log "ISO        : $ISO_PATH"
log "firmware   : $FIRMWARE"
log "accelerator: $ACCEL"
log "memory/cpu : ${RAM_MIB} MiB / ${SMP} vCPU"
log "deadline   : ${TIMEOUT_SECONDS}s"
log "serial log : $SERIAL_LOG"
printf '[qemu-boot] command : qemu-system-x86_64 %s\n' "${QEMU_ARGS[*]}"

# A hard backstop around the poll loop: QEMU is killed 60s after the deadline
# even if this script is itself wedged.
timeout -k 10 "$(( TIMEOUT_SECONDS + 60 ))" qemu-system-x86_64 "${QEMU_ARGS[@]}" \
    >>"$QEMU_LOG" 2>&1 &
QEMU_PID=$!
sleep 3
if ! kill -0 "$QEMU_PID" 2>/dev/null; then
    wait "$QEMU_PID" 2>/dev/null || true
    if [[ ! -s "$SERIAL_LOG" ]]; then
        warn "QEMU exited within 3 seconds and wrote no serial output"
        sed 's/^/[qemu] /' "$QEMU_LOG" >&2 || true
        exit "$EXIT_QEMU_START"
    fi
fi

# ---------------------------------------------------------------------------
# Assertions
# ---------------------------------------------------------------------------
markers_in_order() {
    # Prints how many of the contract markers appear in the serial log as an
    # ordered subsequence.
    local spec
    spec="$(IFS='|'; printf '%s' "${MARKERS[*]}")"
    awk -v spec="$spec" '
        BEGIN { n = split(spec, M, "|"); i = 1 }
        { while (i <= n && index($0, M[i]) > 0) i++ }
        END { print i - 1 }
    ' "$SERIAL_LOG" 2>/dev/null || printf '0'
}

fatal_code() {
    # Prints an exit code for the first recognised fatal pattern, or nothing.
    if grep -qE 'Kernel panic - not syncing|Kernel panic' "$SERIAL_LOG" 2>/dev/null; then
        printf '%s' "$EXIT_PANIC"; return
    fi
    if grep -qE 'Unable to find a medium containing a live file system|Can not mount /dev/.* on /cdrom' \
        "$SERIAL_LOG" 2>/dev/null; then
        printf '%s' "$EXIT_NO_MEDIUM"; return
    fi
    if grep -qE 'You are in emergency mode|Entering emergency mode|Reached target .*(Emergency|Rescue)|emergency\.target' \
        "$SERIAL_LOG" 2>/dev/null; then
        printf '%s' "$EXIT_EMERGENCY"; return
    fi
    # Terminal bootloader conditions only. "BdsDxe: failed to load BootNNNN"
    # is deliberately NOT fatal: OVMF prints it for every boot option it skips
    # (PXE, shell) before reaching the optical device, so treating it as fatal
    # would fail healthy UEFI boots. It is reported as a hint instead.
    if grep -qE 'Failed to load COM32 file|No bootable device|Invalid or corrupt kernel image|Operating system not found' \
        "$SERIAL_LOG" 2>/dev/null; then
        printf '%s' "$EXIT_BOOTLOADER"; return
    fi
}

boot_hints() {
    # Non-fatal diagnostics worth putting next to a failure verdict.
    local hint
    while read -r hint; do
        [[ -n "$hint" ]] && printf '  hint: %s\n' "$hint"
    done < <(
        grep -ohE 'BdsDxe: failed to load Boot[0-9A-Fa-f]+[^\r]*' "$SERIAL_LOG" 2>/dev/null | head -3
        grep -ohE 'Failed to (start|load) [^\r]*' "$SERIAL_LOG" 2>/dev/null | head -5
        grep -ohE '(initramfs)[^\r]*' "$SERIAL_LOG" 2>/dev/null | head -3
    )
}

fatal_label() {
    case "$1" in
        "$EXIT_PANIC")      printf 'kernel panic' ;;
        "$EXIT_NO_MEDIUM")  printf 'casper could not find the live filesystem medium' ;;
        "$EXIT_EMERGENCY")  printf 'systemd dropped to emergency/rescue mode' ;;
        "$EXIT_BOOTLOADER") printf 'bootloader or firmware failure' ;;
        *)                  printf 'unknown fatal condition' ;;
    esac
}

write_summary() {
    local matched="$1" verdict="$2" code="$3"
    {
        printf 'Gate-OS boot proof\n'
        printf '==================\n'
        printf 'iso         : %s\n' "$(basename "$ISO_PATH")"
        printf 'firmware    : %s\n' "$FIRMWARE"
        printf 'accelerator : %s\n' "$ACCEL"
        printf 'deadline    : %ss\n' "$TIMEOUT_SECONDS"
        printf 'elapsed     : %ss\n' "$(( SECONDS ))"
        printf 'verdict     : %s (exit %s)\n' "$verdict" "$code"
        printf '\nmarkers:\n'
        local i
        for i in "${!MARKERS[@]}"; do
            if (( i < matched )); then
                printf '  [ok]      %s\n' "${MARKERS[$i]}"
            else
                printf '  [MISSING] %-26s exit %s - %s\n' \
                    "${MARKERS[$i]}" "${MARKER_EXIT_CODES[$i]}" "${MARKER_STAGES[$i]}"
            fi
        done
        printf '\nscreen: %s (must be at least %s%% lit)\n' "$SCREEN_STATS" "$MIN_LIT"
        printf 'menu opened with Meta+Alt+G (non-gating): %s\n' "$MENU_STATS"
        { printf '\ngate menu (non-gating):\n'; grep -a 'GATEOS-MENU:' "$SERIAL_LOG" 2>/dev/null | tr -d '\r' | sed 's/^/  /'; } || true
    } >"$SUMMARY"
    cat "$SUMMARY"
}

linger_for_menu() {
    # Non-gating: after a PASS, give the live session up to MENU_GRACE seconds
    # to report the Gate Menu probe lines. The probe waits for plasmashell, which
    # usually finishes after GATEOS-CI-OK. The verdict is already decided.
    local grace="${QEMU_BOOT_MENU_GRACE:-240}" waited=0
    while (( waited < grace )); do
        grep -aq 'GATEOS-MENU: menus' "$SERIAL_LOG" 2>/dev/null && return 0
        kill -0 "$QEMU_PID" 2>/dev/null || return 0
        sleep 5; waited=$(( waited + 5 ))
    done
    log "gate menu probe did not report within ${grace}s (non-gating)"
}

finish() {
    local matched="$1" verdict="$2" code="$3"
    screendump || true
    measure_screen || true
    write_summary "$matched" "$verdict" "$code"
    log "serial log: $SERIAL_LOG"
    cleanup
    exit "$code"
}

MATCHED=0
DEADLINE=$(( SECONDS + TIMEOUT_SECONDS ))
LAST_REPORTED=-1

while (( SECONDS < DEADLINE )); do
    MATCHED="$(markers_in_order)"
    if (( MATCHED > LAST_REPORTED )); then
        LAST_REPORTED="$MATCHED"
        if (( MATCHED > 0 )); then
            log "progress: ${MATCHED}/${#MARKERS[@]} - last seen '${MARKERS[$((MATCHED - 1))]}' (t+${SECONDS}s)"
        fi
    fi

    if (( MATCHED >= ${#MARKERS[@]} )); then
        log "all ${#MARKERS[@]} markers seen in order after ${SECONDS}s"
        linger_for_menu
        # The markers cannot see the screen: run 47040599095 passed them all
        # while the window manager crash-looped over a black screen.
        measure_screen || true
        if [[ -n "$SCREEN_LIT" && "$SCREEN_LIT" -lt "$MIN_LIT" ]]; then
            warn "the desktop was not drawn: $SCREEN_STATS"
            finish "$MATCHED" "FAIL (desktop not drawn: $SCREEN_STATS)" "$EXIT_BLANK_SCREEN"
        fi
        capture_menu || true
        finish "$MATCHED" "PASS" 0
    fi

    code="$(fatal_code)"
    if [[ -n "$code" ]]; then
        warn "fatal condition detected: $(fatal_label "$code")"
        warn "boot broke at: ${MARKER_STAGES[$MATCHED]}"
        finish "$MATCHED" "FAIL ($(fatal_label "$code"))" "$code"
    fi

    if ! kill -0 "$QEMU_PID" 2>/dev/null; then
        sleep "$POLL_INTERVAL"
        MATCHED="$(markers_in_order)"
        if (( MATCHED >= ${#MARKERS[@]} )); then
            finish "$MATCHED" "PASS" 0
        fi
        code="$(fatal_code)"
        if [[ -n "$code" ]]; then
            warn "fatal condition detected: $(fatal_label "$code")"
            finish "$MATCHED" "FAIL ($(fatal_label "$code"))" "$code"
        fi
        warn "QEMU exited after ${SECONDS}s with ${MATCHED}/${#MARKERS[@]} markers"
        warn "boot broke at: ${MARKER_STAGES[$MATCHED]}"
        finish "$MATCHED" "FAIL (guest exited early)" "${MARKER_EXIT_CODES[$MATCHED]}"
    fi

    sleep "$POLL_INTERVAL"
done

MATCHED="$(markers_in_order)"
if (( MATCHED >= ${#MARKERS[@]} )); then
    finish "$MATCHED" "PASS" 0
fi
code="$(fatal_code)"
if [[ -n "$code" ]]; then
    warn "timed out; fatal condition in log: $(fatal_label "$code")"
    finish "$MATCHED" "FAIL ($(fatal_label "$code"))" "$code"
fi
warn "timed out after ${TIMEOUT_SECONDS}s with ${MATCHED}/${#MARKERS[@]} markers"
warn "boot broke at: ${MARKER_STAGES[$MATCHED]}"
finish "$MATCHED" "FAIL (timeout)" "${MARKER_EXIT_CODES[$MATCHED]}"
