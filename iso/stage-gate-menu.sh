#!/usr/bin/env bash
# Stage the Gate Menu into the live-build includes.chroot tree.
#
# Called by iso/build.sh after the gateos-src injection. Copies at build time so
# nothing is duplicated in git:
#   shell/gate-menu/plasmoid/io.gateos.menu -> usr/share/plasma/plasmoids/io.gateos.menu/
#   menus/<env>/menu.json                   -> usr/share/gateos/menus/<env>/menu.json
#   assets/icons/svg/*.svg                  -> usr/share/gateos/icons/
#   assets/icons/svg/*.svg                  -> <plasmoid>/contents/icons/ (the shim and
#                                              GateMenu.iconBase resolve icons relative to the package)
#
# Usage: bash iso/stage-gate-menu.sh <repo_root> <includes.chroot dir>
set -euo pipefail

PLASMOID_ID="io.gateos.menu"

die() { printf 'stage-gate-menu: ERROR: %s\n' "$*" >&2; exit 1; }
info() { printf 'stage-gate-menu: %s\n' "$*"; }

[[ $# -eq 2 ]] || die "usage: stage-gate-menu.sh <repo_root> <includes.chroot dir>"
REPO_ROOT="$1"
DEST="$2"

[[ -d "$REPO_ROOT" ]] || die "repo root not found: $REPO_ROOT"
SRC_PLASMOID="${REPO_ROOT}/shell/gate-menu/plasmoid/${PLASMOID_ID}"
SRC_MENUS="${REPO_ROOT}/menus"
SRC_ICONS="${REPO_ROOT}/assets/icons/svg"

[[ -d "$SRC_PLASMOID" ]] || die "plasmoid source missing: $SRC_PLASMOID"
[[ -f "${SRC_PLASMOID}/metadata.json" ]] || die "plasmoid metadata missing: ${SRC_PLASMOID}/metadata.json"
[[ -f "${SRC_PLASMOID}/contents/ui/main.qml" ]] || die "plasmoid main.qml missing: ${SRC_PLASMOID}/contents/ui/main.qml"
[[ -d "$SRC_MENUS" ]] || die "menus directory missing: $SRC_MENUS"
[[ -d "$SRC_ICONS" ]] || die "icons directory missing: $SRC_ICONS"

shopt -s nullglob
MENU_FILES=("${SRC_MENUS}"/*/menu.json)
ICON_FILES=("${SRC_ICONS}"/*.svg)
shopt -u nullglob
[[ ${#MENU_FILES[@]} -gt 0 ]] || die "no menus/<env>/menu.json files under $SRC_MENUS"
[[ ${#ICON_FILES[@]} -gt 0 ]] || die "no .svg files under $SRC_ICONS"

mkdir -p "$DEST"
DEST="$(cd "$DEST" && pwd)"
PLASMOID_DST="${DEST}/usr/share/plasma/plasmoids/${PLASMOID_ID}"
MENUS_DST="${DEST}/usr/share/gateos/menus"
ICONS_DST="${DEST}/usr/share/gateos/icons"

rm -rf "$PLASMOID_DST" "$MENUS_DST" "$ICONS_DST"
mkdir -p "$PLASMOID_DST" "$MENUS_DST" "$ICONS_DST"

cp -a "${SRC_PLASMOID}/." "$PLASMOID_DST/"

for f in "${MENU_FILES[@]}"; do
    env_dir="$(basename "$(dirname "$f")")"
    mkdir -p "${MENUS_DST}/${env_dir}"
    cp "$f" "${MENUS_DST}/${env_dir}/menu.json"
done

cp "${ICON_FILES[@]}" "$ICONS_DST/"
mkdir -p "${PLASMOID_DST}/contents/icons"
cp "${ICON_FILES[@]}" "${PLASMOID_DST}/contents/icons/"

# Executable bits do not survive a Windows checkout, and the hook is not
# guaranteed to run before the first login, so fix permissions here too.
find "$PLASMOID_DST" "$MENUS_DST" "$ICONS_DST" -type d -exec chmod 0755 {} +
find "$PLASMOID_DST" "$MENUS_DST" "$ICONS_DST" -type f -exec chmod 0644 {} +

info "plasmoid ${PLASMOID_ID} -> ${PLASMOID_DST#"$DEST"/}"
info "${#MENU_FILES[@]} menus -> ${MENUS_DST#"$DEST"/}"
info "${#ICON_FILES[@]} icons -> ${ICONS_DST#"$DEST"/} (+ plasmoid contents/icons)"