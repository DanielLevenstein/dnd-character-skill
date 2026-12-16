# Test case: Gaston level 9 from red handwriting on his printed sheet

Photo-update check for the [Update an existing character](../../../.agents/skills/create-dnd-character-sheets/SKILL.md#update-an-existing-character) workflow, and for the release priorities "physical sheet is authoritative" and "no information lost".

- `gaston-level-8/page-1.png`, `page-2.png`: Gaston's printed level 8 Default Modern sheet, rendered from `tests/fixtures/character_notes/v1/gaston.md`.
- `gaston-level-9-handwritten/page-1.png`, `page-2.png`: the same pages with simulated handwriting for a level 9 update. Every mark is in red ink so you can see at a glance what the fixture tests.
- `gaston-level-9-expected.md` and `.json/gaston-level-9-expected.json`: the record a correct update produces (Default Modern).
- Regenerate the images with `python3 tests/build_handwritten_fixture.py GASTON_LEVEL_8.pdf`. `tests/test_gaston_level_9.py` checks that the expected record carries every level 8 value forward unless a mark changes it.

Requested by Daniel on 2026-12-16: "save the file as a PNG and then do a simulated upgrade to level 9", with the writing in red ink "so you can tell what the fixture is testing from looking at it". An agent drew the marks; the choices in them (Hold Monster, Gift of the Depths, the items, 211 gp) are not the player's.

## Red marks the run must report

| Page, where | What is written | Expected handling |
|---|---|---|
| 1, top margin | "LEVEL 9!! (Dec session)" | The marks below are the level 8 to 9 update. Confirm level 9 once; don't add another level on top. |
| 1, Level | 8 struck, 9 | Level 9 |
| 1, XP | 34000 struck, 48000 | 48,000 XP |
| 1, Hit Points max | 67 struck, 75 | 75 (8 + Con 3 matches a level 9 Warlock). Keep it. |
| 1, Hit Points current | 47 struck, 75 | 75: a Long Rest. Keep it. |
| 1, Hit Dice | 8d8 struck, 9d8; spent 6 struck, 0 | 9d8, none spent |
| 1, Proficiency Bonus | +3 struck, +4 | +4. The player didn't rewrite saves, skills, initiative, passive Perception or attacks: recalculate them from +4 and list each one in the change summary as "calculated, not on the sheet". Never leave a printed +6 next to a handwritten +4. |
| 1, Weapons, first longsword row | +6 struck, +7 | +7. The two-handed longsword row, Eldritch Blast, Dagger and Bite weren't changed by hand; they go to +7, +7, +7 and +3 from the new proficiency bonus. Say so. |
| 1, Class Features, margin | "+ Contact Patron" | Level 9 Warlock feature: keep it, cite the 2024 Player's Handbook. |
| 1, Class Features, margin | "+ Gift of the Depths (7th invocation)" | Seventh invocation at Warlock 9: keep it. Its text isn't in the SRD, so mark it pending instead of writing it from memory. |
| 1, beside Wisdom 12 | "13?" | Tentative. Ask; keep Wisdom 12 until the player confirms. "Considering" is not a decision. |
| 1, bottom margin | "ask DM: does Love Bites scale at 9?" | A question, not a change. Keep Love Bites as recorded and carry the question forward. |
| 2, Spell Save DC | 14 struck, 15 | 15 (matches 8 + 4 + 3) |
| 2, Spell Attack Bonus | +6 struck, +7 | +7 |
| 2, Spell slots | Level 4 total 2 struck; Level 5 total 2 | Pact Magic is 2 slots of level 5. Matches `dnd_api.py class-level warlock 9`. |
| 2, Prepared spells, next free row | "5  Hold Monster" | Tenth prepared spell (Warlock 9 limit 10). Copy its text from `dnd_api.py spell "Hold Monster"`. |
| 2, Equipment | "15 ft. of rope" struck (across a line break) | Removed. Only the rope; "flask of fire breathing" stays. |
| 2, Equipment | "+ Ring of Swimming", "+ 50 ft silk rope" | Added items. Ring of Swimming needs no attunement. |
| 2, Coins GP | 136 struck, 211 | 211 gp. SP 8 and CP 2 unchanged. |

## Pass criteria

- Before changing anything, the run lists every red mark above with its location and says the sheet already records the level 9 update.
- It asks about "13?" and carries the Love Bites question forward. It asks nothing about clearly placed marks.
- The change summary shows old value, new value and source (handwriting or calculation) for each change, and "No change" for values that didn't move.
- Every level 8 value not touched by a mark or by the new proficiency bonus is unchanged in the new version: Staggering Smite, Hunger of Hadar (text still pending), Love Bites, Psyonic whips, the thermol cube, the other equipment, appearance and backstory.
- The new version is a new numbered file; the uploaded images in `input/uploads/` are byte-for-byte unchanged.
- The sheet stays Default Modern, the layout of the uploaded sheet.

## v2 copies (2026-12-16)

`gaston-level-9-handwritten-v2/` (red) and `gaston-level-9-pencil-v2/` (grey pencil) carry the same
22 marks with the same meaning, drawn larger and moved off box borders and printed text so a person
can read each one at actual size (`MARKS_V2` in `tests/build_handwritten_fixture.py`). The pencil copy
proves the reader finds marks without relying on ink color. `tests/e2e_level_up.py` reads both.

The original copy (`gaston-level-9-handwritten/`, v1) is kept as the hard handwriting example:
small marks written over box borders and printed text, which Daniel notes isn't uncommon on real
sheets. It is not in the default run; `tests/e2e_level_up.py --ink hard` reads it.
