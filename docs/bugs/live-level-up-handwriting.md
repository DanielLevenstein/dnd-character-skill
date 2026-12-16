# Handwriting recognition can misread or lose individual marks

**Open for live verification · 2026-12-16**

This issue covers transcription and field assignment. [Updating a character after review](handwritten-sheet-upgrade.md) has separate acceptance criteria. The earlier combined test mixed both outcomes.

## Reproduce

From the skill repository with the project environment active, a vision-capable Ollama server running, run the original reader with the current validation guards.

```sh
python3 tests/e2e_handwriting.py --model qwen2.5vl:7b --reader paired --no-cache
```

The [fixture description](../../tests/fixtures/existing_sheets/gaston-level-9-handwritten.md) lists the intended changes. Both v2 copies contain the same 22 marks. The reader scores observations without fetching rules or exporting a sheet.

## Evidence from the original run

The run logged 12 areas on page one and seven on page two for each ink. The outputs were recorded in `/tmp/levelup-live.txt` and the numbered logs under `output/test/level_up/`.

| Reading | Correct | Extra | Effect |
|---|---:|---:|---|
| Red, reading 2 | 13/22 | 9 | The Level crop returned both 9 and 48000. The last value won. The class lookup requested `/classes/warlock/levels/48000` and returned HTTP 400. |
| Pencil, reading 1 | 10/22 | 11 | PDF draft 3 kept 67 maximum HP, 47 current HP and 8d8 hit dice. The record retained both slot levels and the crossed-out rope, and omitted Hold Monster and both new features. |

The paired crops included nearby writing and the original print. The reader assigned every answer to the target box even when it belonged to an adjacent field. It also accepted reversed printed and handwritten values. Correctly recognized names sometimes carried the wrong operation. For example, the pencil reading called Contact Patron a change, so the code that applies additions skipped it. The scripted control already supplied correctly classified operations.

The comparison reader also stopped early in red reading 5 and pencil reading 4. The red Level box returned `1234567890?` and maximum Hit Dice returned `?d18`. Pencil returned `?` for Level. These are partial runs. Neither establishes an overall accuracy rate.

## Correction and verification

The comparison reader isolates changed ink on aligned pages. The form identifies the destination and the original print helps identify crossed-out equipment. The stroke thresholds assume the aligned 150 dpi fixtures. Unaligned photos use the contrast fallback. Invalid Level and Hit Dice readings get a second attempt with an enlarged original crop. Persistent failures stay in the log and scoring continues.

Run a fresh comparison with the following command.

```sh
python3 tests/e2e_handwriting.py --model qwen2.5vl:7b --no-cache
```

Each ink must score at least 80% independently by default. Count correct marks, subtract one for each extra, floor at zero and divide by 22. That allows four errors per copy. Use `--min-score 100` for a perfect-match check. Reports retain all missed, misread and extra marks even on a pass. A passing score never approves a character change.

Close when red and pencil each finish both pages, meet the default threshold and preserve tentative values and questions. Save both numbered reports from `output/test/handwriting/`. The older logs remain under `output/test/level_up/`. Mocked transcription tests exercise the scoring and retries. Live accuracy remains open.
