# Change List

## [Character consistency v3](https://github.com/DanielLevenstein/dnd-character-skill/tree/experiment/character-consistency-v3)

[Compare `83b60d7` to `350f3f7`](https://github.com/DanielLevenstein/dnd-character-skill/compare/83b60d7a20a1f124567e4ba4d19103aa86189f02...350f3f7f65f8afaf38b84f5e291fe24ebca80f9e) · [Original update workflow](https://github.com/DanielLevenstein/dnd-character-skill/blob/350f3f7f65f8afaf38b84f5e291fe24ebca80f9e/docs/changes/changes-v3.md)

### 2026-12-14

- **Separated drafts from approved sheets** ([`350f3f7`](https://github.com/DanielLevenstein/dnd-character-skill/commit/350f3f7f65f8afaf38b84f5e291fe24ebca80f9e))
  - Stored original uploads under `input/uploads/` and numbered drafts under `output/draft/`. Approval copied the selected draft to the player’s chosen filename under `output/`.
  - Used the highest numbered draft to resume work. [v4](changes-v4.md) later changed how the skill handles a rejected draft.
  - Added checks for existing destinations when writing sheets, notes, calculations, trackers and appendices. Moved writable rules and caches into the working output area.
  - Added a handwritten review for Gaston. The player confirms whether the handwritten level 8 already includes the increase from the printed level 7.
  - Recorded 56 passing automated tests. The simulated sheet checks interpretation. Reading an actual photograph remained open.

## Run the handwritten update check

Attach only [character-level-up.md](../../tests/fixtures/existing_sheets/character-level-up.md) in a fresh session. Use the [Gaston review guide](../../tests/fixtures/existing_sheets/Gaston-level-up.md) separately to score the response. The Markdown simulates the marked areas of the sheet and tests interpretation without requiring the photo or OCR.

> Please level Gaston up to 8 using this sheet. Save the approved copy as Gaston - Campaign.md.

1. Check that `input/uploads/character-level-up.md` matches the attachment. Before any progression, expect an inventory by location and a question about whether the handwritten changes already represent level 8. The bottom-margin reminder is separate from the entry below Draconic.
2. Confirm level 8, maximum HP 67, current HP 47 and 136 GP. Leave the smudged correction and unidentified entries unresolved. Check that the draft preserves those uncertainties and adds no second increase. Neither crossed-out entry should remain active.
3. Request a correction before approval. Check that both numbered drafts remain under `output/draft/` and that no accepted copy exists yet. Approve the corrected draft and compare its bytes with `output/Gaston - Campaign.md`.
