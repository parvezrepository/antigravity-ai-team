#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if ! command -v git >/dev/null 2>&1; then
    echo "Error: git is required. Install it first (e.g. sudo apt install git)." >&2
    exit 1
fi

if command -v python3 >/dev/null 2>&1; then
    PY_BIN="python3"
elif command -v python >/dev/null 2>&1; then
    PY_BIN="python"
else
    echo "Error: Python 3 is required. Install it first (e.g. sudo apt install python3)." >&2
    exit 1
fi

exec "$PY_BIN" "$REPO_ROOT/scripts/bootstrap.py" "$@"