#!/usr/bin/env bash
# Run every end-to-end test: each tests/e2e_*.py, in name order. A new e2e test is picked up by adding
# the file; this script never needs editing.
#
# Ollama settings come from the environment, shared by every test:
#   OLLAMA_URL    (default http://127.0.0.1:11434)
#   OLLAMA_MODEL  (default qwen2.5:7b)
# A test with a "# e2e: needs-ollama" line is skipped when Ollama isn't reachable. A test that exits
# with code 77 skipped itself (for example, the configured model can't read images).
#
# Usage: ./run_e2e_tests.sh [-k PATTERN]    run only the tests whose file name contains PATTERN
# For a test's own options (such as --fixture), run it directly: python3 tests/e2e_fixture_v1.py --help
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[[ -d "$ROOT/tests" ]] || ROOT="$(cd "$ROOT/.." && pwd)"
cd "$ROOT"
PYTHON="${PYTHON:-}"
if [[ -z "$PYTHON" ]]; then
  for candidate in ".venv1/bin/python" ".venv/bin/python" python3; do
    if command -v "$candidate" >/dev/null 2>&1; then PYTHON="$candidate"; break; fi
  done
fi
export OLLAMA_URL="${OLLAMA_URL:-http://127.0.0.1:11434}"
export OLLAMA_MODEL="${OLLAMA_MODEL:-qwen2.5:7b}"
pattern=""
if [[ "${1:-}" == "-k" && -n "${2:-}" ]]; then pattern="$2"; fi

ollama=1
if ! curl -sf --max-time 5 "$OLLAMA_URL/api/tags" >/dev/null; then
  ollama=0
  echo "Ollama is not reachable at $OLLAMA_URL; tests that need it are skipped. Start it with 'ollama serve'." >&2
fi

passed=(); failed=(); skipped=()
for test in tests/e2e_*.py; do
  name="$(basename "$test" .py)"
  [[ -n "$pattern" && "$name" != *"$pattern"* ]] && continue
  if (( ! ollama )) && grep -q '^# e2e: needs-ollama' "$test"; then
    skipped+=("$name (no Ollama)"); continue
  fi
  echo "== $name"
  "$PYTHON" "$test"
  code=$?
  case $code in
    0) passed+=("$name") ;;
    77) skipped+=("$name") ;;
    *) failed+=("$name") ;;
  esac
done

echo
echo "Passed:  ${#passed[@]}${passed[*]:+ (${passed[*]})}"
echo "Skipped: ${#skipped[@]}${skipped[*]:+ (${skipped[*]})}"
echo "Failed:  ${#failed[@]}${failed[*]:+ (${failed[*]})}"
(( ${#failed[@]} == 0 ))
