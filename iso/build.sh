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

# Gate-OS ISO build — Phase I1 (live-build)
#
# Builds a bootable hybrid ISO with a KDE Plasma Wayland live session and
# gateos-manager preinstalled. Per ADR-0002 this replaces the v1
# extract-and-repack approach in scripts/build-iso.sh.
#
# Usage:
#   sudo bash iso/build.sh [options]
#
#   --output DIR        Where the finished ISO lands (default dist/iso).
#   --build-dir DIR     Scratch build tree (default /tmp/gateos-lb-build, or
#                       $BUILD_DIR). Needs ~20 GiB free.
#   --version V         Version string for the ISO name (default: from
#                       pyproject.toml, or $GATEOS_VERSION).
#   --with-firmware     Include linux-firmware (~1 GiB installed; blows the
#                       3.0 GiB squashfs budget — for hardware images).
#   --no-markers        Omit the unattended-boot marker service.
#   --no-uefi           Publish live-build's BIOS-only ISO instead of
#                       re-mastering a BIOS+UEFI hybrid.
#   --check-only        Run iso/preflight.sh and exit. No root needed.
#   --dry-run           Stage the tree, run `lb config`, list the result, then
#                       stop before `lb build`. Root needed (lb config writes
#                       into the build tree only, but apt may be invoked).
#
# Requires, on Ubuntu 24.04: live-build genisoimage squashfs-tools xorriso
# isolinux syslinux-common syslinux-utils mtools dosfstools debootstrap
# grub-pc-bin grub-efi-amd64-bin. See docs/BUILDING.md.
#
# Exit codes:
#   0  success          2  usage error
#   3  not root         4  missing build dependency
#   5  preflight failed 6  lb config failed
#   7  lb build failed  8  no ISO produced / unbootable output
set -euo pipefail

ISO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${ISO_DIR}/.." && pwd)"
BUILD_DIR="${BUILD_DIR:-/tmp/gateos-lb-build}"
OUTPUT_DIR="${OUTPUT_DIR:-${REPO_ROOT}/dist/iso}"
GATEOS_VERSION="${GATEOS_VERSION:-}"
DRY_RUN=false
CHECK_ONLY=false
WITH_FIRMWARE=false
WITH_MARKERS=true
WITH_UEFI=true

info() { printf '\033[0;36m[INFO]\033[0m  %s\n' "$*"; }
warn() { printf '\033[0;33m[WARN]\033[0m  %s\n' "$*" >&2; }
die()  { printf '\033[0;31m[ERROR]\033[0m %s\n' "$*" >&2; exit "${2:-1}"; }

while [[ $# -gt 0 ]]; do
    case "$1" in
        --output)        [[ $# -ge 2 ]] || die "--output needs a value" 2; OUTPUT_DIR="$2"; shift 2 ;;
        --build-dir)     [[ $# -ge 2 ]] || die "--build-dir needs a value" 2; BUILD_DIR="$2"; shift 2 ;;
        --version)       [[ $# -ge 2 ]] || die "--version needs a value" 2; GATEOS_VERSION="$2"; shift 2 ;;
        --with-firmware) WITH_FIRMWARE=true; shift ;;
        --no-markers)    WITH_MARKERS=false; shift ;;
        --no-uefi)       WITH_UEFI=false; shift ;;
        --check-only)    CHECK_ONLY=true; shift ;;
        --dry-run)       DRY_RUN=true; shift ;;
        -h|--help)       sed -n '2,40p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *)               die "unknown option: $1" 2 ;;
    esac
done

# ── Preflight. Cheap, static, and the only thing a contributor on a laptop
#    can run. Done before anything else so a broken config never starts a
#    two-hour CI runner.
# Resolve the output and build directories to absolute paths *before* anything
# changes directory. `lb build` runs from inside BUILD_DIR, so a relative
# --output silently landed the finished ISO under the scratch tree instead of
# the repository, and every later step looked for an artifact that was not
# where it said it was.
mkdir -p "$OUTPUT_DIR"
OUTPUT_DIR="$(cd "$OUTPUT_DIR" && pwd)"
case "$BUILD_DIR" in
    /*) : ;;
    *)  BUILD_DIR="$(pwd)/${BUILD_DIR}" ;;
esac

info "running preflight checks"
bash "${ISO_DIR}/preflight.sh" || die "preflight failed — fix the findings above" 5
if [[ "$CHECK_ONLY" == "true" ]]; then
    info "preflight passed (--check-only, stopping here)"
    exit 0
fi

# ── Version ─────────────────────────────────────────────────────────────────
if [[ -z "$GATEOS_VERSION" ]]; then
    GATEOS_VERSION="$(
        sed -n 's/^version[[:space:]]*=[[:space:]]*"\([^"]*\)".*/\1/p' \
            "${REPO_ROOT}/pyproject.toml" | head -1
    )"
fi
[[ -n "$GATEOS_VERSION" ]] || die "could not determine a version; pass --version" 2
ISO_NAME="gate-os-${GATEOS_VERSION}-amd64.iso"
info "building ${ISO_NAME}"

# ── Privileges and dependencies ─────────────────────────────────────────────
[[ $EUID -eq 0 ]] || die "must run as root (live-build bootstraps a chroot)" 3

MISSING=()
for cmd in lb debootstrap mksquashfs xorriso mcopy; do
    command -v "$cmd" >/dev/null 2>&1 || MISSING+=("$cmd")
done
if [[ "$WITH_UEFI" == "true" ]]; then
    for cmd in grub-mkstandalone mmd mkfs.vfat; do
        command -v "$cmd" >/dev/null 2>&1 || MISSING+=("$cmd")
    done
fi
if [[ ${#MISSING[@]} -gt 0 ]]; then
    die "missing build tools: ${MISSING[*]} — see docs/BUILDING.md for the apt line" 4
fi
info "live-build: $(lb --version 2>/dev/null || dpkg-query -W -f='${Version}' live-build 2>/dev/null || printf unknown)"

AVAIL_KIB="$(df -Pk "$(dirname "$BUILD_DIR")" | awk 'NR==2 {print $4}')"
if [[ -n "$AVAIL_KIB" && "$AVAIL_KIB" -lt 20971520 ]]; then
    warn "only $((AVAIL_KIB / 1048576)) GiB free at $(dirname "$BUILD_DIR"); a Plasma image needs ~20 GiB of scratch space"
fi

# ── Stage the build tree ────────────────────────────────────────────────────
info "staging build tree at $BUILD_DIR"
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"
cp -a "${ISO_DIR}/auto" "${ISO_DIR}/config" "$BUILD_DIR/"

# Executable bits do not survive a checkout on a Windows filesystem, and
# live-build silently ignores a hook it cannot execute.
chmod 0755 "${BUILD_DIR}/auto/config"
find "${BUILD_DIR}/config/hooks" -type f -exec chmod 0755 {} + 2>/dev/null || true

# Optional package lists.
if [[ "$WITH_FIRMWARE" == "true" ]]; then
    cp "${BUILD_DIR}/config/package-lists/firmware.list.chroot.optional" \
       "${BUILD_DIR}/config/package-lists/firmware.list.chroot"
    warn "linux-firmware included: expect the squashfs to exceed the 3.0 GiB budget"
fi
if [[ "$WITH_MARKERS" == "false" ]]; then
    rm -f "${BUILD_DIR}/config/includes.chroot/usr/lib/systemd/system/gateos-ci-marker.service" \
          "${BUILD_DIR}/config/includes.chroot/usr/lib/gateos/ci-markers.sh"
    info "boot markers omitted (--no-markers): scripts/qemu-boot-test.sh cannot pass against this image"
fi

# ── Inject the manager source for the chroot hook ───────────────────────────
SRC_DST="${BUILD_DIR}/config/includes.chroot/opt/gateos-src"
mkdir -p "$SRC_DST"
# Every package named in [tool.hatch.build.targets.wheel] must be present, or
# the build backend fails inside the chroot with "Unable to find packages".
for pkg in gateos_manager gateos_mcp ultra_ai_mcp; do
    [[ -d "${REPO_ROOT}/${pkg}" ]] || die "missing package directory ${pkg}; pyproject.toml declares it" 5
    cp -a "${REPO_ROOT}/${pkg}" "$SRC_DST/"
done
cp "${REPO_ROOT}/pyproject.toml" "${REPO_ROOT}/README.md" "$SRC_DST/"
[[ -d "${REPO_ROOT}/examples" ]] && cp -a "${REPO_ROOT}/examples" "$SRC_DST/"
find "$SRC_DST" -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
find "$SRC_DST" -name '*.pyc' -delete 2>/dev/null || true
info "injected manager source ($(du -sh "$SRC_DST" | cut -f1))"

# ── Gate Menu plasmoid, menus and icons (copied at build time, not duplicated in git)
bash "${ISO_DIR}/stage-gate-menu.sh" "${REPO_ROOT}" "${BUILD_DIR}/config/includes.chroot" \
    || die "staging the Gate Menu failed" 5

# ── Materialize the isolinux theme symlinks ─────────────────────────────────
# They are committed as small pointer files because a cross-platform checkout
# cannot store symlinks; each file's content is its absolute target inside the
# chroot. 0101-syslinux-compat.chroot creates those targets.
THEME_DIR="${BUILD_DIR}/config/bootloaders/isolinux"
if [[ -d "$THEME_DIR" ]]; then
    for f in isolinux.bin vesamenu.c32; do
        if [[ -f "${THEME_DIR}/${f}" && ! -L "${THEME_DIR}/${f}" ]]; then
            target="$(tr -d '\r\n' < "${THEME_DIR}/${f}")"
            [[ -n "$target" ]] || die "pointer file ${f} is empty" 5
            ln -sfn "$target" "${THEME_DIR}/${f}"
            info "symlink ${f} -> ${target}"
        fi
    done
fi

# ── Configure ───────────────────────────────────────────────────────────────
cd "$BUILD_DIR"
info "running lb config"
sh auto/config || die "lb config failed" 6
[[ -f config/bootstrap ]] || die "lb config produced no config/bootstrap" 6
if ! grep -q 'noble' config/bootstrap; then
    die "config/bootstrap does not target noble — auto/config did not apply (see $BUILD_DIR/config/bootstrap)" 6
fi
info "bootstrap target: $(grep -E '^LB_(DISTRIBUTION|PARENT_DISTRIBUTION|MODE)=' config/bootstrap | tr '\n' ' ')"

if [[ "$DRY_RUN" == "true" ]]; then
    info "dry-run: configuration is in place; stopping before lb build"
    find config -maxdepth 2 -type f | sort
    exit 0
fi

# ── Build ───────────────────────────────────────────────────────────────────
info "running lb build (expect 40-120 minutes)"
if ! lb build; then
    die "lb build failed — see ${BUILD_DIR}/.build and the lb logs above" 7
fi

# ── Verify the output is actually bootable ──────────────────────────────────
[[ -d "${BUILD_DIR}/binary/casper" ]] || die "binary/casper is missing; the chroot produced no live filesystem" 8
ls "${BUILD_DIR}/binary/casper"/vmlinuz* >/dev/null 2>&1 || die "no kernel in binary/casper" 8
ls "${BUILD_DIR}/binary/casper"/initrd* >/dev/null 2>&1 || die "no initrd in binary/casper" 8

if [[ -f "${BUILD_DIR}/binary/isolinux/gateos.cfg" ]]; then
    grep -q '^label live$' "${BUILD_DIR}/binary/isolinux/gateos.cfg" \
        || die "boot menu has no live entry — the ISO would hang at the prompt" 8
else
    die "binary/isolinux/gateos.cfg was never written — the boot hook did not run" 8
fi

# ── Publish ─────────────────────────────────────────────────────────────────
# live-build's own ISO is BIOS-only: its Ubuntu 3.0 fork has no
# lb_binary_grub-efi stage. The binary tree it produced is complete, so the
# published image is re-mastered from that tree with both El Torito entries.
if [[ "$WITH_UEFI" == "true" ]]; then
    info "re-mastering the binary tree into a BIOS+UEFI hybrid ISO"
    bash "${ISO_DIR}/mkiso-hybrid.sh" \
        --binary "${BUILD_DIR}/binary" \
        --output "${OUTPUT_DIR}/${ISO_NAME}" \
        --volume "Gate-OS" \
        || die "hybrid re-master failed; pass --no-uefi to publish the BIOS-only live-build ISO instead" 8
else
    shopt -s nullglob
    ISO_CANDIDATES=("${BUILD_DIR}"/*.iso "${BUILD_DIR}"/*.hybrid.iso)
    shopt -u nullglob
    [[ ${#ISO_CANDIDATES[@]} -gt 0 ]] || die "lb build produced no ISO" 8
    ISO_SRC="$(ls -t "${ISO_CANDIDATES[@]}" | head -1)"
    warn "publishing the BIOS-only live-build ISO (--no-uefi)"
    mv "$ISO_SRC" "${OUTPUT_DIR}/${ISO_NAME}"
fi
( cd "$OUTPUT_DIR" && sha256sum "$ISO_NAME" > "${ISO_NAME}.sha256" )

SQUASH="${BUILD_DIR}/binary/casper/filesystem.squashfs"
[[ -f "$SQUASH" ]] || SQUASH="$(find "${BUILD_DIR}/binary" -name '*.squashfs' -print -quit 2>/dev/null || true)"
if [[ -n "$SQUASH" && -f "$SQUASH" ]]; then
    SQUASH_BYTES="$(stat -c %s "$SQUASH")"
    printf '%s\n' "$SQUASH_BYTES" > "${OUTPUT_DIR}/${ISO_NAME}.squashfs-bytes"
    info "squashfs: $(numfmt --to=iec --suffix=B "$SQUASH_BYTES" 2>/dev/null || printf '%s bytes' "$SQUASH_BYTES") (ADR-0002 budget: 3.0 GiB)"
fi
# The package manifest has a different name depending on the live-build mode:
# Ubuntu mode writes casper/filesystem.manifest, Debian mode filesystem.packages,
# and both leave chroot.packages.live in the build root. The SBOM step needs
# whichever one exists.
PKG_MANIFEST=""
for candidate in "${BUILD_DIR}/binary/casper/filesystem.manifest" \
                 "${BUILD_DIR}/binary/casper/filesystem.packages" \
                 "${BUILD_DIR}/chroot.packages.live"; do
    if [[ -s "$candidate" ]]; then PKG_MANIFEST="$candidate"; break; fi
done
if [[ -n "$PKG_MANIFEST" ]]; then
    cp "$PKG_MANIFEST" "${OUTPUT_DIR}/${ISO_NAME}.packages"
    info "package manifest: ${OUTPUT_DIR}/${ISO_NAME}.packages from $(basename "$PKG_MANIFEST") ($(wc -l < "$PKG_MANIFEST") packages)"
else
    warn "no package manifest found; the image SBOM will not be produced"
fi

info "ISO ready: ${OUTPUT_DIR}/${ISO_NAME}"
info "size: $(du -h "${OUTPUT_DIR}/${ISO_NAME}" | cut -f1)"
info "next: bash scripts/qemu-boot-test.sh ${OUTPUT_DIR}/${ISO_NAME}"
