#!/usr/bin/env bash
set -euo pipefail

repo_root="$(git rev-parse --show-toplevel 2>/dev/null)" || {
    echo "run this helper from inside a Git working tree" >&2
    exit 2
}

if [[ -n "${GATEOS_PYTHON:-}" ]]; then
    "$GATEOS_PYTHON" -c 'import yaml' >/dev/null 2>&1 || {
        echo "GATEOS_PYTHON must point to Python with PyYAML installed" >&2
        exit 2
    }
    exec "$GATEOS_PYTHON" "$@"
fi

for candidate in \
    "$repo_root/.venv/Scripts/python.exe" \
    "$repo_root/.venv/bin/python"; do
    if [[ -x "$candidate" ]] && "$candidate" -c 'import yaml' >/dev/null 2>&1; then
        exec "$candidate" "$@"
    fi
done

if command -v python3 >/dev/null 2>&1 && python3 -c 'import yaml' >/dev/null 2>&1; then
    exec python3 "$@"
fi

if command -v uv >/dev/null 2>&1; then
    cd "$repo_root"
    exec uv run --frozen --extra dev python "$@"
fi

echo "Python with PyYAML is required; install the dev dependencies or install uv." >&2
exit 2
