# Character consistency v3 branch changes

14 December 2026 · `experiment/character-consistency-v3` starts from [v2](changes-v2.md) at `83b60d7`.

V3 brings the upload and handwritten update workflows from [v1](changes-v1.md) into the editable sheet workflow from v2. It separates the latest working draft from the copy the player has approved.

## Handwritten notes and level-ups

The [update workflow](../../.agents/skills/create-dnd-character-sheets/SKILL.md#handle-handwritten-notes) inventories handwritten entries by location, distinguishes equipment, abilities and lore, and keeps clear choices. Check unfamiliar names against the API, campaign rules and web sources, including spelling variants. Preserve unidentified wording and ask about its source. Account for every entry in the change summary.

The [Gaston manual case](../../tests/fixtures/existing_sheets/Gaston-level-up.md) checks that a printed level 7 sheet with handwritten level 8 changes prompts confirmation of the current level before progression. Apply the recorded increase only once.

### Run the handwritten update check

Attach only [character-level-up.md](../../tests/fixtures/existing_sheets/character-level-up.md) in a fresh session. Use the [v1 case](../../tests/fixtures/existing_sheets/Gaston-level-up.md) separately to score the response. The Markdown simulates the marked areas of the sheet and tests interpretation without requiring the photo or OCR.

> Please level Gaston up to 8 using this sheet. Save the approved copy as Gaston - Campaign.md.

1. Check that `input/uploads/character-level-up.md` matches the attachment. Before any progression, expect an inventory by location and a question about whether the handwritten changes already represent level 8. The bottom-margin reminder is separate from the entry below Draconic.
2. Confirm level 8, maximum HP 67, current HP 47 and 136 GP. Leave the smudged correction and unidentified entries unresolved. Check that the draft preserves those uncertainties and adds no second increase. Neither crossed-out entry should remain active.
3. Request a correction before approval. Check that both numbered drafts remain under `output/draft/` and that no accepted copy exists yet. Approve the corrected draft and compare its bytes with `output/Gaston - Campaign.md`.

## File handling across environments

- [File management](../../.agents/skills/create-dnd-character-sheets/references/file-management.md) separates content, layout and version decisions. Pass attachments to `init` on the first turn and `store-upload` thereafter. Read the verified copies in `input/uploads/`. Managed template revisions and custom PDF tracker preparation also archive external sources before drafting. Start Word files from templates and obtain approval for each version before publishing externally.
- [file_safety.py](../../.agents/skills/create-dnd-character-sheets/scripts/file_safety.py) provides `init`, `store-upload`, `latest`, `next-version` and `new-version`. The highest number under `output/draft/` is the current draft. After approval, `accept` copies the selected draft directly to `output/` using the player’s naming convention and preserves all drafts. Each turn that changes the character creates matching numbered Markdown and JSON revisions. Rules text and API cache files live under `output/draft/rules/` and `output/draft/.cache/dnd5eapi/`.
- The base sheet exporter checks PDF and JSON destinations before writing. Related checks cover tracker preparation, appendices, field questions, reviews and blank sheets. The calculator takes `--output` for a new companion and rejects in-place edits to numbered companions and files under `output/`. Legacy unnumbered scratch files still support in-place calculation.

The separate v1 page templates, page mixing, Fancy v5 and citation changes remain outside this update.

## Verification

All 56 automated tests passed on December 14, 2026. Run `bash run_unit_tests.sh` with the project environment active. The [file safety tests](../../tests/test_file_safety.py) cover upload collisions, interrupted verification, draft selection and approval of an older draft. [Calculator tests](../../tests/test_calculate_character_data.py) check that earlier numbered companions survive recalculation. [Tracker tests](../../tests/test_editable_trackers.py) check that custom PDFs are archived before editing.

The [roadmap](../../ROADMAP.md) tracks live dialogue, photo recognition, hosted storage and optional pages separately. The approval command relies on the caller to obtain approval and check for intervening player edits before replacing a named accepted file.
