#!/usr/bin/env bash
# Measure the distributed skill ZIP for git refs (default: v0.3.0 vs the working tree).
# Static metrics need no model. Live runs need --live claude --model NAME.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT" || exit 1
source "$ROOT/tests/python_env.sh"
exec "$PYTHON" tests/dist_performance.py "$@"
