# Reduce the size of the skill to make it faster

Proposed design · 19 December 2026 · Measured on `develop` at `f6ab297` (working tree)

**Status:** For review. This document changes nothing in the skill. Per `CLAUDE.md`, the refactoring it proposes needs human approval before anyone edits `.agents/skills/create-dnd-character-sheets/`.

## Summary

A full session that creates a character and exports a Fancy sheet tells the model to read about **131 KB of instructions (roughly 33,000 tokens)** before it sees any character data, and about 151 KB when it also recommends options or looks up a rule. That is 83–95% of all the Markdown in the skill. `SKILL.md` alone is 20.8 KB and is loaded on every run.

The goal is to cut what a session reads by more than half without dropping any rule Daniel has stated. The plan has four parts:

1. Turn `SKILL.md` into a short core plus a routing table, about 8 KB.
2. Split the two largest references by task, so each path loads only what it needs.
3. Give every rule exactly one home, and drop prose for rules a script already enforces.
4. Remove files the skill no longer uses from the package, and fix broken links.

Each part is measured on its own against the v0.3.0 baseline, as item 0 of the [roadmap candidates](../roadmap/roadmap-candidates-from-experiment.md) requires.

## Why size matters here

The [roadmap candidates](../roadmap/roadmap-candidates-from-experiment.md) record that the character-consistency experiment was rolled back for a substantial performance hit, too many clarification questions and excessive caution. The cause was not established. Two measurements point at instruction size and tone:

| Branch | `SKILL.md` bytes | Change from v0.3.0 | "Never / always / must" in `SKILL.md` | All skill Markdown | All skill Python |
| --- | ---: | ---: | ---: | ---: | ---: |
| v0.2.2 | 21,209 | −7% | – | 154,917 | 157,191 |
| v0.3.0 (baseline) | 22,838 | – | 20 | 165,245 | 177,908 |
| experiment v1 | 32,805 | +44% | – | 178,291 | 164,806 |
| experiment v2 | 21,892 | −4% | – | 159,547 | 161,521 |
| experiment v5 | 37,019 | +62% | 36 | 193,613 | 229,890 |
| `develop` now | 20,775 | −9% | 18 | 158,587 | 190,971 |

Sizes come from `git ls-tree -l` for the skill folder, excluding `__pycache__`. The roadmap's 47–75% figure compares against v0 of the experiment; the table compares against the v0.3.0 tag.

Size costs time in three ways:

- **Reading.** Every instruction byte is processed on each turn it stays in context. A local 7B model (the live tests use `qwen2.5:7b` with a 16,384-token context) pays this most.
- **Round trips.** Each linked file is a separate tool call. `sheet-export.md` links 13 other files, and `chat-workflow.md` links back to `SKILL.md`.
- **Deliberation.** More absolute rules mean more checks before each reply. The experiment nearly doubled the absolute rules in `SKILL.md` (20 to 36), which fits the "excessive caution" finding, though it does not prove it.

`develop` is already back below the baseline for `SKILL.md`. The point of this design is to go further, and to stop the next ported feature from adding the growth back.

## What the model reads today

### File sizes (instruction files)

| File | Bytes | ≈ Tokens | Loaded when |
| --- | ---: | ---: | --- |
| `SKILL.md` | 20,775 | 5,200 | Every run |
| `references/sheet-export.md` | 28,693 | 7,200 | Every export, including the first draft |
| `assets/templates/README.md` | 19,387 | 4,800 | Every export ("Read the template instructions before rendering") |
| `references/character-notes.md` | 14,306 | 3,600 | Every creation or update |
| `references/building-well-rounded-characters.md` | 12,314 | 3,100 | When recommending options |
| `references/character-data.md` | 11,948 | 3,000 | After every answer (calculation step) |
| `references/editable-appendix.md` | 9,048 | 2,300 | Fancy export |
| `assets/templates/question_template.md` | 7,557 | 1,900 | Every creation |
| `references/file-management.md` | 6,759 | 1,700 | Every export |
| `references/extended-character-sheet.md` | 6,622 | 1,700 | Extended export |
| `references/rule-lookup.md` | 5,541 | 1,400 | Non-SRD options, third-party books |
| `references/pdf-field-draft.md` | 4,695 | 1,200 | First draft |
| `references/file-versioning.md` | 4,151 | 1,000 | Every run ("Read … before you start") |
| `references/dynamic-spells.md` | 2,554 | 600 | Dynamic or Extended export |
| `references/chat-workflow.md` | 1,801 | 500 | Hosted chat |
| `assets/examples/README.md` | 1,510 | 400 | Fancy spell layout |
| `Character Notes Template.md` + `.json` | 2,093 | 500 | Every creation |
| **Total** | **158,587** | **39,600** | |

Tokens are estimated at 4 bytes per token. Treat them as a guide, not a count.

### Bytes read per path

| Path | Files | Bytes | ≈ Tokens |
| --- | --- | ---: | ---: |
| Create a character (questions only) | `SKILL.md`, file-versioning, question template, character-notes, character-data, notes template | 60,830 | 15,200 |
| …plus recommendations and rule lookup, which most creations hit | + building-well-rounded, rule-lookup, chat-workflow | 80,486 | 20,100 |
| First draft (Modern) | sheet-export, templates README, file-management, pdf-field-draft | 59,534 | 14,900 |
| Final Fancy export | + editable-appendix, examples README | 10,558 | 2,600 |
| **Create and export Fancy, end to end** | questions only | **130,922** | **≈ 32,700** |
| …with recommendations and rule lookup | | 150,578 | ≈ 37,600 |

The export path is the biggest single cost. A Modern first draft reads 59.5 KB, of which only parts of `sheet-export.md` and the templates README concern Modern at all.

### Where the big files spend their bytes

| Section | Bytes | Note |
| --- | ---: | --- |
| `sheet-export.md` › Template selection | 8,057 | All layouts in one section, read for every export |
| `building-well-rounded` › Class recommendations | 6,435 | Every class, read for any one class |
| `character-notes.md` › JSON companion | 6,396 | Key-by-key prose for a JSON file that is itself in the package |
| `SKILL.md` › Follow-up question templates | 5,220 | Mostly spell grouping per layout, which is export detail |
| `SKILL.md` › Running character notes | 4,420 | Repeats `character-notes.md` |
| `character-data.md` › Calculate after each answer | 4,227 | The script already does the calculation |
| `templates/README.md` › intro + blank-sheet versions + manual assembly | 7,173 | Maintainer and fallback material, read on every export |
| `templates/README.md` › Dynamic v1 | 2,723 | Read even for Modern |

### Duplicated rules

The same rule appears in several files. Each copy costs bytes and risks drift.

| Rule | Files that state it |
| --- | --- |
| Uploads go to `input/uploads/` | 7: `SKILL.md`, chat-workflow, extended, file-management, file-versioning (2×), rule-lookup (2×), sheet-export |
| Questions and Answers log format | 7: `SKILL.md` (3×), character-notes (3×), chat-workflow, pdf-field-draft, sheet-export, notes template, question template (2×) |
| Prepared / Unprepared spell groups | 5: `SKILL.md` (2×), character-notes (3×), extended, notes template, templates README |
| `prepared_limit` and "Granted by" | `SKILL.md` and character-notes |
| Spell text never from memory | `SKILL.md` (3×) and character-notes |
| 8 pt / 6 pt font floor and table overflow | `SKILL.md` and sheet-export (2×) |
| Default Modern as first-draft layout | 5 files |

### Broken or stale links

These cost round trips when the model tries to follow them:

- `sheet-export.md` links `template-style.md`, which does not exist.
- `assets/examples/README.md` mentions "the Mara samples", which are not in the package, and calls two sheets "Fancy v3", a template that is not shipped.
- `editable-appendix.md` also refers to "Bera's Fancy v3 example".

### Package contents that the model doesn't need

The ZIP is 2.4 MB (56 files, 4.48 MB uncompressed). Binary assets don't enter context unless opened, but they slow install and upload, and a model that opens an example PDF pays for a whole sheet.

| Item | Bytes | Used by scripts | Note |
| --- | ---: | --- | --- |
| 4 example Fancy PDFs | 2,163,271 | No | Referenced only by examples README and editable-appendix |
| Character Notes Template v0, v1, v2 (`.docx`) | 55,039 | No | Superseded by v3 |
| Appendix Template Extended v1 (`.docx`) | 18,109 | No | Superseded by v2 |
| Appendix Template Dynamic v0 (`.pdf`) | 14,952 | No | One test reference |
| Character Template Fancy.v2 (`.pdf`) | 53,453 | No | One test reference; v4 is current |
| `scripts/field_questions.py` | 3,555 | No | Imported only by `tests/fixture_questions.py` |

Removing all of these would cut the uncompressed package by about 52%. See open question 3 before removing old templates.

## Design

### Principle: one home per rule, loaded only on its path

Every rule lives in exactly one file. `SKILL.md` holds only rules that apply on every path. Everything else sits behind a link that names the situation it covers, so the model opens it only when that situation arises.

### 1. `SKILL.md` becomes a core plus a router (target ≤ 8 KB)

Keep in `SKILL.md`, stated once and briefly:

- The rules edition default (2024) and source permissions.
- Record a choice only when the player makes, accepts or delegates it.
- Spell text always comes from `dnd_api.py` or the original source, never from memory.
- Never name a stage to the player.
- New characters start at full HP with no Hit Dice spent.
- One running notes file per character, and where it lives.
- Ask only when the answer changes the requested sheet.

Then a routing table, one row per task, with the files to open:

| When | Open |
| --- | --- |
| Creating a character | Relevant section of `references/character-interview.md` (see [five routes](skill-file-structure.md#character-interview)), character-notes |
| Recording an answer | character-data (calculation) |
| Recommending options | building-well-rounded (the class's own file, see step 2) |
| Unfamiliar or non-SRD option | rule-lookup |
| Updating an existing character | file-versioning |
| Saving or sharing any file | file-versioning |
| First draft or export | export core, then the layout's own file |
| Player has seen the first draft | `references/character-interview.md#stage-5-review-the-first-draft` |
| Blank sheets | blank-sheets reference |

Move out of `SKILL.md`:

| Current section | Bytes | Moves to |
| --- | ---: | --- |
| Record confirmed base ability scores | 1,142 | character-data |
| Generate blank character sheets | 553 | a new blank-sheets reference, with the manual assembly from the templates README |
| Spell grouping per layout (in Follow-up question templates) | ≈ 2,600 | each layout file |
| Running character notes | 4,420 | character-notes (most is already there) |
| Spell text API details (edition flags, triggers, `NOT IN API`) | ≈ 1,800 | rule-lookup, which already covers the API |

### 2. Split the large references by task

| Today | Proposed | Effect on a Modern first draft |
| --- | --- | --- |
| `sheet-export.md` (28.7 KB) | An export core (first draft, base PDF checks, font floor, overflow) plus one file per layout: Classic/Modern, Fancy, Extended, Dynamic, Word, Christmas/custom | Reads core + Modern only |
| `templates/README.md` (19.4 KB) | Model-facing template selection moves to the layout files. Blank-sheet versions and manual assembly move to the blank-sheets reference. Typography and history stay in the README for maintainers. | Not read on export |
| `building-well-rounded-characters.md` (12.3 KB) | General method (≈ 5.9 KB) plus one short section per class that the model opens by heading | Reads the method and one class |
| `character-notes.md` (14.3 KB) | Keep the section rules. Replace the 6.4 KB JSON prose with a short key table, since the JSON template ships alongside it | ≈ 8 KB |

Target: a Modern first draft reads under 20 KB instead of 59.5 KB.

The CLAUDE.md asks for proposed refactoring as "human-readable modular instructions". This step is that: each layout file is a self-contained module a person can review alone.

### 3. Let scripts carry the rules they enforce

Several rules are already checked by code: spell groups against JSON lists, `prepared_limit`, font floors, missing triggers. For each one, the instruction should say which command to run and what its error means, not restate the rule. The script's error message becomes the instruction the model sees, only when it is needed.

The two largest scripts, `layout_appendix.py` (41.7 KB) and `fill_base_sheet.py` (38.1 KB), cost about 20,000 tokens if the model opens them to learn their inputs. Each script's `--help` should list its arguments and the JSON keys it reads, so the model never needs the source. A test should check that `--help` runs for every script.

### 4. Prune the package and fix links

- Fix or remove the three broken references above.
- Decide on the legacy templates and example PDFs (open questions 3 and 4).
- Move `field_questions.py` out of `scripts/` into `tests/`, since only a test imports it.

### 5. Guard the size

Add a unit test that fails when:

| Measure | Today | Budget |
| --- | ---: | ---: |
| `SKILL.md` | 20,775 | 8,000 |
| Any single reference | 28,693 | 10,000 |
| Create-and-export-Fancy path (files the routing table names) | 130,922 | 55,000 |
| All skill Markdown | 158,587 | 100,000 |
| Absolute rules ("never / always / must") in `SKILL.md` | 18 | 12 |

Raising a budget should be a deliberate change with its own CHANGELOG line. A feature ported from the experiment should replace text where it can, not only add it.

## Rollout and measurement

Port one step at a time, as roadmap item 0 asks. Before each step and after it, record:

- File sizes and path totals (a small script can produce the tables in this document).
- `run_performance_tests.sh` for PDF timings, and the question-generation suite for live model timing.
- The live end-to-end test: time per turn, number of clarification questions, and whether the model still offers suggestions.

| Phase | Change | Behavior risk |
| --- | --- | --- |
| 0 | Record the baseline on `develop` and v0.3.0 | None |
| 1 | Fix broken links, prune package, move `field_questions.py`, add `--help` checks | Very low |
| 2 | Split `sheet-export.md` and the templates README by layout | Low: same text, new homes. Fixture population and both font suites must still pass |
| 3 | Rewrite `SKILL.md` as core plus router; move sections out | Medium: the model must still find each rule. Run the live test |
| 4 | Remove duplicates; replace script-enforced prose with commands | Medium. Run the live test and the Saint Nicolas probe |
| 5 | Add the size-budget test | None |

Roll a phase back if the live test gets slower, asks more questions, or misses a rule that the previous phase followed.

## What this design does not change

- No rule Daniel has stated is dropped. Each moves to one home or is enforced by a script.
- `docs/specs/` stays the source of truth. If a move would change behavior that a spec defines, the spec wins and the move is revised.
- Templates, fixtures and the PDF output are unchanged.

## Open questions for Daniel

1. **Budgets.** Are 8 KB for `SKILL.md` and 55 KB for a full session the right targets, or should the first pass aim lower?
2. **Disk cache.** `SKILL.md` says "Skip the disk cache" for `dnd_api.py`. The speed fixes approved on 16 December included always passing `--cache`. Uncached API calls slow every spell lookup. Which is intended on `develop`?
3. **Legacy templates.** Do upgrades need Character Notes v0–v2, Extended v1, Dynamic v0 or Fancy v2 to recognise older player files? If so, they could move to a separate, optional download instead of the skill ZIP.
4. **Example PDFs.** The four Fancy examples are 2.2 MB, half the package. Would one example, or text excerpts in the layout file, do the same job?
5. **Class recommendations.** Split per class inside one file (opened by heading), or one file per class?
