# Roadmap candidates from the character-consistency experiment

**Status:** Proposed list for developer review. It does not edit `ROADMAP.md`.\
**Prepared:** 2026-12-19\
**Compared against:** `develop` at `86785e9` (v0.3.0 plus release notes), the experiment branches v1–v5, the [final file-versioning requirements](../specs/file-versioning-requirements.md), the [chat summary report](Context_Transfer_Case_Study_Summary_Report.md) and the experiment roadmap on `feature/character-consistency`.

## How to read this list

- **Labels.** The labels come from the [requirements extraction prompt](../specs/requirements-extraction-prompt.md).
  - REQUIREMENT means the developer stated it: in the final file-versioning requirements, settled by hand on 2026-12-19, or in §4 of the summary report.
  - ROADMAP means the item is in the experiment roadmap. A model generated that roadmap, and the developer adjusted one priority.
  - CANDIDATE means the experiment implemented it but no stated requirement asks for it.
- **Already shipped.** v2's editable HP and currency trackers shipped in v0.3.0, so they are left out.
- **Performance risk.** The experiment was rolled back for a substantial performance hit, too many clarification questions and excessive caution. The cause is not established. `SKILL.md` grew 47–75% in v1 and v3–v5, against 3% in v2. Each item below notes how much instruction text or code it would add. Items that add model instructions carry the most risk.

## Cross-cutting condition for every item

| # | Item | Label | Source | Cost / risk |
|---|---|---|---|---|
| 0 | Port one feature at a time. Before merging each one, run the performance runner and a live-model test against the v0.3.0 baseline. Check speed, the number of clarification questions and whether the model still offers suggestions. | REQUIREMENT (performance is part of the product; clarify only when needed; suggest without applying) | Report §4, §5 | Test time per port. The live-model test still needs fixing (report §2). |

## P0 — Protect player work

| # | Item | Label | Source | On `develop` now | Cost / risk |
|---|---|---|---|---|---|
| 1 | **Preserve uploads.** Save each upload unchanged to `input/uploads/`, save a second copy under the character's name, and never touch `input/` again. | REQUIREMENT | File-versioning requirements, "File Upload". Implemented as `store-upload` in `file_safety.py` (v1, v3–v5). | No. No `input/uploads/` step in the skill. | Low if only the upload step is ported. `file_safety.py` is 418 lines and does much more. |
| 2 | **Draft and latest-copy layout.** Numbered sheet drafts in `output/character_sheets/drafts/`, a snapshot of the notes for each player-facing draft in `output/character_notes/drafts/`, one running notes file, and a link to the latest draft. | REQUIREMENT | File-versioning requirements, "Character Notes Creation" and "Player Interaction". v4/v5 `file_safety.py` uses the same folders. | Mostly. `file-management.md` already uses these draft folders. | Low: a check against the final wording. See open question A. |
| 3 | **Update from the latest files, with player edits first.** Reload the latest sheet and notes, compare them with the last draft shown to the player, and give the player's edits priority over earlier drafts and model memory. | REQUIREMENT | File-versioning requirements, "Updating an Existing Character". The v4 check for edits made after review. | Partly. Versioning step 3 rechecks the current copy before publishing. | Low to medium. v4's edit detection added code and rules text. |
| 4 | **Don't revive rejected drafts.** Resume from the accepted copy, not from the highest-numbered draft. Replay the approve A, reject B, request C scenario. | ROADMAP P0.1 | v1 regression ([bug note](../bugs/experiment-v1-draft-versioning.md)); fixed in v4 | Wording only. Versioning step 1 uses an unpublished draft only when the player asks to resume it. Whether a test exists has not been checked. | Low: mainly a test. See open question B. |
| 5 | **Separate checking a character from levelling it up.** Review and approve the current sheet before applying a level increase. If handwriting already records that level, don't apply it twice. | REQUIREMENT (handwriting support) and ROADMAP P0.3 | v5 `SKILL.md` (Character Verification / Character Advancement), `reconcile.py` (33 lines, v4) | No. The released skill doesn't mention handwriting. | **High.** This is the largest block of instruction text v5 added, and the most likely source of extra caution and clarification questions. Port it last and measure it. |
| 6 | **Read handwriting from a photo.** Test recognition with a real photo, not a transcription. Keep player review before advancement. | REQUIREMENT | Report §4; roadmap v5 P0.3; case study §4.3 | No | Medium. Needs a live image test, and accuracy is unknown. |

## P1 — Rules and existing documents

| # | Item | Label | Source | On `develop` now | Cost / risk |
|---|---|---|---|---|---|
| 7 | **Fuzzy rule verification.** Check uncertain rules against authoritative sources, check edition and source permission, and don't count a bonus already included in a total. | REQUIREMENT (fuzzy rule verification); ROADMAP P1 | Report §4; `grants.py` (32 lines, v4) | Partly. `SKILL.md` already covers sources, editions and third-party permission. Whether that meets the requirement has not been assessed. | Medium. More checks can mean more clarification questions. |
| 8 | **Remove page numbers from citations.** Keep titles and editions. | ROADMAP P0.4 | `citations.py` (23 lines, v4) | Not found in the skill. | Low |
| 9 | **Edit Word files run by run.** Apply reviewed edits without rebuilding the document, so player styles survive. | CANDIDATE | `word_runs.py` (64 lines, v4); v4 Word revision tests | No | Low to medium |
| 10 | **Keep model notes off the printed sheet.** Notes like "from the transcription" stay in the Character Notes, and a check flags any that reach the PDF. | CANDIDATE | `sheet_text.py` (251 lines, v5) | No | Medium: code only, little instruction text |

## Deferred (listed, not proposed for now)

| Item | Label | Source | Why deferred |
|---|---|---|---|
| Generate a reusable template from an uploaded sheet of unknown layout | ROADMAP P2.2 | `sheet_templates.py` (307 lines, v5) | Report §6–§7: template architecture is deferred. |
| Modular template system and optional update pages | ROADMAP P2.1 | Design draft on the experiment branch | Report §6–§7 |
| Google Drive integration | ROADMAP P3 | Roadmap only, not implemented | A future possibility, not a stated requirement |
| Release ZIP verification | ROADMAP | v4 verifier | Appears covered on `develop` by `tests/offline_release.py`. Not compared in detail. |

## Open questions for the developer

- **A. Where does the latest copy go?** The file-versioning requirements say "Save copy of the latest draft to the character_sheet directory", but the example path is `output/character_sheets/drafts/name.pdf`, which is inside `drafts/`. Which is intended?
- **B. Latest draft or accepted copy?** "Give the player a link to the latest draft" could conflict with item 4 when the latest draft was rejected. Should the link go to the latest unrejected draft?
- **C. Where does the JSON go in chat?** The requirements say to store JSON model context in chat's working memory. `develop` saves JSON companions in hidden `.fields/` and `.json` folders. Should chat stop writing those files?
