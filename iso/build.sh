#!/usr/bin/env bash
# Gate-OS ISO build — Phase I1 (live-build)
#
# Builds a bootable hybrid ISO with a KDE Plasma live session and the
# gateos-manager package preinstalled. Run on Ubuntu 24.04 (or the
# gateos-re container) with root privileges.
#
# Usage:
#   sudo bash iso/build.sh [--output DIR] [--dry-run]
#
# What it does:
#   1. Copies iso/{auto,config} into a scratch build dir.
#   2. Injects the gateos_manager source into includes.chroot/opt/gateos-src
#      (consumed by config/hooks/normal/0100-gateos-manager.chroot).
#   3. Ensures live-build is installed.
#   4. Runs `lb build` and moves the resulting ISO to --output.
set -euo pipefail

ISO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${ISO_DIR}/.." && pwd)"
BUILD_DIR="${BUILD_DIR:-/tmp/gateos-lb-build}"
OUTPUT_DIR="${OUTPUT_DIR:-${REPO_ROOT}/dist/iso}"
DRY_RUN=false

while [[ $# -gt 0 ]]; do
    case "$1" in
        --output) OUTPUT_DIR="$2"; shift 2 ;;
        --dry-run) DRY_RUN=true; shift ;;
        *) echo "unknown option: $1" >&2; exit 2 ;;
    esac
done

[[ $EUID -eq 0 ]] || { echo "must run as root (live-build needs it)" >&2; exit 1; }

info() { printf '\033[0;36m[INFO]\033[0m  %s\n' "$*"; }

info "Staging build tree at $BUILD_DIR"
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"
cp -a "${ISO_DIR}/auto" "${ISO_DIR}/config" "$BUILD_DIR/"

# Inject gate-os-manager source for the chroot hook.
mkdir -p "${BUILD_DIR}/config/includes.chroot/opt/gateos-src"
cp -a "${REPO_ROOT}/gateos_manager" "${BUILD_DIR}/config/includes.chroot/opt/gateos-src/"
cp "${REPO_ROOT}/pyproject.toml" "${REPO_ROOT}/README.md" \
    "${BUILD_DIR}/config/includes.chroot/opt/gateos-src/"
find "${BUILD_DIR}/config/includes.chroot/opt/gateos-src" -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true

# Materialize the isolinux theme symlinks. They are committed as small
# pointer files (cross-platform checkouts cannot store symlinks); each
# file's content is the absolute symlink target inside the chroot.
THEME_DIR="${BUILD_DIR}/config/bootloaders/isolinux"
if [ -d "${THEME_DIR}" ]; then
    for f in isolinux.bin vesamenu.c32; do
        if [ -f "${THEME_DIR}/${f}" ] && [ ! -L "${THEME_DIR}/${f}" ]; then
            ln -sfn "$(cat "${THEME_DIR}/${f}")" "${THEME_DIR}/${f}"
        fi
    done
fi

if [[ "$DRY_RUN" == "true" ]]; then
    info "dry-run: would install live-build and run lb build in $BUILD_DIR"
    find "$BUILD_DIR/config" -type f | sort
    exit 0
fi

if ! command -v lb >/dev/null 2>&1; then
    info "installing live-build"
    apt-get update -qq
    apt-get install -y --no-install-recommends live-build live-config live-boot
fi

cd "$BUILD_DIR"
info "running lb build (this takes a while)"
lb build

mkdir -p "$OUTPUT_DIR"
ISO_OUT=$(ls -t "${BUILD_DIR}"/*.iso | head -1)
mv "$ISO_OUT" "${OUTPUT_DIR}/"
sha256sum "${OUTPUT_DIR}/$(basename "$ISO_OUT")" > "${OUTPUT_DIR}/$(basename "$ISO_OUT").sha256"
info "ISO ready: ${OUTPUT_DIR}/$(basename "$ISO_OUT")"
