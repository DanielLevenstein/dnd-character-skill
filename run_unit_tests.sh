#!/usr/bin/env bash
# Run the unit and regression tests (no model server needed).
# Usage: tests/run_unit_tests.sh [unittest options, e.g. -v or -k wizard]
set -euo pipefail
PYTHON="${PYTHON:-}"
if [[ -z "$PYTHON" ]]; then
  for candidate in ".venv1/bin/python" ".venv/bin/python" python3; do
    if command -v "$candidate" >/dev/null 2>&1; then PYTHON="$candidate"; break; fi
  done
fi
exec "$PYTHON" -m unittest discover -s tests -p 'test_*.py' "$@"
