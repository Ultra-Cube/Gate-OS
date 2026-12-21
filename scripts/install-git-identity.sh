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

set -euo pipefail

repo_root="$(git rev-parse --show-toplevel 2>/dev/null)" || {
    echo "run this script from inside a Git working tree" >&2
    exit 2
}
config="$repo_root/.github/commit-identities.yml"
hooks_dir="$repo_root/.githooks"
python_runner="$repo_root/scripts/run-attribution-python.sh"

force=false
while [[ $# -gt 0 ]]; do
    case "$1" in
        --force) force=true; shift ;;
        -h|--help)
            echo "usage: scripts/install-git-identity.sh [--force]"
            exit 0
            ;;
        *) echo "unknown option: $1" >&2; exit 2 ;;
    esac
done

[[ -f "$config" ]] || { echo "missing identity config: $config" >&2; exit 2; }
[[ -x "$hooks_dir/prepare-commit-msg" && -x "$hooks_dir/commit-msg" ]] || {
    echo "attribution hooks are missing or not executable in $hooks_dir" >&2
    exit 2
}
[[ -x "$python_runner" ]] || {
    echo "attribution Python runner is missing or not executable: $python_runner" >&2
    exit 2
}

identity="$("$python_runner" - "$config" <<'PY'
import sys
import yaml

with open(sys.argv[1], encoding='utf-8') as stream:
    config = yaml.safe_load(stream)
primary = config.get('primary_author', {})
name = primary.get('name')
email = primary.get('email')
if not isinstance(name, str) or not name.strip():
    raise SystemExit('primary_author.name must be a non-empty string')
if not isinstance(email, str) or '@' not in email:
    raise SystemExit('primary_author.email must be a valid email address')
sys.stdout.buffer.write(f'{name}\n{email}\n'.encode())
PY
)"
mapfile -t identity_values <<<"$identity"
[[ ${#identity_values[@]} -eq 2 ]] || {
    echo "could not read primary author identity from $config" >&2
    exit 2
}
primary_name="${identity_values[0]}"
primary_email="${identity_values[1]}"

current_hooks="$(git -C "$repo_root" config --local --get core.hooksPath || true)"
current_name="$(git -C "$repo_root" config --local --get user.name || true)"
current_email="$(git -C "$repo_root" config --local --get user.email || true)"
if [[ "$force" != true ]]; then
    if [[ -n "$current_hooks" && "$current_hooks" != ".githooks" ]]; then
        echo "repository already uses core.hooksPath=$current_hooks; use --force to replace it" >&2
        exit 1
    fi
    if [[ -n "$current_name" && "$current_name" != "$primary_name" ]]; then
        echo "repository user.name is $current_name, not $primary_name; use --force to replace it" >&2
        exit 1
    fi
    if [[ -n "$current_email" && "$current_email" != "$primary_email" ]]; then
        echo "repository user.email differs from the primary author; use --force to replace it" >&2
        exit 1
    fi
fi

git -C "$repo_root" config --local user.name "$primary_name"
git -C "$repo_root" config --local user.email "$primary_email"
git -C "$repo_root" config --local core.hooksPath ".githooks"
git -C "$repo_root" config --local commit.template "$repo_root/.gitmessage"
echo "Installed repository-local attribution hooks and commit template."
