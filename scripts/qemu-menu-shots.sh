#!/usr/bin/env bash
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
# Usage:  scripts/qemu-menu-shots.sh <iso> [--out dir] [--timeout seconds]
# Exit:   0 all shots captured, 2 usage/prereq, 3 QEMU failed to start,
#         20 boot markers never completed (same meaning as qemu-boot-test).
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
TIMEOUT_SECONDS=420
while [[ $# -gt 0 ]]; do
    case "$1" in
        --out) OUT_DIR="$2"; shift 2 ;;
        --timeout) TIMEOUT_SECONDS="$2"; shift 2 ;;
        *) usage ;;
    esac
done

for tool in qemu-system-x86_64 timeout; do
    command -v "$tool" >/dev/null 2>&1 || { echo "missing prerequisite: $tool" >&2; exit 2; }
done

BASE_NAME="$(basename "$ISO_PATH" .iso)"
OUT_DIR="${OUT_DIR%/}/${BASE_NAME}"
mkdir -p "$OUT_DIR"
SERIAL_LOG="${OUT_DIR}/serial.log"
QEMU_LOG="${OUT_DIR}/qemu.log"
QMP_LOG="${OUT_DIR}/qmp.log"
: >"$SERIAL_LOG"; : >"$QEMU_LOG"; : >"$QMP_LOG"

# --- firmware (same split-OVMF rule as qemu-boot-test.sh) --------------------
FIRMWARE_ARGS=()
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
    echo "no split OVMF firmware found; install the 'ovmf' package" >&2; exit 2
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

qmp() {
    ( exec 3<>"/dev/tcp/127.0.0.1/${QMP_PORT}" || exit 1
      printf '{"execute":"qmp_capabilities"}\n' >&3
      for cmd in "$@"; do printf '%s\n' "$cmd" >&3; done
      timeout 10 cat <&3 || true
    ) >>"$QMP_LOG" 2>&1
}
shot() {  # shot <name>
    qmp "{\"execute\":\"screendump\",\"arguments\":{\"filename\":\"${OUT_DIR}/$1.png\",\"format\":\"png\"}}"
    [[ -s "${OUT_DIR}/$1.png" ]] && echo "captured $1.png" || echo "WARN: $1.png empty/missing"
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
ACCEL_ARGS=(-accel tcg)
if [[ -w /dev/kvm ]]; then ACCEL="kvm"; ACCEL_ARGS=(-accel kvm); fi

timeout -k 10 "$(( TIMEOUT_SECONDS + 120 ))" qemu-system-x86_64 \
    -machine q35 "${ACCEL_ARGS[@]}" -m 2048 -smp 2 \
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

# Let the desktop settle, then run the shot list.
sleep "${MENU_SETTLE:-12}"

shot 01-desktop

# Open the Gate Menu (Meta+Alt+G, seeded by gate-menu-seed.sh).
chord meta_l alt g
sleep "${MENU_OPEN_SETTLE:-12}"
shot 02-menu-everyday

# Browse each sidebar environment via Ctrl+Alt+<digit> (GateMenu.qml
# Keys.onPressed). Order = sidebar.entries order in menu.json.
for n in 1 2 3 4 5 6 7; do
    chord ctrl_l alt "$n"
    sleep "${ENV_SETTLE:-6}"
    shot "env-0${n}"
done
# Return to the default environment for the remaining shots.
chord ctrl_l alt 1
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

echo "done — shots in $OUT_DIR"
