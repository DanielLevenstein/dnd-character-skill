# Creation skips running notes, rule lookups and calculations on develop

**Found:** 2026-12-19 · `develop` at `eb20da5` (also the uncommitted restructure, saved as `c8dbf92` on `feature/performance-improvements`)\
**Status:** Fix applied in the working tree only (uncommitted), not on committed develop · **Priority:** High. Blocks merging develop to main.

## Fix in progress

On 2026-12-19, at Daniel's request, "Keep JSON in memory" was removed from `SKILL.md` and the "Keep JSON in memory" section was removed from `references/file-versioning.md` in the working tree. Nothing around those lines changed. `docs/specs/file-versioning-requirements.md` item 4 still says to store JSON in working memory. Spec and skill are not edited together, so updating it is a separate TODO item. Committed develop (`eb20da5`/`2d49ea9`) and `feature/performance-improvements` (`c8dbf92`) still contain the rule.

**The removal alone did not fix the working tree.** A rerun after the edit (`output/test/performance/dist-20261219T220456650549Z.md`, one run, sonnet) still showed 1 of 4 turns using tools, no `dnd_api.py` or calculator runs, and no files written. The model read `SKILL.md`, `character-interview.md` and `rule-lookup.md`, but not `references/record/character-notes.md`, where the running-notes rule now lives. The restructure's other causes listed below remain. The fix hasn't been tested on committed develop's own `SKILL.md`.

## Summary

During a four-turn character creation conversation, the packaged skill on develop never saves the running Character Notes or its JSON companion. It also never runs `dnd_api.py` or `calculate_character_data.py`. After the first turn it makes no tool calls at all. v0.3.0 runs the same conversation with the same model and does all three. develop looks about twice as fast, but most of that saving comes from skipping this work.

## Evidence

Same harness, model, permissions and player script for each version. Claude Code CLI 2.1.353, headless, model `sonnet`, one run each. Every workspace was an isolated temp folder outside the repository, and no run read outside it. The ZIPs are the ones committed in `dist/`, plus one built from the working tree.

| Creation script | v0.3.0 (`2e8c58d`) | develop (`eb20da5`) | Working tree |
|---|---:|---:|---:|
| Total time | 62.2 s | 26.9 s | 25.9 s |
| Turns using any tool | 3 of 4 | 1 of 4 | 1 of 4 |
| `dnd_api.py` runs | 1 (turn 1, subclasses) | 0 | 0 |
| `calculate_character_data.py` runs | 2 (turn 3) | 0 | 0 |
| Files written to the player folder | `output/character_notes/Robin Character Notes.md` and `.json/Robin Character Notes.json` | none | none |
| Turns offering suggestions | 4 of 4 | 4 of 4 | 4 of 4 |

- Report: `output/test/performance/dist-20261219T214947885886Z.md` (and `.json`), with per-turn transcripts in the folder of the same name.
- An earlier run that day (`dist-20261219T213305753750Z`, v0.3.0 vs working tree) showed the same pattern. There, v0.3.0 created the notes on turn 2 and renamed them when Rowan became Robin. The working tree's replies say "I haven't made a sheet or notes file yet."
- In this run v0.3.0 first saved the notes on turn 3, so v0.3.0 also delays the save by one or two turns. It still saves before the first export, and develop never does.

## Correction: harness permissions blocked v0.3.0

An earlier version of this section said v0.3.0 also fails to save notes reliably. That was wrong. In the inference baseline `dist-20261219T221117050684Z`, v0.3.0 tried to create the notes in 2 of 3 runs with `mkdir` and `cp`, and the harness denied it, because it only allowed shell commands that start with `python3`. develop made no attempt in any run and had no denials, so the develop finding stands. The runner now allows basic file commands inside the temp workspace and marks any run with a denied tool call as **blocked**, not failed. Treat the results of `dist-20261219T220710470535Z` and `dist-20261219T221117050684Z` for v0.3.0 as blocked.

## Reproduction

```bash
bash run_live_inference_tests.sh --ref v0.3.0 --ref develop --scenario creation --repeat 3
```

The command exits nonzero when the running-notes, saved-state or calculation checks fail.

The player turns come from `tests/fixtures/creation.json`: Rowan, a human level 5 ranger, then a level and background correction, a name change to Robin with a longbow, then withdrawing the weapon. Compare these rows in the Metrics table: turns using tools, rule lookups, calculator runs and files written. The runner needs a signed-in `claude` CLI. It falls back to `~/.local/bin/claude`.

**Expected.** Once the character has a name, the running notes and companion exist in the player's folder and are updated after each answer. The calculation step runs after each answer that changes a calculated value. Subclass and class facts come from `dnd_api.py`, not memory.

**Actual.** Nothing is written and no script runs before an export is requested.

## Likely cause

Conflicting instructions introduced by the versioning work (`18a6110 Checkpoint character sheet versioning and upload protection`, between v0.3.0 and develop). This hasn't been bisected.

- `SKILL.md` line 53 on develop says "Keep JSON in memory." That sits in the section every request reads first.
- The "Keep JSON in memory" section of `references/file-versioning.md` on develop says not to save JSON in the player's folders and to use a private temp folder for tools.
- `SKILL.md` line 8 now says "start the notes and load the blank companion into memory". v0.3.0 said to copy the blank notes and companion into the notes folder.
- `calculate_character_data.py` takes a companion file path. With the companion kept in memory, the documented command has no file to run on. The model skips it rather than creating a temp file.
- The "Running character notes" section (line 102) still says to keep a notes file once the name is known. The model follows the earlier and stronger "in memory" wording and defers all saving until a draft.

In the uncommitted restructure, `SKILL.md` keeps "Keep JSON in memory" and adds "Record the name before saving character files". The running-notes rule and the `dnd_api.py` commands moved behind the routing table. The model read `references/record/character-notes.md` and still saved nothing. It never opened `rule-lookup.md`.

## Not covered

One run per version. Ability score assignment, export, uploads and updates to existing characters weren't exercised. Whether keeping JSON out of the player folder is still a requirement is a spec decision. See the file-versioning requirements in `docs/specs/`. The fix has to reconcile that rule with running notes and the calculator.

## Suggested checks for the fix

- Rerun the reproduction. Expect at least one `calculate_character_data.py` run, notes written once named, and at least one `dnd_api.py` lookup on the subclass turn.
- Add these as pass conditions for the creation scenario, so a regression fails instead of only showing up in the table.
