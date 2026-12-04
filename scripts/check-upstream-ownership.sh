#!/usr/bin/env bash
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
#      (/usr/share/plasma, /usr/lib, /usr/share, /etc outside Gate-OS
#      prefixes) -> VIOLATION (Gate-OS must use its own prefixes).
#   4. Anything under a Gate-OS-owned prefix -> always OK.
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

fail=0

# expected_md5 <pkg-spec> <rel-path>
# pkg-spec is the dpkg -S owner token, e.g. "plasma-workspace-data" or
# "libc6:amd64"; info files are named <pkg-spec>.md5sums.
expected_md5() {
  local spec="$1" rel="$2" sums line
  sums="/var/lib/dpkg/info/${spec}.md5sums"
  [[ -f "$sums" ]] || return 1
  # Entries look like: "<md5>  ./usr/share/..." or "<md5>  usr/share/..."
  line="$(grep -F "  ./${rel}" "$sums" | head -1 || true)"
  [[ -z "$line" ]] && line="$(grep -F "  ${rel}" "$sums" | head -1 || true)"
  [[ -z "$line" ]] && return 1
  printf '%s' "${line%% *}"
}

check_file() {
  local rel="$1" abs="/$1" owner_line owner spec want got
  for p in "${GATEOS_OWNED_PREFIXES[@]}"; do
    [[ "$abs" == "$p"* || "$abs" == "${p%/}" ]] && return 0
  done

  owner_line="$(dpkg -S "$rel" 2>/dev/null | head -1 || true)"
  if [[ -n "$owner_line" ]]; then
    # "pkg: /path" or "pkg:arch: /path" — owner spec is everything before
    # the last ": " separator.
    spec="${owner_line%: *}"
    want="$(expected_md5 "$spec" "$rel" || true)"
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

# Files staged by Gate-OS hooks live under predictable roots; scan them.
# NOTE: no process substitution here — the script also runs inside the
# live-build chroot where /dev/fd does not exist.
for base in usr/share/gateos usr/lib/gateos etc/gateos usr/local/bin \
            usr/share/plasma/plasmoids usr/share/plasma/look-and-feel; do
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
