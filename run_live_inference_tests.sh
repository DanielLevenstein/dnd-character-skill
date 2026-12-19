#!/usr/bin/env bash
# Live inference test: drive the packaged skill through scripted player conversations with a
# real model and fail when required steps are skipped or the saved character state is wrong.
# Defaults: the working tree, Claude Code, model sonnet. Pass --ref, --model, --scenario or
# --repeat to override (for example --ref v0.3.0 --ref develop).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT" || exit 1
source "$ROOT/tests/python_env.sh"
args=("$@")
[[ " ${args[*]-} " == *" --ref "* ]] || args+=(--ref WORKTREE)
[[ " ${args[*]-} " == *" --live "* ]] || args+=(--live claude)
[[ " ${args[*]-} " == *" --model "* ]] || args+=(--model sonnet)
exec "$PYTHON" tests/dist_performance.py "${args[@]}"
