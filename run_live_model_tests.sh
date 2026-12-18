#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT" || exit 1
source "$ROOT/tests/python_env.sh"
exec "$PYTHON" tests/run_question_generation.py "$@"
