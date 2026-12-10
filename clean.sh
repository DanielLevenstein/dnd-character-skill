#!/usr/bin/env bash
# Remove the model's generated context so the next run starts fresh:
#   - everything under output/ (sheets, notes, logs, drafts), hidden files and folders included
#   - __pycache__ and .pytest_cache folders, .DS_Store files and Word "~$" lock files anywhere
# Tracked files, input/ (your rules and house rules), dist/, .git, .vscode and virtualenvs are kept.
# Usage: ./clean.sh          list what would be removed (dry run)
#        ./clean.sh --yes    remove it
set -euo pipefail
cd "$(dirname "$0")"

apply=false
case "${1:-}" in
  --yes) apply=true ;;
  "") ;;
  *) echo "Usage: $0 [--yes]" >&2; exit 2 ;;
esac

# Untracked and ignored files under output/, hidden ones included; tracked files stay.
if $apply; then git clean -f -d -x -q -- output; else git clean -n -d -x -- output; fi

# Caches and OS/Office leftovers anywhere in the project, outside .git and virtualenvs.
junk=()
while IFS= read -r -d '' path; do junk+=("$path"); done < <(
  find . \( -path ./.git -o -path './.venv*' -o -path ./node_modules \) -prune -o \
    \( \( -type d \( -name __pycache__ -o -name .pytest_cache \) \) -o \
       \( -type f \( -name .DS_Store -o -name '~$*' \) \) \) -print0)
for path in "${junk[@]+"${junk[@]}"}"; do
  if git ls-files --error-unmatch -- "$path" >/dev/null 2>&1; then continue; fi  # never touch tracked files
  if $apply; then rm -rf -- "$path"; else echo "Would remove ${path#./}"; fi
done

mkdir -p output
$apply && echo "Cleaned." || echo "Dry run. Re-run with --yes to remove these."
