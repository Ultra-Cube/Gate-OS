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
# Gate-OS unattended install proof.
#
# Phase 1 (install): boots the ISO under QEMU with a blank virtio qcow2 disk
#   and gateos.autoinstall=1 on the kernel command line. The live image then
#   runs /usr/lib/gateos/auto-install.sh, which partitions the disk, unpacks
#   the squashfs, installs GRUB, runs gateos-post-install and powers off.
#   This script waits for the GATEOS-INSTALL markers and for QEMU to exit.
# Phase 2 (boot): boots the DISK ONLY, with no ISO attached, and asserts the
#   installed system reaches GATEOS-BOOT: systemd, GATEOS-BOOT: gateos-api and
#   GATEOS-INSTALLED-OK.
#
# This proves the installed filesystem, the bootloader and the post-install
# hook. It does not drive the Calamares GUI. See docs/INSTALL-TEST.md.
#
# Install-phase markers (serial, in order)      exit when first one missing
#   GATEOS-INSTALL: start                        40
#   GATEOS-INSTALL: partitioned                  41
#   GATEOS-INSTALL: unpacked                     42
#   GATEOS-INSTALL: bootloader                   43
#   GATEOS-INSTALL: post-install                 44
#   GATEOS-INSTALL: done                         45
# Boot-phase markers (serial, in order)
#   GATEOS-BOOT: systemd                         50
#   GATEOS-BOOT: gateos-api                      51
#   GATEOS-INSTALLED-OK                          52
#
# Other exit codes:
#   0   install completed, installed system booted and reported all markers
#   2   usage error or missing prerequisite
#   3   QEMU failed to start
#   4   could not extract the kernel/initrd from the ISO
#   46  the installer reported 'GATEOS-INSTALL: failed <stage>: <reason>'
#   47  install finished ('done') but the guest did not power off
#   48  kernel panic during the install phase
#   49  casper could not find the live medium during the install phase
#   53  installed system: bootloader/firmware failure (no bootable device, grub rescue)
#   54  installed system: kernel panic
#   55  installed system: systemd dropped to emergency/rescue mode
#   56  installed system: initramfs could not mount the root filesystem
#
set -euo pipefail

SCRIPT_NAME="$(basename "$0")"

INSTALL_MARKERS=(
    'GATEOS-INSTALL: start'
    'GATEOS-INSTALL: partitioned'
    'GATEOS-INSTALL: unpacked'
    'GATEOS-INSTALL: bootloader'
    'GATEOS-INSTALL: post-install'
    'GATEOS-INSTALL: done'
)
INSTALL_CODES=(40 41 42 43 44 45)
INSTALL_STAGES=(
    'the live session never started the scripted installer (gateos-auto-install.service not enabled, or the guard refused)'
    'partitioning or formatting the disk failed'
    'unpacking filesystem.squashfs failed'
    'installing GRUB into the target failed'
    'gateos-post-install failed in the target chroot'
    'the installer did not finish'
)
BOOT_MARKERS=(
    'GATEOS-BOOT: systemd'
    'GATEOS-BOOT: gateos-api'
    'GATEOS-INSTALLED-OK'
)
BOOT_CODES=(50 51 52)
BOOT_STAGES=(
    'the installed system did not reach systemd (bootloader, kernel or initramfs stage)'
    'gateos-api.service did not become active on the installed system'
    'the installed-system marker service did not report overall success'
)

EXIT_USAGE=2
EXIT_QEMU_START=3
EXIT_NO_KERNEL=4
EXIT_INSTALL_FAILED=46
EXIT_NO_POWEROFF=47
EXIT_INSTALL_PANIC=48
EXIT_INSTALL_NO_MEDIUM=49
EXIT_BOOT_BOOTLOADER=53
EXIT_BOOT_PANIC=54
EXIT_BOOT_EMERGENCY=55
EXIT_BOOT_NOROOT=56

DISK_SERIAL="GATEOSTEST"   # must match REQUIRED_DISK_SERIAL in auto-install.conf

ISO_PATH=""
FIRMWARE="bios"
RAM_MIB="${QEMU_INSTALL_RAM:-4096}"
SMP="${QEMU_INSTALL_SMP:-4}"
DISK_SIZE="${QEMU_INSTALL_DISK_SIZE:-20G}"
OUT_DIR="${QEMU_INSTALL_OUTPUT_DIR:-dist/qemu-install}"
INSTALL_TIMEOUT="${QEMU_INSTALL_TIMEOUT:-}"
BOOT_TIMEOUT="${QEMU_INSTALL_BOOT_TIMEOUT:-}"
FORCE_TCG="${QEMU_INSTALL_FORCE_TCG:-false}"
POLL_INTERVAL="${QEMU_INSTALL_POLL_INTERVAL:-5}"
KEEP_DISK="false"

# The install phase unpacks several GiB, the boot phase boots a full Plasma
# system; TCG is an order of magnitude slower than KVM.
DEFAULT_INSTALL_TIMEOUT_KVM=1800
DEFAULT_INSTALL_TIMEOUT_TCG=5400
DEFAULT_BOOT_TIMEOUT_KVM=900
DEFAULT_BOOT_TIMEOUT_TCG=3000
POWEROFF_GRACE=180

usage() {
    cat <<USAGE
${SCRIPT_NAME} - prove that Gate-OS installs to disk and boots from it.

Usage:
  ${SCRIPT_NAME} [options] <path-to-iso>

Options:
  --bios                 Install and boot with SeaBIOS (default).
  --uefi                 Install and boot with OVMF (split CODE + writable VARS copy).
  --install-timeout SEC  Deadline for the install phase.
                         Default: ${DEFAULT_INSTALL_TIMEOUT_KVM} with KVM, ${DEFAULT_INSTALL_TIMEOUT_TCG} with TCG.
  --boot-timeout SEC     Deadline for booting the installed disk.
                         Default: ${DEFAULT_BOOT_TIMEOUT_KVM} with KVM, ${DEFAULT_BOOT_TIMEOUT_TCG} with TCG.
  --ram MIB              Guest memory in MiB (default ${RAM_MIB}).
  --smp N                Guest vCPUs (default ${SMP}).
  --disk-size SIZE       Virtual size of the target disk (default ${DISK_SIZE}, min 8G).
  --out DIR              Artifact directory (default ${OUT_DIR}).
  --keep-disk            Keep the qcow2 target disk after the run.
  --no-kvm               Force TCG even when /dev/kvm is usable.
  -h, --help             Show this help.

Environment overrides:
  QEMU_INSTALL_RAM, QEMU_INSTALL_SMP, QEMU_INSTALL_DISK_SIZE,
  QEMU_INSTALL_OUTPUT_DIR, QEMU_INSTALL_TIMEOUT, QEMU_INSTALL_BOOT_TIMEOUT,
  QEMU_INSTALL_FORCE_TCG, QEMU_INSTALL_POLL_INTERVAL

Artifacts (in the output directory):
  <iso>.<fw>.install.serial.log   install phase serial console
  <iso>.<fw>.boot.serial.log      installed-system boot serial console
  <iso>.<fw>.*.qemu.log           QEMU stdout/stderr per phase
  <iso>.<fw>.*.screen.png         QMP screendump per phase (.ppm on older QEMU)
  <iso>.<fw>.summary.txt          marker tables and verdict

Exit codes: see docs/INSTALL-TEST.md.
USAGE
}

log()  { printf '[qemu-install] %s\n' "$*"; }
warn() { printf '[qemu-install] WARNING: %s\n' "$*" >&2; }
die()  { printf '[qemu-install] ERROR: %s\n' "$*" >&2; exit "${2:-1}"; }

# ---------------------------------------------------------------------------
# Arguments
# ---------------------------------------------------------------------------
while [[ $# -gt 0 ]]; do
    case "$1" in
        --uefi)  FIRMWARE="uefi"; shift ;;
        --bios)  FIRMWARE="bios"; shift ;;
        --install-timeout) [[ $# -ge 2 ]] || die "--install-timeout needs a value" "$EXIT_USAGE"
                           INSTALL_TIMEOUT="$2"; shift 2 ;;
        --boot-timeout)    [[ $# -ge 2 ]] || die "--boot-timeout needs a value" "$EXIT_USAGE"
                           BOOT_TIMEOUT="$2"; shift 2 ;;
        --ram)       [[ $# -ge 2 ]] || die "--ram needs a value" "$EXIT_USAGE"
                     RAM_MIB="$2"; shift 2 ;;
        --smp)       [[ $# -ge 2 ]] || die "--smp needs a value" "$EXIT_USAGE"
                     SMP="$2"; shift 2 ;;
        --disk-size) [[ $# -ge 2 ]] || die "--disk-size needs a value" "$EXIT_USAGE"
                     DISK_SIZE="$2"; shift 2 ;;
        --out)       [[ $# -ge 2 ]] || die "--out needs a value" "$EXIT_USAGE"
                     OUT_DIR="$2"; shift 2 ;;
        --keep-disk) KEEP_DISK="true"; shift ;;
        --no-kvm)    FORCE_TCG="true"; shift ;;
        -h|--help)   usage; exit 0 ;;
        --)          shift; break ;;
        -*)          usage >&2; die "unknown option: $1" "$EXIT_USAGE" ;;
        *)           [[ -z "$ISO_PATH" ]] || die "unexpected argument: $1" "$EXIT_USAGE"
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
[[ "$DISK_SIZE" =~ ^[0-9]+[GM]$ ]] || die "--disk-size must look like 20G" "$EXIT_USAGE"
for tool in qemu-system-x86_64 qemu-img timeout; do
    command -v "$tool" >/dev/null 2>&1 || die "$tool not found" "$EXIT_USAGE"
done

# ---------------------------------------------------------------------------
# Accelerator
# ---------------------------------------------------------------------------
ACCEL_ARGS=()
if [[ "$FORCE_TCG" != "true" && -r /dev/kvm && -w /dev/kvm ]]; then
    ACCEL="kvm"
    ACCEL_ARGS=(-accel kvm -cpu host)
    : "${INSTALL_TIMEOUT:=$DEFAULT_INSTALL_TIMEOUT_KVM}"
    : "${BOOT_TIMEOUT:=$DEFAULT_BOOT_TIMEOUT_KVM}"
else
    ACCEL="tcg"
    ACCEL_ARGS=(-accel tcg -cpu max)
    : "${INSTALL_TIMEOUT:=$DEFAULT_INSTALL_TIMEOUT_TCG}"
    : "${BOOT_TIMEOUT:=$DEFAULT_BOOT_TIMEOUT_TCG}"
fi
[[ "$INSTALL_TIMEOUT" =~ ^[0-9]+$ ]] || die "--install-timeout must be an integer" "$EXIT_USAGE"
[[ "$BOOT_TIMEOUT" =~ ^[0-9]+$ ]] || die "--boot-timeout must be an integer" "$EXIT_USAGE"

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
mkdir -p "$OUT_DIR"
OUT_DIR="$(cd "$OUT_DIR" && pwd)"
ISO_PATH="$(cd "$(dirname "$ISO_PATH")" && pwd)/$(basename "$ISO_PATH")"
BASE="$OUT_DIR/$(basename "$ISO_PATH").${FIRMWARE}"
DISK_IMG="${BASE}.disk.qcow2"
KERNEL_FILE="${BASE}.vmlinuz"
INITRD_FILE="${BASE}.initrd"
SUMMARY="${BASE}.summary.txt"
VARS_COPY="${BASE}.OVMF_VARS.fd"

# Per-phase variables, set by start_phase.
PHASE=""
SERIAL_LOG=""
QEMU_LOG=""
QMP_LOG=""
SCREEN_PNG=""
SCREEN_PPM=""
QMP_PORT=0
QEMU_PID=""

# ---------------------------------------------------------------------------
# Firmware: OVMF split code/vars pair, never `-bios OVMF_CODE.fd`.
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
    [[ -n "$OVMF_CODE" ]] || die "no split OVMF firmware found; install the 'ovmf' package" "$EXIT_USAGE"
    # One writable VARS copy is shared by both phases, like a real machine's NVRAM.
    cp -f "$OVMF_VARS" "$VARS_COPY"
    chmod u+w "$VARS_COPY"
    FIRMWARE_ARGS=(
        -drive "if=pflash,format=raw,unit=0,readonly=on,file=${OVMF_CODE}"
        -drive "if=pflash,format=raw,unit=1,file=${VARS_COPY}"
    )
    log "UEFI firmware: ${OVMF_CODE} + writable copy of $(basename "$OVMF_VARS")"
fi

# ---------------------------------------------------------------------------
# QMP / screendump (same approach as qemu-boot-test.sh)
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

pick_qmp_port() {
    QMP_PORT=0
    local candidate
    for _ in $(seq 1 40); do
        candidate=$(( 55000 + RANDOM % 4000 ))
        if ! port_in_use "$candidate"; then
            QMP_PORT="$candidate"
            return
        fi
    done
    warn "could not find a free QMP port; continuing without screendump support"
}

qmp_send() {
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
    kill -0 "$QEMU_PID" 2>/dev/null || return 1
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

# ---------------------------------------------------------------------------
# QEMU lifecycle
# ---------------------------------------------------------------------------
stop_qemu() {
    if [[ -n "$QEMU_PID" ]] && kill -0 "$QEMU_PID" 2>/dev/null; then
        kill -TERM "$QEMU_PID" 2>/dev/null || true
        for _ in $(seq 1 20); do
            kill -0 "$QEMU_PID" 2>/dev/null || break
            sleep 0.5
        done
        kill -0 "$QEMU_PID" 2>/dev/null && kill -KILL "$QEMU_PID" 2>/dev/null || true
    fi
    if [[ -n "$QEMU_PID" ]]; then
        wait "$QEMU_PID" 2>/dev/null || true
    fi
    QEMU_PID=""
}

cleanup() {
    stop_qemu
    if [[ "$KEEP_DISK" != "true" ]]; then
        rm -f "$DISK_IMG" "$KERNEL_FILE" "$INITRD_FILE"
    fi
}
trap cleanup EXIT INT TERM

# start_phase <name> <timeout> <extra qemu args...>
start_phase() {
    PHASE="$1"; local timeout_s="$2"; shift 2
    SERIAL_LOG="${BASE}.${PHASE}.serial.log"
    QEMU_LOG="${BASE}.${PHASE}.qemu.log"
    QMP_LOG="${BASE}.${PHASE}.qmp.log"
    SCREEN_PNG="${BASE}.${PHASE}.screen.png"
    SCREEN_PPM="${BASE}.${PHASE}.screen.ppm"
    : >"$SERIAL_LOG"; : >"$QEMU_LOG"; : >"$QMP_LOG"
    rm -f "$SCREEN_PNG" "$SCREEN_PPM"
    pick_qmp_port

    # -kernel claims boot index 0 for itself, so the disk may only carry a
    # bootindex in the disk-only boot phase. QEMU refuses to start otherwise:
    # "The bootindex 0 has already been used".
    local DISK_BOOTINDEX=""
    [[ "$PHASE" == "boot" ]] && DISK_BOOTINDEX=",bootindex=0"

    local args=(
        -machine q35
        "${ACCEL_ARGS[@]}"
        -m "$RAM_MIB"
        -smp "$SMP"
        -drive "file=${DISK_IMG},format=qcow2,if=none,id=gateos-disk"
        -device "virtio-blk-pci,drive=gateos-disk,serial=${DISK_SERIAL}${DISK_BOOTINDEX}"
        -vga std
        -display none
        -monitor none
        -serial "file:${SERIAL_LOG}"
        -device virtio-rng-pci
        -rtc base=utc
        -no-reboot
    )
    if [[ ${#FIRMWARE_ARGS[@]} -gt 0 ]]; then args+=("${FIRMWARE_ARGS[@]}"); fi
    if [[ "$QMP_PORT" != "0" ]]; then
        args+=(-qmp "tcp:127.0.0.1:${QMP_PORT},server=on,wait=off")
    fi
    args+=("$@")

    log "phase      : $PHASE (deadline ${timeout_s}s, ${ACCEL}, ${FIRMWARE})"
    log "serial log : $SERIAL_LOG"
    printf '[qemu-install] command : qemu-system-x86_64 %s\n' "${args[*]}"

    timeout -k 10 "$(( timeout_s + POWEROFF_GRACE + 60 ))" qemu-system-x86_64 "${args[@]}" \
        >>"$QEMU_LOG" 2>&1 &
    QEMU_PID=$!
    sleep 3
    if ! kill -0 "$QEMU_PID" 2>/dev/null; then
        wait "$QEMU_PID" 2>/dev/null || true
        QEMU_PID=""
        if [[ ! -s "$SERIAL_LOG" ]]; then
            warn "QEMU exited within 3 seconds and wrote no serial output"
            sed 's/^/[qemu] /' "$QEMU_LOG" >&2 || true
            # QEMU's own error is the only diagnostic for this failure, and the
            # step log needs a token to read; annotations do not.
            if [[ -n "${GITHUB_ACTIONS:-}" ]]; then
                tail -5 "$QEMU_LOG" | tr -d '\r' | while IFS= read -r qline; do
                    printf '::error title=qemu %s::%s\n' "$PHASE" "$(printf '%s' "$qline" | cut -c1-380)"
                done
            fi
            write_summary "FAIL (QEMU failed to start: $(tail -1 "$QEMU_LOG" | tr -d '\r' | cut -c1-160))" "$EXIT_QEMU_START"
            exit "$EXIT_QEMU_START"
        fi
    fi
}

# ---------------------------------------------------------------------------
# Marker / fatal-pattern helpers
# ---------------------------------------------------------------------------
# count_markers <log> <marker>...  -> ordered-subsequence match count
count_markers() {
    local logf="$1"; shift
    local spec
    spec="$(IFS='|'; printf '%s' "$*")"
    awk -v spec="$spec" '
        BEGIN { n = split(spec, M, "|"); i = 1 }
        { while (i <= n && index($0, M[i]) > 0) i++ }
        END { print i - 1 }
    ' "$logf" 2>/dev/null || printf '0'
}

install_fatal_code() {
    if grep -q 'GATEOS-INSTALL: failed' "$SERIAL_LOG" 2>/dev/null; then
        printf '%s' "$EXIT_INSTALL_FAILED"; return
    fi
    if grep -qE 'Kernel panic - not syncing|Kernel panic' "$SERIAL_LOG" 2>/dev/null; then
        printf '%s' "$EXIT_INSTALL_PANIC"; return
    fi
    if grep -qE 'Unable to find a medium containing a live file system|Can not mount /dev/.* on /cdrom' \
        "$SERIAL_LOG" 2>/dev/null; then
        printf '%s' "$EXIT_INSTALL_NO_MEDIUM"; return
    fi
}

boot_fatal_code() {
    if grep -qE 'Kernel panic - not syncing|Kernel panic' "$SERIAL_LOG" 2>/dev/null; then
        printf '%s' "$EXIT_BOOT_PANIC"; return
    fi
    if grep -qE 'Gave up waiting for root|ALERT! +(/dev|UUID|LABEL).* does not exist|Cannot open root device' \
        "$SERIAL_LOG" 2>/dev/null; then
        printf '%s' "$EXIT_BOOT_NOROOT"; return
    fi
    if grep -qE 'You are in emergency mode|Entering emergency mode|Reached target .*(Emergency|Rescue)|emergency\.target' \
        "$SERIAL_LOG" 2>/dev/null; then
        printf '%s' "$EXIT_BOOT_EMERGENCY"; return
    fi
    # No "BdsDxe: failed to load" here: OVMF prints it for each skipped boot
    # option (PXE, shell) before it reaches the disk.
    if grep -qE 'No bootable device|grub rescue>|error: no such partition|error: unknown filesystem|Boot Failed|Operating system not found|Entering rescue mode' \
        "$SERIAL_LOG" 2>/dev/null; then
        printf '%s' "$EXIT_BOOT_BOOTLOADER"; return
    fi
}

fatal_label() {
    case "$1" in
        "$EXIT_INSTALL_FAILED")    printf 'installer reported a failure' ;;
        "$EXIT_INSTALL_PANIC")     printf 'kernel panic during install' ;;
        "$EXIT_INSTALL_NO_MEDIUM") printf 'casper could not find the live medium' ;;
        "$EXIT_BOOT_PANIC")        printf 'kernel panic on the installed system' ;;
        "$EXIT_BOOT_NOROOT")       printf 'initramfs could not mount the root filesystem' ;;
        "$EXIT_BOOT_EMERGENCY")    printf 'systemd dropped to emergency/rescue mode' ;;
        "$EXIT_BOOT_BOOTLOADER")   printf 'bootloader or firmware failure' ;;
        *)                         printf 'unknown fatal condition' ;;
    esac
}

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
INSTALL_MATCHED=0
BOOT_MATCHED=-1     # -1: boot phase not reached
RUN_START=$SECONDS

print_table() {
    local matched="$1" name="$2"
    local -n _m="$3" _c="$4" _s="$5"
    local i
    printf '\n%s markers:\n' "$name"
    for i in "${!_m[@]}"; do
        if (( matched < 0 )); then
            printf '  [not run] %s\n' "${_m[$i]}"
        elif (( i < matched )); then
            printf '  [ok]      %s\n' "${_m[$i]}"
        else
            printf '  [MISSING] %-32s exit %s - %s\n' "${_m[$i]}" "${_c[$i]}" "${_s[$i]}"
        fi
    done
}

write_summary() {
    local verdict="$1" code="$2"
    {
        printf 'Gate-OS install proof\n'
        printf '=====================\n'
        printf 'iso         : %s\n' "$(basename "$ISO_PATH")"
        printf 'firmware    : %s\n' "$FIRMWARE"
        printf 'accelerator : %s\n' "$ACCEL"
        printf 'disk        : %s virtio qcow2\n' "$DISK_SIZE"
        printf 'elapsed     : %ss\n' "$(( SECONDS - RUN_START ))"
        printf 'verdict     : %s (exit %s)\n' "$verdict" "$code"
        print_table "$INSTALL_MATCHED" 'install' INSTALL_MARKERS INSTALL_CODES INSTALL_STAGES
        print_table "$BOOT_MATCHED" 'installed boot' BOOT_MARKERS BOOT_CODES BOOT_STAGES
    } >"$SUMMARY"
    cat "$SUMMARY"
}

finish_fail() {
    # finish_fail <verdict> <code>
    screendump || true
    write_summary "$1" "$2"
    log "serial log: $SERIAL_LOG"
    exit "$2"
}

# ---------------------------------------------------------------------------
# monitor: poll one phase until all its markers are seen, a fatal pattern
# appears, QEMU exits early, or the deadline passes.
# Sets MON_RESULT (ok|fatal|exited|timeout), MON_MATCHED, MON_CODE.
# ---------------------------------------------------------------------------
monitor() {
    local timeout_s="$1" fatal_fn="$2"; shift 2
    local -n _markers="$1" _codes="$2"
    local deadline=$(( SECONDS + timeout_s )) last=-1 n code
    MON_RESULT="timeout"; MON_MATCHED=0; MON_CODE=0
    while (( SECONDS < deadline )); do
        n="$(count_markers "$SERIAL_LOG" "${_markers[@]}")"
        MON_MATCHED="$n"
        if (( n > last )); then
            last="$n"
            if (( n > 0 )); then
                log "progress: ${n}/${#_markers[@]} - last seen '${_markers[$((n - 1))]}' (t+$(( SECONDS - RUN_START ))s)"
            fi
        fi
        if (( n >= ${#_markers[@]} )); then MON_RESULT="ok"; return; fi
        code="$($fatal_fn)"
        if [[ -n "$code" ]]; then MON_RESULT="fatal"; MON_CODE="$code"; return; fi
        if [[ -z "$QEMU_PID" ]] || ! kill -0 "$QEMU_PID" 2>/dev/null; then
            sleep "$POLL_INTERVAL"
            n="$(count_markers "$SERIAL_LOG" "${_markers[@]}")"; MON_MATCHED="$n"
            if (( n >= ${#_markers[@]} )); then MON_RESULT="ok"; return; fi
            code="$($fatal_fn)"
            if [[ -n "$code" ]]; then MON_RESULT="fatal"; MON_CODE="$code"; return; fi
            MON_RESULT="exited"; MON_CODE="${_codes[$n]}"; return
        fi
        sleep "$POLL_INTERVAL"
    done
    n="$(count_markers "$SERIAL_LOG" "${_markers[@]}")"; MON_MATCHED="$n"
    if (( n >= ${#_markers[@]} )); then MON_RESULT="ok"; return; fi
    code="$($fatal_fn)"
    if [[ -n "$code" ]]; then MON_RESULT="fatal"; MON_CODE="$code"; return; fi
    MON_CODE="${_codes[$n]}"
}

# ---------------------------------------------------------------------------
# Prepare: blank disk, kernel + initrd from the ISO
# ---------------------------------------------------------------------------
log "ISO        : $ISO_PATH"
log "firmware   : $FIRMWARE"
log "accelerator: $ACCEL"
log "target disk: $DISK_IMG ($DISK_SIZE, serial $DISK_SERIAL)"

rm -f "$DISK_IMG"
qemu-img create -f qcow2 "$DISK_IMG" "$DISK_SIZE" >/dev/null \
    || die "qemu-img could not create $DISK_IMG" "$EXIT_USAGE"

# The ISO's own bootloader menu has no gateos.autoinstall=1 entry (and must
# not get one), so the install phase boots the ISO's kernel and initrd
# directly with the extra parameter. Booting through the bootloader is what
# qemu-boot-test.sh already proves.
extract_from_iso() {
    # extract_from_iso <path-in-iso> <dest>
    local src="$1" dest="$2"
    rm -f "$dest"
    if command -v xorriso >/dev/null 2>&1; then
        xorriso -osirrox on -indev "$ISO_PATH" -extract "$src" "$dest" >/dev/null 2>&1 || true
    fi
    if [[ ! -s "$dest" ]] && command -v bsdtar >/dev/null 2>&1; then
        bsdtar -xOf "$ISO_PATH" "${src#/}" >"$dest" 2>/dev/null || true
    fi
    if [[ ! -s "$dest" ]] && command -v 7z >/dev/null 2>&1; then
        local tmp
        tmp="$(mktemp -d)"
        7z x -y -o"$tmp" "$ISO_PATH" "${src#/}" >/dev/null 2>&1 || true
        [[ -f "$tmp/${src#/}" ]] && cp -f "$tmp/${src#/}" "$dest"
        rm -rf "$tmp"
    fi
    [[ -s "$dest" ]]
}

# live-build's Ubuntu mode names the kernel and initrd with the kernel
# version (casper/vmlinuz-6.8.0-NN-generic, casper/initrd.img-6.8.0-NN-generic),
# so the real names are read from the ISO's directory listing rather than
# guessed. The unversioned names stay as fallbacks for other layouts.
CANDIDATES=()
if command -v xorriso >/dev/null 2>&1; then
    listing="$(xorriso -indev "$ISO_PATH" -find /casper -type f 2>/dev/null | tr -d "'" || true)"
    kernel_path="$(printf '%s\n' "$listing" | grep -E '^/casper/vmlinuz(-[^/]+)?$' | sort | tail -1 || true)"
    if [[ -n "$kernel_path" ]]; then
        suffix="${kernel_path#/casper/vmlinuz}"
        for initrd_path in "/casper/initrd.img${suffix}" "/casper/initrd${suffix}" /casper/initrd.img /casper/initrd; do
            if printf '%s\n' "$listing" | grep -qxF "$initrd_path"; then
                CANDIDATES+=("${kernel_path}:${initrd_path}")
                break
            fi
        done
    fi
    log "kernel discovered in ISO: ${kernel_path:-none}"
fi
CANDIDATES+=("/casper/vmlinuz:/casper/initrd" "/casper/vmlinuz:/casper/initrd.lz" "/live/vmlinuz:/live/initrd.img")

extracted=0
for pair in "${CANDIDATES[@]}"; do
    k="${pair%%:*}"; i="${pair##*:}"
    if extract_from_iso "$k" "$KERNEL_FILE" && extract_from_iso "$i" "$INITRD_FILE"; then
        log "extracted ${k} and ${i} from the ISO"
        extracted=1
        break
    fi
done
if (( extracted == 0 )); then
    write_summary "FAIL (could not extract kernel/initrd from the ISO; need xorriso, bsdtar or 7z)" "$EXIT_NO_KERNEL"
    die "could not extract kernel/initrd from $ISO_PATH (need xorriso, bsdtar or 7z)" "$EXIT_NO_KERNEL"
fi

# ---------------------------------------------------------------------------
# Phase 1: install
# ---------------------------------------------------------------------------
CMDLINE="boot=casper ignore_uuid console=tty0 console=ttyS0,115200 systemd.show_status=1 gateos.autoinstall=1"
start_phase install "$INSTALL_TIMEOUT" \
    -drive "file=${ISO_PATH},media=cdrom,if=none,id=gateos-iso,readonly=on" \
    -device ide-cd,drive=gateos-iso \
    -kernel "$KERNEL_FILE" -initrd "$INITRD_FILE" -append "$CMDLINE"

monitor "$INSTALL_TIMEOUT" install_fatal_code INSTALL_MARKERS INSTALL_CODES
INSTALL_MATCHED="$MON_MATCHED"
case "$MON_RESULT" in
    ok) ;;
    fatal)
        warn "fatal condition: $(fatal_label "$MON_CODE")"
        grep 'GATEOS-INSTALL: failed' "$SERIAL_LOG" 2>/dev/null | head -3 | sed 's/^/[serial] /' >&2 || true
        finish_fail "FAIL install ($(fatal_label "$MON_CODE"))" "$MON_CODE" ;;
    exited)
        warn "guest exited with ${INSTALL_MATCHED}/${#INSTALL_MARKERS[@]} install markers"
        warn "install broke at: ${INSTALL_STAGES[$INSTALL_MATCHED]}"
        finish_fail "FAIL install (guest exited early)" "$MON_CODE" ;;
    *)
        warn "install timed out after ${INSTALL_TIMEOUT}s with ${INSTALL_MATCHED}/${#INSTALL_MARKERS[@]} markers"
        warn "install broke at: ${INSTALL_STAGES[$INSTALL_MATCHED]}"
        finish_fail "FAIL install (timeout)" "$MON_CODE" ;;
esac
log "install markers complete; waiting up to ${POWEROFF_GRACE}s for the guest to power off"

waited=0
while [[ -n "$QEMU_PID" ]] && kill -0 "$QEMU_PID" 2>/dev/null && (( waited < POWEROFF_GRACE )); do
    sleep 2
    waited=$(( waited + 2 ))
done
if [[ -n "$QEMU_PID" ]] && kill -0 "$QEMU_PID" 2>/dev/null; then
    warn "guest did not power off ${POWEROFF_GRACE}s after 'GATEOS-INSTALL: done'"
    finish_fail "FAIL install (no poweroff)" "$EXIT_NO_POWEROFF"
fi
stop_qemu
log "installer finished and the guest powered off"

# ---------------------------------------------------------------------------
# Phase 2: boot the installed disk, with no ISO and no -kernel
# ---------------------------------------------------------------------------
BOOT_MATCHED=0
start_phase boot "$BOOT_TIMEOUT"

monitor "$BOOT_TIMEOUT" boot_fatal_code BOOT_MARKERS BOOT_CODES
BOOT_MATCHED="$MON_MATCHED"
case "$MON_RESULT" in
    ok)
        log "installed system reported all ${#BOOT_MARKERS[@]} markers after $(( SECONDS - RUN_START ))s"
        screendump || true
        write_summary "PASS" 0
        log "serial log: $SERIAL_LOG"
        exit 0 ;;
    fatal)
        warn "fatal condition: $(fatal_label "$MON_CODE")"
        warn "boot broke at: ${BOOT_STAGES[$BOOT_MATCHED]}"
        finish_fail "FAIL boot ($(fatal_label "$MON_CODE"))" "$MON_CODE" ;;
    exited)
        warn "installed system exited with ${BOOT_MATCHED}/${#BOOT_MARKERS[@]} markers"
        warn "boot broke at: ${BOOT_STAGES[$BOOT_MATCHED]}"
        finish_fail "FAIL boot (guest exited early)" "$MON_CODE" ;;
    *)
        warn "boot timed out after ${BOOT_TIMEOUT}s with ${BOOT_MATCHED}/${#BOOT_MARKERS[@]} markers"
        warn "boot broke at: ${BOOT_STAGES[$BOOT_MATCHED]}"
        finish_fail "FAIL boot (timeout)" "$MON_CODE" ;;
esac
