# Working character data and export review (R16–R20)

**High priority · 21 December 2026 · `feature/new-year` · Open for player verification**

The [working requirements](../specs/working_requirements.md) govern these five issues. The symptoms below describe the implementation before this change. Keep this report open until the remaining live checks pass. A scripted PDF run cannot establish what a model remembers, asks or links in chat.

## R16 — Can a player resume or rename a character without losing edits?

**Defect.** The entry point requested a companion, while the calculation and export guides used temporary JSON. The test runner treated even a correct hidden companion as a leak. Layout was recorded in history without a current Markdown value.

**Decision.** Reopen one Markdown and hidden JSON pair per named character. Keep JSON private. R16 requires automatic spell-group comparison, including always-prepared grants. The [missing export check](spell-group-mismatch-allows-export.md) remains open. Rendered spell verification still applies.

**Acceptance check.** Create Rowan, restart without the transcript, change Fancy Modern to Dynamic Classic and check both current layout values. Change the name to Robin. Keep all four working files and add “Rowan was renamed to Robin.” to both Markdown logs. The original JSON and all other Rowan content must survive. Edit Robin independently. A pre-existing Robin file must trigger clarification. Test zero, cleared and unchecked values and conflicting player edits.

## R17 — Can a rejected render be reconstructed?

**Defect.** Field maps disappeared with temporary files. The instructions also generated Word abilities during routine notes edits.

**Acceptance check.** Edit notes without creating an abilities document. Request a detailed export. Reject one completed render and approve the next. Before each review, verify a distinct read-only map under `output/character_sheets/drafts/.fields/` containing that layout’s actual render values. A failed attempt needs a diagnostic referencing both files and no published notes snapshot. A shared attempt needs matching Markdown. Neither gets a numbered character companion.

## R18 — Can publication lose edits or reuse a number?

**Defect.** Current was saved inside drafts. Number allocation missed orphan maps and failure reports and counted unrelated sheet extensions.

**Acceptance check.** With `Bob_1.pdf`, a failure report for 2 and a map for 3, expect `Bob_4.pdf`. Share the numbered link and independently refresh `output/character_sheets/Bob.pdf`. Change HP on current and gold in working notes during review. Reject stale publication, preserve both edits and check that earlier links still work. Verify the same behavior for Word and aligned Extended PDF and abilities versions.

## R19 — Can a missing value become a question for the player?

**Defect.** Some instructions deferred the blank-field check until after sharing, allowing a renderer error to be mistaken for an unanswered choice.

**Acceptance check.** Clear a confirmed value in the rendered form. Check stored and visible text, editability and calculations before delivery. Preserve the failed attempt and retry without asking for known information. Share the reviewed draft before asking about genuine gaps. Keep unresolved fields and dependent totals blank. Inspect a Word export through a PDF preview and deliver the Word file.

## R20 — Can deleting a blank-looking page hide missing spells?

**Defect.** The Classic filler deleted the middle background page even when a spell page followed. It also inferred spell-page eligibility from a subset of values before the complete document was available.

**Related evidence.** In the [New Light failure](new-light-empty-spell-page.md), repeated widget names changed during insertion. Page 6 of 7 lost Longstrider, Speak with Animals and Bless. Their names remained on the base sheet. The [failed draft was overwritten](new-light-draft-overwrite.md). There is no evidence that page deletion caused that original loss.

**Decision.** Check expected content before considering deletion. A continuation with missing entries fails review even if it is last. Only an unrequested, genuinely empty or redundant final page without unique data, required fields, usable trackers or continuation content is eligible. Preserve intermediate pages and intentional breaks. Rebuild the form index, check numbering and reverify content and editability after removal.

**Acceptance check.** Reject the broken seven-page draft, a variant with the empty continuation last and a variant with that continuation removed. The corrected seven-page draft must show all 13 detailed spells exactly once, with independent controls, intact backstory and sources. Retain the Classic background page when spells follow. Check granted uses even without class slots.

## What a player should see

For New Light, a successful Fancy export includes the three missing descriptions without requiring the player to select those spells again. A failed attempt may add time and leave a gap in draft numbers. The current sheet and earlier downloads remain available. If the error persists, identify the affected entries and explain why the new export could not be delivered. A Default Modern sheet still needs only the applicable base entries. A review may leave an extra blank page when its contents or intended use cannot be established.

## Verification

On 21 December, all 128 unit tests passed. The release build and packaged offline PDF journey passed with the project interpreter (PyMuPDF 1.26.6). All 60 ZIP entries matched the source. Bob 1, 3 and 4 published successfully and the stale second attempt was rejected. The system interpreter (PyMuPDF 1.28.2) failed the PDF font checks on the Modern template. No font profiles were changed.

- [Versioning tests](../../tests/unit/test_sheet_versions.py) cover reserved numbers, publication and intervening edits.
- [New Light replay](../../tests/unit/test_new_year_uat.py) covers broken and corrected continuations and permanent maps.
- [PDF regressions](../../tests/unit/test_fixture_pdf_exports.py) cover Classic page retention.
- [Offline journey](../../tests/e2e/offline.py) exercises the packaged scripts. [Independent checks](../../tests/e2e/checks.py) check working data, numbered history and delivery.
- [ ] Verify creation, restart, rename, layout changes and spell discrepancy resolution with a live model.
- [ ] Verify chat review order, actual links, Word preview and paired Extended publication in a player session.
