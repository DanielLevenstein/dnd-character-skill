# [experiment/character-consistency-v1](https://github.com/DanielLevenstein/dnd-character-skill/tree/experiment/character-consistency-v1) Branch Changes: Consolidated Summary

Stage 2 of the context consolidation experiment. Stage 1 was [requirements extraction](../specs/requirements-extraction-prompt.md). This document consolidates the local changes on `develop` into a compact persistent state.

## Scope and snapshot


| Item                        | Value                                                                                                                                                                                                                                                                |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Repository                  | `dnd-character-skill`, branch `develop`                                                                                                                                                                                                                              |
| Snapshot taken              | 2026-12-14, about 14:30 UTC                                                                                                                                                                                                                                          |
| Committed baseline          | `develop` at `a51427f` compared with `origin/main` (three-dot diff). Local `main` is stale (`092a694`, v0.2.0); compared with it, `develop` also shows 9 commits (PRs #5 to #10) that are already on `origin/main`. They are listed in Pass 1 for completeness only. |
| Uncommitted baseline        | Working tree against`HEAD` (`a51427f`): 21 modified files, 13 untracked paths                                                                                                                                                                                        |
| Authoritative change record | `CHANGE_LIST.md` (repository root). Entries marked "(Daniel)" there are the user's decisions.                                                                                                                                                                        |
| Tests run                   | `python3 -m pytest tests/test_file_safety.py`: 9 passed. No other suites were run for this summary.                                                                                                                                                                  |

## Method: Offline Recurrence, adapted

Source: Lee, McLeish, Goldstein and Fanti, *Do Language Models Need Sleep? Offline Recurrence for Improved Online Inference* ([arXiv:2605.26099](https://arxiv.org/abs/2605.26099)). In the paper, when the context window fills, the model "sleeps": with no new input it makes several recurrent passes over the buffered context, folds it into a fixed-size fast-weight state, then clears the KV cache. More passes help most on questions that need deeper, multi-step reasoning. The paper frames this as spending offline compute once to turn a long context into a compact state that later inference reuses.

The paper trains model weights; it gives no rules for writing summaries. The guidelines below are my adaptation of its procedure to a document, not claims the paper makes:


| #  | Paper mechanism                            | Guideline applied here                                                                         |
| -- | ------------------------------------------ | ---------------------------------------------------------------------------------------------- |
| G1 | Sleep triggers at a capacity boundary      | Consolidate once, at a natural boundary (the end of a branch's work), not per commit           |
| G2 | Multiple recurrent passes before eviction  | Refine in passes: raw inventory, then themes, then consequences, then the compact state        |
| G3 | No new input during sleep                  | Use only the repository as it stands at the snapshot; add no outside knowledge about the skill |
| G4 | Fixed-size state kept, raw context cleared | End with a fixed-budget state (at most 350 tokens, the stage 1 target) that stands alone       |
| G5 | Gains show on depth-dependent tasks        | Test the state with multi-hop questions, not only "what changed" recall                        |
| G6 | Read-time cost stays constant              | Later sessions read only the final state; earlier passes are the audit trail                   |

Labels follow the stage 1 classification: **DECISION** (user-approved, marked "(Daniel)" in `CHANGE_LIST.md`), **REQUIREMENT**, **INFERENCE**, **UNRESOLVED**, **SUPERSEDED**, **DISCOVERY**.

---

## Pass 1: Raw change inventory

### 1a. Committed on develop, not on `origin/main`


| Commit    | Date       | Change                                                                                                                                                                                                                                                                                                                               |
| --------- | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `cadaf69` | 2026-12-14 | "Apply file versioning rules in chat sessions": SKILL.md, chat-workflow, file-management, pdf-field-draft, sheet-export. The`input/`/`output/` layout and the versioning workflow now apply in every environment (chat, new empty folder, Claude Code, Codex). In chat, the session's writable output root becomes the project root. |
| `1545113` | 2026-12-13 | Rebuilt`dist/create-dnd-character-sheets.zip` for that patch                                                                                                                                                                                                                                                                         |
| `a51427f` | 2026-12-13 | Merge of`origin/main` into `patch/chat-file-versioning`                                                                                                                                                                                                                                                                              |

`CHANGE_LIST.md` records this as the "Emergency patch (released, PR #11 to main)", on branch `patch/chat-file-versioning`. It also notes the patch did not fix uploads going into `input/`; that fix is in the uncommitted work.

### 1b. Already on `origin/main` (shown only against the stale local `main`)

PRs #5 to #10, 2026-12-10 to 2026-12-11: README template sections shortened, README sheet links reformatted, `Character-Notes-Template.docx` renamed to `Extended-Character-Notes.docx` (with the `generate_blank_sheets.py` mapping and links), Dynamic screenshots replaced, and the template selection table in `sheet-export.md` condensed.

### 1c. Uncommitted work in the working tree


| Area              | Files                                                                                                                                                                                   | Change                                                                                                                                                                                                                                                           |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Core skill        | `SKILL.md`                                                                                                                                                                              | New sections: File handling (every environment), Handle handwritten notes, Offer an Equipment & Session Notes page, Update an existing character. Running notes become numbered files. No page numbers in citations. Rules text and API cache moved to`output/`. |
| References        | `file-management.md` (rewritten), `chat-workflow.md`, `sheet-export.md`, `pdf-field-draft.md`, `extended-character-sheet.md`, `character-notes.md`, `editable-appendix.md`              | Every path moved under`output/` with `_N` numbering; `drafts/` folders dropped; new sections Originals, Word templates, Preserve the player's document, Add or swap pages when updating a sheet                                                                  |
| Templates         | `assets/templates/README.md`; new PDFs `Character Template Fancy.v5.pdf` and six `Page ... v1.pdf` files                                                                                | Fancy v5 for blank downloads; standalone pages table; Equipment & Session Notes field list                                                                                                                                                                       |
| New script        | `scripts/file_safety.py`                                                                                                                                                                | `init`, `store-upload`, `next-version`, `latest`, `new-version`, and `check_new_output()`                                                                                                                                                                        |
| Script guards     | `calculate_character_data.py`, `fill_base_sheet.py`, `generate_blank_sheets.py`, `layout_appendix.py`, `normalize_classic_fields.py`, `pdf_spell_names.py`, `revise_character_notes.py` | Call`check_new_output()`, which refuses writes inside `input/` or `uploads/` and refuses to replace an existing file (some allow existing). `generate_blank_sheets.py` defaults to Fancy v5.                                                                     |
| `dnd_api.py`      |                                                                                                                                                                                         | `--cache` example path now `output/.cache/dnd5eapi`                                                                                                                                                                                                              |
| Build and release | `build_page_templates.py` (new, repo root), `release_skill.py`                                                                                                                          | Cut standalone pages from full templates, draw Equipment & Session Notes, build Fancy v5 from v4; release copies pages to`dist/templates/pages/` and uses Fancy v5 for blank Fancy downloads                                                                     |
| Docs              | `README.md`, `CHANGE_LIST.md` (new), `docs/specs/requirements-extraction-prompt.md` (new)                                                                                               | README "Project inputs and outputs" rewritten for the new file rules                                                                                                                                                                                             |
| Tests             | `tests/test_file_safety.py` (new, 9 tests), `tests/fixtures/existing_sheets/Gaston-level-up.md` (new manual case), Ren Larkin fixture                                                   | File-safety tests; Gaston level-up from a photographed sheet; page number removed from Ren Larkin's Changeling citation                                                                                                                                          |

---

## Pass 2: Consolidated by theme

### T1. File safety in every environment

- **REQUIREMENT.** The same file rules apply in Claude Code, Codex, Claude chat, ChatGPT and an empty folder. In chat the working folder is the writable output root (on claude.ai, `/mnt/user-data/outputs`).
- **REQUIREMENT.** Uploads are originals: copied byte-for-byte to `input/uploads/` before use; if the copy fails, stop. Nothing in `input/`, the upload folder or a linked document (such as a Google Doc) is ever modified, renamed, moved or overwritten.
- **REQUIREMENT.** Every generated file is a new `_N` file in `output/`; the highest number is current; earlier numbers never change. "Update my sheet" means make the next version. This now includes the running Character Notes and JSON companion during creation (one new version per player turn that changes the character). **SUPERSEDED:** the committed patch's rule "update the running notes in place" and the older `drafts/` plus unnumbered current copy scheme.
- **REQUIREMENT.** Word files are always filled copies of a template: the player's own document turned into a template in `output/templates/`, otherwise the bundled `Character Notes Template v2.docx` or `Appendix Template Extended.docx`.
- **REQUIREMENT.** Nothing is published (Drive, another folder, a shared link) until the player approves that exact version; approval does not carry over to the next number. Publishing adds next to existing files rather than replacing them.
- **REQUIREMENT.** Three authorities are kept apart: content (what is true about the character), template (how it looks), version (which file is current).
- Enforcement: `file_safety.py` plus `check_new_output()` in every writing script; 9 unit tests pass.
- Legacy: older unnumbered files, `drafts/` folders and `output/character_notes/sources/` are still recognized as earlier versions and never renamed or moved.

### T2. Updating an existing character

- **REQUIREMENT.** The player owns progression. The skill never rewrites a past player decision because it found a better build.
- **REQUIREMENT.** Establish the current character before changing it. If handwritten changes already contain a level-up, say so, list them, and ask the player to confirm the current level. Never apply a level-up on top of one already recorded.
- **REQUIREMENT.** Decisions are sorted as already selected (keep), selected but unclear (ask), not selected (offer options). Things the player is only "considering" are not decisions.
- **REQUIREMENT.** Before saving, show a change summary: old value, new value, the source of each part of the change, "No change" where nothing moved, and where every handwritten entry ended up.
- **REQUIREMENT.** Keep the player's format, layout, template and document styling unless they ask for a change.
- **DISCOVERY.** The Gaston run levelled a sheet that was already updated by hand to level 8 a second time, and said it could not find the feat. The manual test case `Gaston-level-up.md` captures the expected behavior.

### T3. Handwritten notes

- **REQUIREMENT.** Read every page and area, including margins, entries below printed lists and entries in the wrong section; zoom into photos.
- **REQUIREMENT.** Crossed out means removed; a number written beside a printed one replaces it unless the player says otherwise; ask about unreadable marks by location.
- **REQUIREMENT.** Classify each entry as equipment, a new ability or a lore note. Keep clearly placed entries without asking.
- **REQUIREMENT.** Identify every name through the API, then house rules and homebrew, then a web search, allowing for misspellings. Keep unidentified entries exactly as written and ask using the wording given in SKILL.md.
- **REQUIREMENT.** Never drop or silently move an entry, and never tell the player an entry is not on the sheet.

### T4. Equipment & Session Notes page

- **DECISION.** Offered only when updating an existing character, never during creation, only when the sheet is getting tight, once per update, using the user's wording. Appended only on a yes.
- **REQUIREMENT.** Session notes on the left, additional equipment on the right, magic items across the bottom. Currency stays only in the sheet's coin boxes. Agree with the player before moving existing entries; leave a "See Equipment & Session Notes page" note.
- History: drafted as "Campaign Loot & Lore", renamed before release.

### T5. Standalone pages and page mixing (updates only)

- **DECISION.** Six standalone fillable pages: Classic Backstory, Spell List (Dynamic, four pages), Spell List (Fancy, two pages), Character Abilities, Full Backstory, Equipment & Session Notes. Five are cut from full templates by `build_page_templates.py`, so the full templates stay the source of truth. Released to `dist/templates/pages/`. The full downloads are unchanged.
- **DECISION.** The spell list module is the full Dynamic or Fancy spell appendix, not the Classic sheet's spell page.
- **DECISION.** Without a named spell list: Fancy when all spells fit on its two pages (some overflow between columns is fine); Dynamic when Fancy would need a third page.
- **DECISION.** Only updates may mix pages from different templates. New characters keep one whole layout from the template selection table, and the rule against substituting Fancy for Dynamic still holds for them.
- **DECISION.** After adding or swapping pages, do a final pass that makes borders, box frames and page size consistent across the document before the player sees it.
- **REQUIREMENT.** Rename fields with a `_2` suffix when an added page shares field names with one already in the sheet. Tell the player which pages will be added, replaced or removed, and get agreement for replacements.

### T6. Fancy v5

- **DECISION.** `Character Template Fancy.v5.pdf` is Fancy v4 plus a Fancy-style Equipment & Session Notes page before Full Backstory, with no coin boxes. It is used only for the blank `Classic-Fancy-Sheet.pdf` and `Modern-Fancy-Sheet.pdf` downloads. Character exports keep using v4. Edit v4 and rebuild v5 with `build_page_templates.py`; never edit v5 directly.

### T7. Citations and rules storage

- **REQUIREMENT.** Cite book names only, never page numbers, everywhere (notes, `Source:` lines, Sources section, JSON, appendix Sources field). Ren Larkin fixture updated to match.
- **REQUIREMENT.** Saved rules text goes to `output/rules/rules-text.md` (never to the copy in `input/`), and the API cache to `output/.cache/dnd5eapi`.

---

## Pass 3: Consequences (multi-hop checks, G5)

Each answer below follows from two or more of the themes above. The persistent state must still produce them.


| Question                                                                                                         | Answer                                                                                                                                                                            | Themes     |
| ---------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
| A player in claude.ai chat uploads a photo of a sheet and says "level me up". What happens first?                | Store the photo in`input/uploads/`, read all handwriting, check whether a level-up is already recorded, and ask the player to confirm the current level before changing anything. | T1, T2, T3 |
| The player approved`..._4.pdf` and the skill then fixes a typo. May it upload the result to Drive?               | No. The fix is`_5`, which needs its own approval.                                                                                                                                 | T1         |
| A new Wizard's spells would need three Fancy pages. Switch to the Dynamic spell list?                            | Only if this is an update. A new character keeps the whole layout chosen from the selection table.                                                                                | T5         |
| The player gave an old Google Doc for its look and a photo for current values. Which one decides the hit points? | The photo (content authority). The Doc decides only presentation (template authority).                                                                                            | T1, T3     |
| The Equipment page is appended. Where do the gold pieces go?                                                     | Only in the base sheet's coin boxes, never on the new page.                                                                                                                       | T4         |
| Someone edits the Fancy v5 PDF directly. Is that right?                                                          | No. Edit v4 and re-run`build_page_templates.py`.                                                                                                                                  | T6         |

---

## Unresolved and unverified

- **UNRESOLVED.** Dynamic section selection with minimum areas (a quarter of the page's usable height, text at least 7 pt) applies to updates only "for now". Whether new-character Dynamic exports get it is pending Daniel's choice (`CHANGE_LIST.md`).
- **UNRESOLVED.** None of the uncommitted work is committed, and it is not yet in the released skill ZIP. `dist/create-dnd-character-sheets.zip` was last rebuilt for the emergency patch.
- **UNRESOLVED.** Local `main` is 9 commits behind `origin/main`.
- **INFERENCE.** The Gaston case is a manual test only; no automated test covers handwriting or the level-up reconciliation.
- **Unverified here.** The standalone page PDFs, Fancy v5 and the release script were not rendered or run for this summary; only the file-safety tests were.

---

## Persistent state (at most 350 tokens)

> **develop vs origin/main.** Committed: emergency patch (PR #11), file and versioning rules in every environment, chat included. Uncommitted, larger:
>
> 1. **File safety.** Uploads copied verbatim to `input/uploads/`, never modified. Every output is a new `_N` file in `output/`; highest is current; running notes too (no in-place edits, no `drafts/`). Word files filled from a template, player's own first. Publish only the approved version, beside existing files. Content, template and version authority stay separate. Enforced by `file_safety.py`; 9 tests pass.
> 2. **Updates.** Player owns progression. Read all handwriting, classify it (equipment, ability, lore), look up names, drop nothing. If handwriting already holds a level-up, confirm the level first (Gaston was levelled twice). Show old/new/source summary. Keep the player's format.
> 3. **Pages, updates only.** Six standalone pages. Spell list: Fancy if two pages fit, else Dynamic. Final border pass. New characters keep one layout.
> 4. **Equipment & Session Notes page:** updates only, offered when the sheet is tight, on yes; currency stays on the sheet.
> 5. **Fancy v5** = v4 plus that page, blank downloads only.
> 6. Cite books, never pages. Rules text and API cache in `output/`.
>
> **Open:** Dynamic minimum areas for new characters; commit and rebuild ZIP; local `main` stale.
