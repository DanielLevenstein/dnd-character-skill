# "Keep JSON in memory" stops notes, rule lookups and calculations during creation

**Found:** 2026-12-19 · `develop` at `2d49ea9` (introduced by `18a6110 Checkpoint character sheet versioning and upload protection`, after v0.3.0)\
**Status:** Instructions updated on `develop` and `feature/new-year`. Live retest pending · **Priority:** High. Blocks merging develop to main.

## Summary

The versioning work added a rule telling the model to keep the character's JSON companion in working memory instead of saving it. During a four-turn character creation conversation, the develop skill then saves no running Character Notes or JSON companion and never runs `dnd_api.py` or `calculate_character_data.py`. After the first turn it makes no tool calls at all. v0.3.0 does all three with the same model and script.

## Where the rule was

- `SKILL.md`, line 53, in "Choose the workflow", the section every request reads first: "Keep JSON in memory."
- `references/file-versioning.md`, section "Keep JSON in memory": keep JSON in the chat's working memory, don't save it in the player's folders, and use a private temp folder outside the project when a tool needs a file.
- `docs/specs/file-versioning-requirements.md`, item 4: "Store JSON model context in chat's working memory". The skill wording follows this spec item.

## Why it breaks creation

- `calculate_character_data.py` takes a companion file path. With the companion kept in memory, the documented command has no file to run on, and the model skips the calculation rather than create a temp file.
- The "Running character notes" section still says to keep a notes file once the character has a name. The model follows the earlier and stronger "in memory" wording and puts off saving anything until a draft is exported.
- With nothing on disk, the model also stops making rule lookups and answers from memory.

## Evidence

The evidence comes from the live runs recorded in `docs/bugs/creation-skips-notes-lookups-and-calculations.md` (on `feature/inference-test`, `ee003cf`). Each run used the Claude Code CLI headless with model `sonnet`, an isolated temp workspace and the ZIPs committed in `dist/`.

| Creation script, one run each | v0.3.0 (`2e8c58d`) | develop (`eb20da5`) |
|---|---:|---:|
| Total time | 62.2 s | 26.9 s |
| Turns using any tool | 3 of 4 | 1 of 4 |
| `dnd_api.py` runs | 1 | 0 |
| `calculate_character_data.py` runs | 2 | 0 |
| Files written to the player folder | Character Notes `.md` and `.json` | none |

- Report: `output/test/performance/dist-20261219T214947885886Z.md`.
- In the inference baseline `dist-20261219T221117050684Z`, v0.3.0 tried to save the notes in 2 of 3 runs but the harness blocked its shell commands. develop made no attempt in any run, so the develop finding stands.
- develop looks about twice as fast, but most of that comes from skipping this work.

## Reproduction

```bash
bash run_live_inference_tests.sh --ref v0.3.0 --ref develop --scenario creation --repeat 3
```

The script is on `feature/inference-test`. The player turns come from `tests/fixtures/creation.json`: Rowan, a human level 5 ranger, then a level and background correction, a rename to Robin with a longbow, then withdrawing the weapon.

**Expected.** Once the character has a name, the running notes and JSON companion exist in the player's folder and are updated after each answer. The calculator runs after each answer that changes a calculated value. Class and subclass facts come from `dnd_api.py`.

**Actual.** Nothing is written and no script runs before an export is requested.

## Fix

On both branches, "Keep JSON in memory." was removed from `SKILL.md` line 53 and the "Keep JSON in memory" section was removed from `references/file-versioning.md`. `SKILL.md` line 8 was also reverted to the v0.3.0 wording (see below). Nothing else in the skill changed. `TODO.md` tracks updating spec item 4 in a separate change.

This fix hasn't been rerun on `feature/new-year`. When the same removal was applied to the restructured skill (the work saved on `feature/inference-test`), one rerun (`dist-20261219T220456650549Z`) still showed no lookups, calculator runs or saved files. There the running-notes rule had moved to a file the model didn't read, so that result may not carry over to this branch.

## Related wording: `SKILL.md` line 8

Line 8 pushed the model the same way. On develop it said to "start the notes and load the blank companion into memory". At Daniel's request, `feature/new-year` restores the v0.3.0 phrase: "copy the blank notes and companion once as described under Running character notes". Only that phrase changed. The rest of line 8 keeps develop's wording, including its link to `references/file-versioning.md`.
