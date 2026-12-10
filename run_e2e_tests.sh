#!/usr/bin/env bash
# Run the end-to-end fixture tests: v1 PDF exports (Ollama), then the v0 fixture questions.
# Needs a local Ollama server (default http://127.0.0.1:11434) with the model pulled.
# Usage: tests/run_e2e_tests.sh [e2e_fixture_v1.py options, e.g. --fixture wired-wizard --model qwen2.5:7b]
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${PYTHON:-}"
if [[ -z "$PYTHON" ]]; then
  for candidate in "$ROOT/.venv1/bin/python" "$ROOT/.venv/bin/python" python3; do
    if command -v "$candidate" >/dev/null 2>&1; then PYTHON="$candidate"; break; fi
  done
fi
OLLAMA_URL="${OLLAMA_URL:-http://127.0.0.1:11434}"
if ! curl -sf --max-time 5 "$OLLAMA_URL/api/tags" >/dev/null; then
  echo "Ollama is not reachable at $OLLAMA_URL. Start it with 'ollama serve' and try again." >&2
  exit 2
fi
status=0
echo "== v1 fixture PDF exports"
"$PYTHON" tests/e2e_fixture_v1.py --ollama-url "$OLLAMA_URL" "$@" || status=1
echo "== v0 fixture questions"
"$PYTHON" tests/e2e_fixture_questions.py || status=1
if [[ $status -eq 0 ]]; then echo "All e2e tests passed."; else echo "Some e2e tests failed." >&2; fi
exit $status
