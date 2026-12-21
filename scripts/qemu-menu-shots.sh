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
# Gate-OS menu screenshot matrix (E8 evidence).
#
# Boots a Gate-OS ISO under QEMU exactly like qemu-boot-test.sh, waits for the
# six boot markers, then drives the shell through a fixed input script and
# captures one PNG per step into the output directory:
#
#   01-desktop.png       live desktop before the menu opens
#   02-menu-everyday.png Gate Menu open on the default environment
#   env-01.png..env-07.png Gate Menu browsed to each environment
#   03-menu-search.png   best-effort search attempt
#   04-menu-esc.png      menu closed again (Esc)
#
# Per-environment captures use the menu's Ctrl+Alt+1..7 test shortcut.
# RTL, theme, viewport, and interaction-state matrix captures are not automated
# yet; see docs/qa/menu-verification.md.
#
# Usage:  scripts/qemu-menu-shots.sh <iso> [--firmware bios|uefi] [--out dir]
#         [--timeout seconds]
# Exit:   0 all required shots captured and passed basic image checks,
#         2 usage/prereq, 3 QEMU failed to start,
#         20 boot markers never completed (same meaning as qemu-boot-test),
#         21 required screenshot validation failed.
#
set -euo pipefail

SCRIPT_NAME="$(basename "$0")"

usage() {
    sed -n '2,20p' "$0" >&2
    exit 2
}

ISO_PATH="${1:-}"
[[ -n "$ISO_PATH" && -f "$ISO_PATH" ]] || { echo "usage: $SCRIPT_NAME <iso> [--out dir]" >&2; exit 2; }
shift || true
OUT_DIR="dist/qemu-menu-shots"
TIMEOUT_SECONDS=""
FIRMWARE="uefi"
while [[ $# -gt 0 ]]; do
    case "$1" in
        --firmware)
            [[ $# -ge 2 ]] || usage
            FIRMWARE="$2"
            shift 2
            ;;
        --out)
            [[ $# -ge 2 ]] || usage
            OUT_DIR="$2"
            shift 2
            ;;
        --timeout)
            [[ $# -ge 2 ]] || usage
            TIMEOUT_SECONDS="$2"
            shift 2
            ;;
        *) usage ;;
    esac
done

[[ "$FIRMWARE" == bios || "$FIRMWARE" == uefi ]] || usage
[[ -z "$TIMEOUT_SECONDS" || "$TIMEOUT_SECONDS" =~ ^[0-9]+$ ]] || usage

for tool in qemu-system-x86_64 timeout python3; do
    command -v "$tool" >/dev/null 2>&1 || { echo "missing prerequisite: $tool" >&2; exit 2; }
done

BASE_NAME="$(basename "$ISO_PATH" .iso)"
OUT_DIR="${OUT_DIR%/}/${BASE_NAME}"
mkdir -p "$OUT_DIR"
SERIAL_LOG="${OUT_DIR}/serial.log"
QEMU_LOG="${OUT_DIR}/qemu.log"
QMP_LOG="${OUT_DIR}/qmp.log"
: >"$SERIAL_LOG"; : >"$QEMU_LOG"; : >"$QMP_LOG"
VALIDATION_DIR="${OUT_DIR}/.screen-validation"
mkdir -p "$VALIDATION_DIR"

REQUIRED_SHOTS=(
    01-desktop 02-menu-everyday
    env-01 env-02 env-03 env-04 env-05 env-06 env-07
    03-menu-search 04-menu-esc
)
for name in "${REQUIRED_SHOTS[@]}"; do
    rm -f "${OUT_DIR}/${name}.png" "${VALIDATION_DIR}/${name}.ppm"
done

# --- firmware (same split-OVMF rule as qemu-boot-test.sh) --------------------
FIRMWARE_ARGS=()
if [[ "$FIRMWARE" == uefi ]]; then
    OVMF_CODE=""; OVMF_VARS=""
    for pair in \
        "/usr/share/OVMF/OVMF_CODE_4M.fd:/usr/share/OVMF/OVMF_VARS_4M.fd" \
        "/usr/share/OVMF/OVMF_CODE.fd:/usr/share/OVMF/OVMF_VARS.fd" \
        "/usr/share/edk2/x64/OVMF_CODE.4m.fd:/usr/share/edk2/x64/OVMF_VARS.4m.fd" \
        "/usr/share/edk2/ovmf/OVMF_CODE.fd:/usr/share/edk2/ovmf/OVMF_VARS.fd"
    do
        code="${pair%%:*}"; vars="${pair##*:}"
        if [[ -f "$code" && -f "$vars" ]]; then OVMF_CODE="$code"; OVMF_VARS="$vars"; break; fi
    done
    if [[ -n "$OVMF_CODE" ]]; then
        VARS_COPY="${OUT_DIR}/OVMF_VARS.fd"
        cp -f "$OVMF_VARS" "$VARS_COPY"; chmod u+w "$VARS_COPY"
        FIRMWARE_ARGS=(
            -drive "if=pflash,format=raw,unit=0,readonly=on,file=${OVMF_CODE}"
            -drive "if=pflash,format=raw,unit=1,file=${VARS_COPY}"
        )
    else
        echo "no split OVMF firmware found; install the 'ovmf' package" >&2
        exit 2
    fi
fi

# --- QMP on loopback ----------------------------------------------------------
port_in_use() {
    ( exec 3<>"/dev/tcp/127.0.0.1/$1" ) >/dev/null 2>&1 && return 0
    return 1
}
QMP_PORT=0
for _ in $(seq 1 40); do
    c=$(( 56000 + RANDOM % 3000 ))
    port_in_use "$c" || { QMP_PORT="$c"; break; }
done
[[ "$QMP_PORT" != "0" ]] || { echo "no free QMP port" >&2; exit 2; }

qmp() (
    local command="$1" response
    exec 3<>"/dev/tcp/127.0.0.1/${QMP_PORT}" || {
        echo "cannot connect to QMP on port ${QMP_PORT}" >&2
        return 1
    }
    if ! IFS= read -r -t 5 -u 3 response; then
        exec 3<&-
        echo "timed out waiting for QMP greeting" >&2
        return 1
    fi
    printf '<< %s\n' "$response" >>"$QMP_LOG"
    printf '>> {"execute":"qmp_capabilities"}\n' >>"$QMP_LOG"
    printf '{"execute":"qmp_capabilities"}\r\n' >&3
    while IFS= read -r -t 5 -u 3 response; do
        printf '<< %s\n' "$response" >>"$QMP_LOG"
        if [[ "$response" == *'"error"'* ]]; then
            exec 3<&-
            echo "QMP capability negotiation failed: $response" >&2
            return 1
        fi
        [[ "$response" == *'"return"'* ]] && break
    done
    if [[ "$response" != *'"return"'* ]]; then
        exec 3<&-
        echo "timed out negotiating QMP capabilities" >&2
        return 1
    fi
    printf '>> %s\n' "$command" >>"$QMP_LOG"
    printf '%s\r\n' "$command" >&3
    while IFS= read -r -t 5 -u 3 response; do
        printf '<< %s\n' "$response" >>"$QMP_LOG"
        if [[ "$response" == *'"error"'* ]]; then
            exec 3<&-
            echo "QMP command failed: $response" >&2
            return 1
        fi
        if [[ "$response" == *'"return"'* ]]; then
            exec 3<&-
            return 0
        fi
    done
    exec 3<&-
    echo "timed out waiting for QMP command response" >&2
    return 1
)
shot() {  # shot <name>
    local ppm="${VALIDATION_DIR}/$1.ppm"
    local attempt stats lit colours
    for attempt in 1 2 3 4 5; do
        qmp "{\"execute\":\"screendump\",\"arguments\":{\"filename\":\"${ppm}\"}}"
        stats="$(python3 "$(dirname "$0")/ci/screen_stats.py" "$ppm")"
        lit="$(sed -n 's/^lit=\([0-9.]*\).*/\1/p' <<<"$stats")"
        colours="$(sed -n 's/.*colours=\([0-9]*\).*/\1/p' <<<"$stats")"
        if awk -v lit="${lit:-0}" -v colours="${colours:-0}" \
            'BEGIN { exit !(lit >= 0.1 && colours >= 8) }'; then
            break
        fi
        echo "${1}: frame not ready (attempt ${attempt}/5: ${stats}); retrying"
        sleep 2
    done
    python3 "$(dirname "$0")/ci/screen_stats.py" --write-png \
        "$ppm" "${OUT_DIR}/$1.png"
    echo "captured $1.png from QEMU PPM screendump"
}
key() {  # key <qcode> [hold-ms]
    local hold="${2:-150}"
    qmp "{\"execute\":\"send-key\",\"arguments\":{\"keys\":[{\"type\":\"qcode\",\"data\":\"$1\"}],\"hold-time\":$hold}}"
}
chord() {  # chord <key> [key...] — simultaneous press (menu shortcuts)
    local keys="" k
    for k in "$@"; do keys+="{\"type\":\"qcode\",\"data\":\"$k\"},"; done
    keys="${keys%,}"
    qmp "{\"execute\":\"send-key\",\"arguments\":{\"keys\":[$keys],\"hold-time\":200}}"
}
type_text() {  # type_text <string> — US-layout keys only
    local s="$1" i ch
    for (( i=0; i<${#s}; i++ )); do
        ch="${s:i:1}"
        case "$ch" in
            ' ') key spc ;;
            [a-z0-9]) key "$ch" ;;    # US layout: unshifted = lowercase/digit
            *)   key "shift-$ch" ;;    # digits/punct need shift on US layout
        esac
        sleep 0.05
    done
}

# --- boot ---------------------------------------------------------------------
QEMU_PID=""
cleanup() {
    [[ -n "$QEMU_PID" ]] && kill -0 "$QEMU_PID" 2>/dev/null && { kill -TERM "$QEMU_PID" 2>/dev/null || true; sleep 2; kill -KILL "$QEMU_PID" 2>/dev/null || true; }
    wait "$QEMU_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

ACCEL="tcg"
ACCEL_ARGS=(-accel tcg -cpu max)
if [[ -r /dev/kvm && -w /dev/kvm ]]; then
    ACCEL="kvm"
    ACCEL_ARGS=(-accel kvm -cpu host)
fi
if [[ -z "$TIMEOUT_SECONDS" ]]; then
    if [[ "$ACCEL" == kvm ]]; then TIMEOUT_SECONDS=600; else TIMEOUT_SECONDS=1800; fi
fi

timeout -k 10 "$(( TIMEOUT_SECONDS + 120 ))" qemu-system-x86_64 \
    -machine q35 "${ACCEL_ARGS[@]}" -m 4096 -smp 4 \
    -drive "file=${ISO_PATH},media=cdrom,if=none,id=gateos-iso" \
    -device ide-cd,drive=gateos-iso,bootindex=0 \
    -vga std -display none -monitor none \
    -serial "file:${SERIAL_LOG}" -device virtio-rng-pci -rtc base=utc -no-reboot \
    "${FIRMWARE_ARGS[@]}" \
    -qmp "tcp:127.0.0.1:${QMP_PORT},server=on,wait=off" \
    >>"$QEMU_LOG" 2>&1 &
QEMU_PID=$!
sleep 3
kill -0 "$QEMU_PID" 2>/dev/null || { echo "QEMU failed to start; see $QEMU_LOG" >&2; exit 3; }

# Wait for the readiness marker (same contract as qemu-boot-test.sh).
deadline=$(( $(date +%s) + TIMEOUT_SECONDS ))
while :; do
    if grep -q 'GATEOS-CI-OK' "$SERIAL_LOG" 2>/dev/null; then break; fi
    if grep -qE 'Kernel panic|Reached target .*emergency|emergency\.target' "$SERIAL_LOG" 2>/dev/null; then
        echo "boot failed; see $SERIAL_LOG" >&2; exit 20
    fi
    (( $(date +%s) < deadline )) || { echo "timeout waiting for GATEOS-CI-OK" >&2; exit 20; }
    sleep 5
done
echo "boot markers complete (${ACCEL})"

# The CI marker means the API and login session started; Plasma can still take
# tens of seconds to paint its first frame under TCG. Wait for a real desktop
# before recording the baseline or sending input.
sleep "${MENU_SETTLE:-12}"
DESKTOP_READY=0
for attempt in $(seq 1 "${DESKTOP_READY_ATTEMPTS:-36}"); do
    READY_PPM="${VALIDATION_DIR}/.desktop-ready.ppm"
    qmp "{\"execute\":\"screendump\",\"arguments\":{\"filename\":\"${READY_PPM}\"}}"
    READY_STATS="$(python3 "$(dirname "$0")/ci/screen_stats.py" "$READY_PPM")"
    READY_LIT="$(sed -n 's/^lit=\([0-9.]*\).*/\1/p' <<<"$READY_STATS")"
    READY_COLOURS="$(sed -n 's/.*colours=\([0-9]*\).*/\1/p' <<<"$READY_STATS")"
    if awk -v lit="${READY_LIT:-0}" -v colours="${READY_COLOURS:-0}" \
        'BEGIN { exit !(lit >= 1.0 && colours >= 16) }'; then
        DESKTOP_READY=1
        echo "desktop ready after ${attempt} probe(s): ${READY_STATS}"
        break
    fi
    echo "desktop not painted yet (${attempt}/${DESKTOP_READY_ATTEMPTS:-36}: ${READY_STATS})"
    sleep 5
done
[[ "$DESKTOP_READY" == 1 ]] || { echo "desktop did not render before timeout" >&2; exit 21; }

shot 01-desktop

# Open Gate Menu with the seeded global shortcut after Plasma is ready. Run 99
# showed that a hard-coded panel click hit an empty section of the default
# panel, so it changed only the cursor; the shortcut can target the registered
# applet regardless of its panel geometry. Earlier runs sent this shortcut
# before the session had painted, so this capture waits for a real desktop.
chord meta_l alt g
MENU_READY=0
for attempt in $(seq 1 "${MENU_READY_ATTEMPTS:-36}"); do
    MENU_PPM="${VALIDATION_DIR}/.menu-open.ppm"
    qmp "{\"execute\":\"screendump\",\"arguments\":{\"filename\":\"${MENU_PPM}\"}}"
    MENU_STATS="$(python3 "$(dirname "$0")/ci/screen_stats.py" "$MENU_PPM")"
    MENU_DIFF="$(python3 "$(dirname "$0")/ci/screen_stats.py" --diff \
        "${VALIDATION_DIR}/01-desktop.ppm" "$MENU_PPM" | sed -n 's/^changed=//p')"
    MENU_LIT="$(sed -n 's/^lit=\([0-9.]*\).*/\1/p' <<<"$MENU_STATS")"
    MENU_COLOURS="$(sed -n 's/.*colours=\([0-9]*\).*/\1/p' <<<"$MENU_STATS")"
    if awk -v lit="${MENU_LIT:-0}" -v colours="${MENU_COLOURS:-0}" \
        -v changed="${MENU_DIFF:-0}" \
        'BEGIN { exit !(lit >= 1.0 && colours >= 16 && changed >= 1.0) }'; then
        MENU_READY=1
        echo "Gate Menu changed the desktop after ${attempt} probe(s): ${MENU_STATS}, changed=${MENU_DIFF}%"
        break
    fi
    echo "Gate Menu not visible yet (${attempt}/${MENU_READY_ATTEMPTS:-36}: ${MENU_STATS}, changed=${MENU_DIFF:-0}%)"
    sleep 5
done
[[ "$MENU_READY" == 1 ]] || { echo "Gate Menu did not become visible after launcher activation" >&2; exit 21; }
shot 02-menu-everyday

# Browse each sidebar environment via Ctrl+Alt+<digit> (GateMenu.qml
# Keys.onPressed). Order = sidebar.entries order in menu.json.
for n in 1 2 3 4 5 6 7; do
    chord ctrl alt "$n"
    sleep "${ENV_SETTLE:-6}"
    shot "env-0${n}"
done
# Return to the default environment for the remaining shots.
chord ctrl alt 1
sleep "${ENV_SETTLE:-6}"

# Type a query into the (autofocused?) search field is NOT guaranteed — the
# menu focuses its root, not the search box. Tab to it is layout-dependent,
# so this step is best-effort: send a few Tabs then type, and keep the shot
# either way as evidence of whatever state results.
key tab 120; sleep 0.3; key tab 120; sleep 0.3
type_text "browser"
sleep 2
shot 03-menu-search

# Close with Esc.
key esc 120
sleep 2
shot 04-menu-esc

echo "validating required screenshot files and screen content"
if ! python3 "$(dirname "$0")/ci/validate_menu_screenshots.py" "$OUT_DIR" "$VALIDATION_DIR"; then
    echo "required menu screenshot validation failed; see $QMP_LOG and $OUT_DIR" >&2
    exit 21
fi

echo "done — shots in $OUT_DIR"
