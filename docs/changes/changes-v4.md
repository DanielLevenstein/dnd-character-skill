# Change List

## [Character consistency v4](https://github.com/DanielLevenstein/dnd-character-skill/tree/experiment/character-consistency-v4)

[Compare `0610d9e` to `92edba3`](https://github.com/DanielLevenstein/dnd-character-skill/compare/0610d9e8c4ca5d02698b4875f30422e35a0c1218...92edba34f420578a920c1e7acb5d3a606aff35d9) · [Rejected draft walkthrough](https://github.com/DanielLevenstein/dnd-character-skill/blob/92edba34f420578a920c1e7acb5d3a606aff35d9/docs/changes/changes-v4.md)

### 2026-12-15

- **Protected approved edits and checked character calculations** ([`92edba3`](https://github.com/DanielLevenstein/dnd-character-skill/commit/92edba34f420578a920c1e7acb5d3a606aff35d9))
  - Resumed work from the accepted snapshot or, if none exists, the newest unrejected draft. The highest draft number now determines the next filename.
  - Added a check for edits made after review. If the player changes an approved file directly, the skill preserves that edit and requires a new review before replacing the file.
  - Added a record of each proposed change, its source and its destination. The Gaston test replayed 20 transcribed entries and applied the confirmed level increase once.
  - Checked whether a bonus already contributes to a recorded total. Added checks for rules edition, source permission and supporting evidence. Removed print page numbers from generated citations.
  - Tested Word formatting across revisions, custom PDF fields and a new character export. Added a verifier that compares ZIP contents with source and opens each blank download.
  - The [candidate report](../roadmap/candidate-2026-12-15.md) records 65 tests passing from source and again from the extracted ZIP. All 51 archive entries matched and all seven downloads passed local checks. Live checks remained open.
