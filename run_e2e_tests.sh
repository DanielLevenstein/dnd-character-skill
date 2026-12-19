#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
source "$ROOT/tests/python_env.sh"
exec "$PYTHON" tests/run_e2e.py "$@"
