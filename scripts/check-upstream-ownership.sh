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

# Upstream-ownership scan (PROMPT-1 U2).
#
# Fails if Gate-OS artifacts overwrite or add files inside trees managed by
# upstream packages. Run inside the live-build chroot (or on an installed
# image):
#
#   bash scripts/check-upstream-ownership.sh /path/to/includes.chroot
#
# What it checks, per file under the scanned roots:
#   1. File owned by a dpkg package AND byte-identical to the package copy
#      -> OK (a stock upstream file we never touched).
#   2. File owned by a dpkg package but modified -> VIOLATION.
#   3. File not owned by any package inside an upstream-managed tree
#      -> VIOLATION (Gate-OS must use its own prefixes).
#   4. Anything under a Gate-OS-owned prefix -> always OK.
#
# Performance notes (this runs over ~20k files in the chroot):
#   * Ownership is resolved with ONE `dpkg-query -S <root>/*` call per scan
#     root instead of one call per file.
#   * Package md5sums are loaded lazily into an associative array the first
#     time a package is queried, so each md5sums file is read once.
#
# Gate-OS-owned prefixes (our artifacts may live here):
GATEOS_OWNED_PREFIXES=(
  /usr/share/gateos/
  /usr/lib/gateos/
  /etc/gateos/
  /usr/local/bin/gateos-
  /usr/share/plasma/plasmoids/io.gateos.
  /usr/share/plasma/look-and-feel/io.gateos.
)

# Upstream-managed roots where an *unowned* file is suspicious (i.e. we
# added a file next to upstream content instead of under a Gate-OS prefix).
UPSTREAM_MANAGED_ROOTS=(
  /usr/share/plasma/
  /usr/lib/
  /usr/share/
  /etc/
)

set -euo pipefail
ROOT="${1:-}"
[[ -n "$ROOT" && -d "$ROOT" ]] || { echo "usage: $0 <includes.chroot dir>" >&2; exit 2; }
ROOT="${ROOT%/}"

fail=0

declare -A _OWNER=()    # "$rel" -> dpkg owner spec (pkg or pkg:arch)
declare -A _MD5=()      # "spec::$rel" -> expected md5
declare -A _LOADED=()   # spec -> 1 once its md5sums file has been read

# resolve_owners <scan-root> — query all packaged paths below one scan root.
# Output lines look like "pkg: /abs/path" or "pkg:arch: /abs/path".
resolve_owners() {
  local base="$1" line spec path rel
  [[ -d "$ROOT/$base" ]] || return 0
  # dpkg-query's wildcard matches packaged files recursively under the root.
  # Strip our chroot prefix mentally — dpkg sees "/$base/*".
  while IFS= read -r line; do
    [[ "$line" == *": "* ]] || continue
    spec="${line%: *}"
    path="${line##*: }"
    # path looks like /usr/share/... — make it relative to /
    rel="${path#/}"
    [[ "$rel" == "$base"* ]] && _OWNER["$rel"]="$spec"
  done <<< "$(dpkg-query -S "/$base/*" 2>/dev/null || true)"
}

# expected_md5 <spec> <rel> — lazily loads the package's md5sums once.
expected_md5() {
  local IFS=$' \t\n' spec="$1" rel="$2" sums
  if [[ -z "${_LOADED[$spec]:-}" ]]; then
    _LOADED[$spec]=1
    sums="$(dpkg-query --control-path "$spec" md5sums 2>/dev/null || true)"
    if [[ -n "$sums" && -f "$sums" ]]; then
      local sum p
      while read -r sum p; do
        [[ -n "$sum" && -n "$p" ]] || continue
        p="${p#./}"; p="${p#/}"
        _MD5["$spec::$p"]="$sum"
      done < "$sums"
    fi
  fi
  printf '%s' "${_MD5["$spec::$rel"]:-}"
}

check_file() {
  local rel="$1" abs="/$1" spec want got
  for p in "${GATEOS_OWNED_PREFIXES[@]}"; do
    [[ "$abs" == "$p"* || "$abs" == "${p%/}" ]] && return 0
  done

  spec="${_OWNER[$rel]:-}"
  if [[ -n "$spec" ]]; then
    # dpkg -S can report "pkgA, pkgB: /path" for diverted/co-owned files;
    # try each candidate until one has an md5sums entry.
    want=""
    local IFS=',' cand
    for cand in $spec; do
      cand="${cand# }"; cand="${cand% }"
      want="$(expected_md5 "$cand" "$rel")"
      [[ -n "$want" ]] && { spec="$cand"; break; }
    done
    if [[ -z "$want" ]]; then
      echo "OWNERSHIP VIOLATION: $abs is owned by '$spec' but has no md5sums entry (modified or unverifiable)" >&2
      fail=1
      return 0
    fi
    got="$(md5sum "$ROOT/$rel" 2>/dev/null | cut -d' ' -f1 || true)"
    if [[ "$got" != "$want" ]]; then
      echo "OWNERSHIP VIOLATION: $abs is owned by '$spec' but content differs from the package copy" >&2
      fail=1
    fi
    return 0
  fi

  # Unowned file: fine under /usr/local/bin (local installs) and under the
  # Gate-OS prefixes already handled above; suspicious inside upstream trees.
  for r in "${UPSTREAM_MANAGED_ROOTS[@]}"; do
    if [[ "$abs" == "$r"* ]]; then
      echo "OWNERSHIP VIOLATION: $abs is not owned by any package inside an upstream-managed tree" >&2
      fail=1
      return 0
    fi
  done
}

SCAN_BASES=(
  usr/share/gateos usr/lib/gateos etc/gateos usr/local/bin
  usr/share/plasma/plasmoids usr/share/plasma/look-and-feel
)

# Phase 1: build the owner map (one dpkg -S per base).
for base in "${SCAN_BASES[@]}"; do
  resolve_owners "$base"
done

# Phase 2: walk files and check.
for base in "${SCAN_BASES[@]}"; do
  [[ -d "$ROOT/$base" ]] || continue
  while IFS= read -r f; do
    check_file "${f#"$ROOT"/}"
  done <<< "$(find "$ROOT/$base" -type f 2>/dev/null)"
done

if [[ $fail -ne 0 ]]; then
  echo "check-upstream-ownership: FAIL — Gate-OS wrote into upstream-owned paths" >&2
  exit 1
fi
echo "check-upstream-ownership: OK"
