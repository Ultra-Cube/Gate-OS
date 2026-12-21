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

# Gate-OS ISO preflight — static validation of the live-build tree.
#
# Every check here exists because the corresponding mistake has already cost a
# build: a CRLF hook that silently no-ops, a boot menu with a zero timeout
# that waits forever for a keypress, two live-init stacks in one image. The
# whole script runs in under a second and needs no root, no network and no
# Linux-only tooling beyond bash and coreutils, so it is the gate in front of
# every expensive build.
#
# Usage: bash iso/preflight.sh [--verbose]
#
# Exit codes (first failing class wins):
#   0  all checks passed
#  20  a file contains CRLF line endings
#  21  a shell file has a syntax error
#  22  a required file is missing
#  23  the boot menu cannot boot unattended
#  24  package-list defect (empty, duplicate, conflicting live stack)
#  25  a reference inside the tree does not resolve
set -uo pipefail

ISO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VERBOSE=false
[[ "${1:-}" == "--verbose" ]] && VERBOSE=true

FAILED=0
FIRST_CODE=0

pass() { $VERBOSE && printf '  ok    %s\n' "$*"; return 0; }
fail() {
    local code="$1"; shift
    printf '  FAIL  %s\n' "$*" >&2
    FAILED=$((FAILED + 1))
    [[ $FIRST_CODE -eq 0 ]] && FIRST_CODE="$code"
    return 0
}
section() { printf '[preflight] %s\n' "$*"; }

cd "$ISO_DIR"

# ── 1. Line endings ─────────────────────────────────────────────────────────
# A hook with CRLF endings fails inside the chroot with a confusing
# "/bin/sh^M: bad interpreter" or, worse, is skipped without a word.
section 'line endings'
while IFS= read -r -d '' f; do
    case "$f" in
        *.png|*.jpg|*.gz|*.img) continue ;;
    esac
    if LC_ALL=C grep -qU $'\r' "$f" 2>/dev/null; then
        fail 20 "CRLF line endings: ${f#./}"
    fi
done < <(find . -type f -print0)
[[ $FAILED -eq 0 ]] && pass 'no CRLF anywhere in iso/'

# ── 2. Shell syntax ─────────────────────────────────────────────────────────
section 'shell syntax'
SHELL_FILES=(auto/config preflight.sh build.sh)
while IFS= read -r -d '' f; do SHELL_FILES+=("${f#./}"); done \
    < <(find config/hooks -type f -print0 2>/dev/null)
while IFS= read -r -d '' f; do SHELL_FILES+=("${f#./}"); done \
    < <(find config/includes.chroot -type f -name '*.sh' -print0 2>/dev/null)

for f in "${SHELL_FILES[@]}"; do
    if [[ ! -f "$f" ]]; then
        fail 22 "missing shell file: $f"
        continue
    fi
    interp="$(head -1 "$f")"
    if [[ "$interp" == *bash* ]]; then
        if bash -n "$f" 2>/dev/null; then pass "bash -n $f"; else
            fail 21 "bash syntax error: $f"
            bash -n "$f" || true
        fi
    else
        if sh -n "$f" 2>/dev/null; then pass "sh -n $f"; else
            fail 21 "sh syntax error: $f"
            sh -n "$f" || true
        fi
    fi
done

# ── 3. Required files ───────────────────────────────────────────────────────
section 'required files'
REQUIRED=(
    auto/config
    build.sh
    config/package-lists/base.list.chroot
    config/package-lists/desktop.list.chroot
    config/package-lists/gateos.list.chroot
    config/hooks/0100-gateos-manager.chroot
    config/hooks/0100-isolinux-finalize.binary
    config/hooks/0101-syslinux-compat.chroot
    config/bootloaders/isolinux/isolinux.cfg
    config/bootloaders/isolinux/menu.cfg
    config/bootloaders/isolinux/stdmenu.cfg
    config/bootloaders/isolinux/isolinux.bin
    config/bootloaders/isolinux/vesamenu.c32
    config/includes.chroot/etc/casper.conf
    config/includes.chroot/usr/lib/systemd/system/gateos-api.service
    config/includes.chroot/usr/lib/sysusers.d/gateos.conf
)
for f in "${REQUIRED[@]}"; do
    [[ -f "$f" ]] && pass "present $f" || fail 22 "missing required file: $f"
done

# ── 4. Boot menu can boot unattended ────────────────────────────────────────
section 'boot menu'
if [[ -f config/bootloaders/isolinux/isolinux.cfg ]]; then
    t="$(sed -n 's/^timeout[[:space:]]\{1,\}\([0-9]\{1,\}\).*/\1/p' config/bootloaders/isolinux/isolinux.cfg | head -1)"
    if [[ -z "$t" ]]; then
        fail 23 'isolinux.cfg has no timeout directive'
    elif [[ "$t" -eq 0 ]]; then
        fail 23 'isolinux.cfg has `timeout 0`: isolinux waits forever for a keypress, so no unattended boot is possible'
    else
        pass "isolinux timeout ${t} (= $((t / 10))s)"
    fi
    grep -q '^include menu.cfg' config/bootloaders/isolinux/isolinux.cfg \
        && pass 'isolinux.cfg includes menu.cfg' \
        || fail 25 'isolinux.cfg does not include menu.cfg'
fi

# gateos.cfg is generated at build time by the binary hook, so its absence
# here is correct — but the hook must be the thing that writes it.
if [[ -f config/bootloaders/isolinux/menu.cfg ]]; then
    grep -q 'include gateos.cfg' config/bootloaders/isolinux/menu.cfg \
        && pass 'menu.cfg includes gateos.cfg' \
        || fail 25 'menu.cfg does not include gateos.cfg; the menu would have no Gate-OS entry'
    grep -q 'gateos.cfg' config/hooks/0100-isolinux-finalize.binary \
        && pass 'the binary hook writes gateos.cfg' \
        || fail 25 'nothing generates gateos.cfg'
    if LC_ALL=C grep -qU $'\a' config/bootloaders/isolinux/menu.cfg 2>/dev/null; then
        fail 24 'menu.cfg contains a stray BEL (0x07) byte'
    fi
fi

for p in isolinux.bin vesamenu.c32; do
    f="config/bootloaders/isolinux/$p"
    if [[ -f "$f" ]]; then
        target="$(tr -d '\r\n' < "$f")"
        case "$target" in
            /usr/lib/*) pass "pointer $p -> $target" ;;
            '')         fail 25 "pointer file $p is empty" ;;
            *)          fail 25 "pointer file $p has an implausible target: $target" ;;
        esac
    fi
done

# ── 5. Package lists ────────────────────────────────────────────────────────
section 'package lists'
shopt -s nullglob
LISTS=(config/package-lists/*.list.chroot)
shopt -u nullglob
if [[ ${#LISTS[@]} -eq 0 ]]; then
    fail 24 'no *.list.chroot package lists'
fi

ALL_PKGS=""
for l in "${LISTS[@]}"; do
    pkgs="$(grep -vE '^\s*(#|$)' "$l" | tr -d '\r' | awk '{print $1}')"
    if [[ -z "$pkgs" ]]; then
        fail 24 "package list is empty: $l"
        continue
    fi
    pass "$(printf '%s' "$pkgs" | grep -c .) packages in $(basename "$l")"
    ALL_PKGS="${ALL_PKGS}
${pkgs}"
done

DUPES="$(printf '%s' "$ALL_PKGS" | grep -v '^$' | sort | uniq -d || true)"
if [[ -n "$DUPES" ]]; then
    fail 24 "packages listed more than once: $(printf '%s' "$DUPES" | tr '\n' ' ')"
else
    pass 'no duplicate packages across lists'
fi

# casper and live-boot are two different live-init stacks. The boot menu
# passes boot=casper, so live-boot must not be present.
if printf '%s' "$ALL_PKGS" | grep -qx 'casper'; then
    pass 'casper is installed (boot=casper will work)'
else
    fail 24 'casper is not in any package list, but the boot menu passes boot=casper'
fi
if printf '%s' "$ALL_PKGS" | grep -qx 'live-boot'; then
    fail 24 'live-boot is installed alongside casper: two live-init stacks in one image'
fi

# ── 6. Internal references ──────────────────────────────────────────────────
section 'internal references'
UNIT=config/includes.chroot/usr/lib/systemd/system/gateos-ci-marker.service
if [[ -f "$UNIT" ]]; then
    exec_path="$(sed -n 's/^ExecStart=\(\S*\).*/\1/p' "$UNIT" | head -1)"
    staged="config/includes.chroot${exec_path}"
    [[ -f "$staged" ]] && pass "marker unit ExecStart resolves to $staged" \
        || fail 25 "marker unit ExecStart=${exec_path} has no file at ${staged}"
fi

API_UNIT=config/includes.chroot/usr/lib/systemd/system/gateos-api.service
if [[ -f "$API_UNIT" ]]; then
    svc_user="$(sed -n 's/^User=\(\S*\)/\1/p' "$API_UNIT" | head -1)"
    live_user="$(sed -n 's/^export USERNAME="\{0,1\}\([^"]*\)"\{0,1\}/\1/p' config/includes.chroot/etc/casper.conf 2>/dev/null | head -1)"
    if [[ -n "$svc_user" && "$svc_user" == "$live_user" ]]; then
        fail 25 "the service account (${svc_user}) collides with casper's live user; casper's account creation fails and the session never starts"
    else
        pass "service account ${svc_user:-unset} does not collide with live user ${live_user:-unset}"
    fi
    if [[ -f config/includes.chroot/usr/lib/sysusers.d/gateos.conf ]]; then
        grep -q "[[:space:]]${svc_user}[[:space:]]" config/includes.chroot/usr/lib/sysusers.d/gateos.conf \
            && pass "sysusers.d declares ${svc_user}" \
            || fail 25 "sysusers.d does not declare ${svc_user}; User=${svc_user} will fail at boot"
    fi
fi

# Per-environment slices: all seven must exist so a missing slice cannot
# silently drop an environment's resource ceiling.
SLICES_OK=1
for env in everyday gaming dev design media security business; do
    [[ -f "config/includes.chroot/usr/lib/systemd/system/gateos-${env}.slice" ]] || SLICES_OK=0
done
if [[ "$SLICES_OK" == 1 ]]; then
    pass 'all seven gateos-<env>.slice units present'
else
    fail 25 'one or more gateos-<env>.slice units missing under usr/lib/systemd/system'
fi

# live-config dialect in a casper image: username= and hostname= are silently
# ignored by casper, which is why /etc/casper.conf exists instead.
if grep -qE 'bootappend-live.*(username=|hostname=)' auto/config 2>/dev/null; then
    fail 25 'auto/config passes live-config boot parameters (username=/hostname=) that casper ignores'
else
    pass 'no live-config-only boot parameters'
fi
if grep -q 'console=ttyS0' auto/config 2>/dev/null; then
    pass 'serial console is on the kernel cmdline'
else
    fail 25 'no console=ttyS0 in the live boot parameters; the boot proof would see nothing'
fi

# ── Verdict ─────────────────────────────────────────────────────────────────
printf '\n'
if [[ $FAILED -eq 0 ]]; then
    printf '[preflight] PASS — %d checks, no findings\n' "${#REQUIRED[@]}"
    exit 0
fi
printf '[preflight] FAIL — %d finding(s); exiting %d\n' "$FAILED" "$FIRST_CODE" >&2
exit "$FIRST_CODE"
