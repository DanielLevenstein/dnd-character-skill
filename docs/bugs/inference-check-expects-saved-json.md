# Inference test fails saved notes when the JSON companion is elsewhere

**Open · Test runner on `feature/inference-test` · December 21, 2026**

The check "running notes saved once named" passes only if both a Markdown notes file and a JSON file in `output/character_notes/.json/` exist. The feature/new-year instructions tell the model to keep the JSON companion in model context. A run that follows them cannot pass, so the inference score understates that version.

## Result

| Inference run | Files saved | Check |
| --- | --- | --- |
| feature/new-year, creation 2, turn 2 | `Rowan.md`, `Rowan.json` | Failed |
| feature/new-year, creation 2, turns 3 and 4 | `Robin.md`, `Robin.json` | Failed |

This run put its JSON beside the notes, not in `.json/`. The check that compares saved state with the conversation was then skipped, because no companion was found. The other two feature/new-year runs and all three v0.2.2 runs saved nothing and failed correctly. See [missing notes](inference-notes-not-saved.md).

## Cause

In `tests/dist_performance.py` at `ee003cf`, `find_companion` looks only in `output/character_notes/.json/`, and `turn_checks` requires both files.

## Reproduce

Create a workspace with `output/character_notes/Rowan.md` and no `.json/` folder, then call `turn_checks` for a creation turn. The notes check fails.

## Acceptance criteria

1. Score the notes file and the JSON companion as separate checks.
2. Require a saved companion only for versions whose instructions ask for one.
3. Check saved state from the Markdown notes when there is no companion.
4. Rescore the saved v0.2.2 output if the checks change, so the baseline stays comparable without a new live run.
