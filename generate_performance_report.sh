#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$ROOT/tests/python_env.sh"
exec "$PYTHON" "$ROOT/tests/performance_report.py" "$@"
