# Change List

## [Character consistency v1](https://github.com/DanielLevenstein/dnd-character-skill/tree/experiment/character-consistency-v1)

[Compare `a51427f` to `f09b22b`](https://github.com/DanielLevenstein/dnd-character-skill/compare/a51427f282287ed591c660c898d07bcae0b7b36e...f09b22bfc5dca91c965ae16797224d79a7f3d263)

[Original experiment summary, T1–T7](https://github.com/DanielLevenstein/dnd-character-skill/blob/350f3f7f65f8afaf38b84f5e291fe24ebca80f9e/docs/changes/changes-v1.md)

### 2026-12-14

- **Documented the v0.2.2 incident** ([`f09b22b`](https://github.com/DanielLevenstein/dnd-character-skill/commit/f09b22bfc5dca91c965ae16797224d79a7f3d263))
  - Added the [patch analysis](https://github.com/DanielLevenstein/dnd-character-skill/blob/f09b22bfc5dca91c965ae16797224d79a7f3d263/docs/bugs/v0.2.2_patch_RCA.md) covering file handling, versioning and proposed remedies.

- **Protected uploads and added options for updating existing sheets** ([`8f54e70`](https://github.com/DanielLevenstein/dnd-character-skill/commit/8f54e70fbb163615e1af70a11e49eb9c7021a380))
  - Copied uploads into `input/uploads/` and saved each edit as a numbered file under `output/`. Added checks against overwriting originals and earlier versions.
  - Used the highest numbered file as the current version. This experiment lost the distinction between drafts and approved copies. [The later review](../bugs/experiment-v1-draft-versioning.md) explains why that mattered.
  - Added instructions for reviewing handwritten equipment, abilities and lore. The Typhon example asks the player to confirm the current level before applying an increase.
  - Added six standalone pages for mixing layouts during updates. These include separate Fancy and Dynamic spell lists and an optional Equipment & Session Notes page.
  - Built Fancy v5 from Fancy v4 by inserting the new notes page before Full Backstory. Changed the blank-sheet generator and release script to use it. The branch left the tracked downloads unchanged.
  - Removed print page numbers from the Ren Larkin citations and moved writable rule data and caches under `output/`.
