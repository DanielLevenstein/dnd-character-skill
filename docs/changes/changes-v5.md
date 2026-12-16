# Change List

## [Character consistency v5](https://github.com/DanielLevenstein/dnd-character-skill/tree/experiment/character-consistency-v5)

[Compare `92edba3` to `e755924`](https://github.com/DanielLevenstein/dnd-character-skill/compare/92edba34f420578a920c1e7acb5d3a606aff35d9...e755924218a5d58983ec349bd149ca33da2b1299)

### 2026-12-16

- **Rebuilt the v5 downloads** ([`e755924`](https://github.com/DanielLevenstein/dnd-character-skill/commit/e755924218a5d58983ec349bd149ca33da2b1299))
  - Rebuilt the skill ZIP and replaced the stale Christmas download with the bundled source template. Verified 56 ZIP entries, seven PDFs and one Word document. All 130 unit tests and seven release feature checks passed.
  - Left live handwriting accuracy outside the commit criteria. Testing several versions of the same character sheet remains open on the released v5 model.

- **Separated Character Verification and Character Advancement** ([`df2807f`](https://github.com/DanielLevenstein/dnd-character-skill/commit/df2807fa185dccd31a70c49f4638d6d1033ace10))
  - Made verification available on its own. Before a level-up, the player reviews the current digital sheet and approves that exact version. If it already shows the requested level, advancement stops.
  - Added guidance for incomplete ability score histories and conflicting calculations. Added the Christmas sheet to blank generation and release verification.
  - Changed handwriting scoring to a configurable 80% minimum for each ink. Extra marks reduce the score. The report retains every missed, misread and extra mark.

- **Separated handwriting accuracy from the level-up test** ([`f807bdb`](https://github.com/DanielLevenstein/dnd-character-skill/commit/f807bdb83568d0de8fb3a08d4868c3b9ee0e30e2))
  - Scored red and pencil readings independently. Added retries for uncertain Level and Hit Dice readings and support for choosing a local vision model.
  - Used reviewed changes for the level 8 to 9 export test. A successful export establishes that the approved changes work. [Recognition accuracy](../bugs/live-level-up-handwriting.md) has its own test.

- **Added Christmas and custom sheets** ([`41775db`](https://github.com/DanielLevenstein/dnd-character-skill/commit/41775dbfcf424c00f9de8daa833c140788c89ccf))
  - Added a three-page Christmas sheet, mapped its fields and matched filled checkboxes to their printed shapes. Added reusable templates for uploaded PDFs and Word documents.
  - Restored separate draft folders for notes and sheets. Preserved original uploads and saved each revision under a new number.
  - Kept internal Model Notes off player sheets, preserved line breaks and included extra equipment on Modern sheets.
  - Added Gaston’s red and pencil fixtures, automatic discovery of end-to-end tests and release checks that start in a fresh folder.
