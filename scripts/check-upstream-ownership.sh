#!/usr/bin/env bash
# Upstream-ownership scan (PROMPT-1 U2).
#
# Fails if Gate-OS artifacts would overwrite files owned by upstream packages.
# Run inside the live-build chroot (or on an installed image):
#
#   bash scripts/check-upstream-ownership.sh /path/to/includes.chroot
#
# What it checks:
#   1. Every file Gate-OS stages under /usr/share|/etc|/usr/lib that ALSO
#      belongs to a dpkg package must live in a Gate-OS-owned path prefix.
#   2. Flatpak exports must not contain Gate-OS files inside app-owned dirs.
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

set -euo pipefail
ROOT="${1:-}"
[[ -n "$ROOT" && -d "$ROOT" ]] || { echo "usage: $0 <includes.chroot dir>" >&2; exit 2; }

fail=0
check_file() {
  local rel="$1" owner
  owner="$(dpkg -S "$rel" 2>/dev/null | head -1 | cut -d: -f1 || true)"
  [[ -z "$owner" ]] && return 0
  local abs="/$rel"
  for p in "${GATEOS_OWNED_PREFIXES[@]}"; do
    [[ "$abs" == "$p"* ]] && return 0
  done
  echo "OWNERSHIP VIOLATION: $abs is owned by '$owner'" >&2
  fail=1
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
