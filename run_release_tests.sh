#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT" || exit 1
source "$ROOT/tests/python_env.sh"
if [[ $# -ne 0 ]]; then echo "Usage: $0" >&2; exit 2; fi
exec "$PYTHON" tests/offline_release.py "$@"
