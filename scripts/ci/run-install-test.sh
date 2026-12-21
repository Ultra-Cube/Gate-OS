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

# CI entry point for the install proof.
#
# Usage: scripts/ci/run-install-test.sh <iso> [bios|uefi|both]
#
# Runs scripts/qemu-install-test.sh for the requested firmware(s) and keeps
# going after a failure so one firmware's log does not hide the other's. The
# exit code is the first non-zero code from the runs (0 when all passed).
# Artifacts land in dist/qemu-install (override with QEMU_INSTALL_OUTPUT_DIR).
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEST="$HERE/../qemu-install-test.sh"

ISO="${1:-}"
MODE="${2:-both}"
[[ -n "$ISO" && -f "$ISO" ]] || { printf 'usage: %s <iso> [bios|uefi|both]\n' "$0" >&2; exit 2; }

case "$MODE" in
    bios) FIRMWARES=(bios) ;;
    uefi) FIRMWARES=(uefi) ;;
    both) FIRMWARES=(bios uefi) ;;
    *)    printf 'unknown mode: %s\n' "$MODE" >&2; exit 2 ;;
esac

RESULT=0
for fw in "${FIRMWARES[@]}"; do
    printf '::group::install test (%s)\n' "$fw"
    bash "$TEST" "--$fw" "$ISO"
    rc=$?
    printf '::endgroup::\n'
    printf 'install test (%s): exit %s\n' "$fw" "$rc"
    if [[ "$rc" -ne 0 && "$RESULT" -eq 0 ]]; then
        RESULT="$rc"
    fi
done
exit "$RESULT"
