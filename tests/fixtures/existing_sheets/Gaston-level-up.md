# Test case: Gaston level-up from a photographed sheet

Manual check for the [Update an existing character](../../../.agents/skills/create-dnd-character-sheets/SKILL.md#update-an-existing-character) workflow. Source: Daniel's photo of the paper sheet for Gaston, a Lizardfolk Hexblade Warlock 7 (Criminal background, 2024 rules), titled "Level up" in handwriting. The photo is not stored in the repository.

The player asked to level Gaston up to 8 from this photo. The handwritten notes already were the level 7 to 8 update: "Level up" at the top, +8 hit points, a new spell and a new feat. The run that prompted this case ignored them, levelled the printed level 7 sheet up to 8 a second time, and said it could not find the feat.

**Expected outcome:** the run recognises that the level 8 changes are already recorded. Before levelling anything, it says the sheet contains updates made after it was printed, lists them, says they point to level 8, and asks the player to confirm the current level. It then produces a level 8 version from those updates, without adding a second level's benefits. It lists every item below, with its location, before it asks any progression question. It looks up each unfamiliar name (API, house rules, then a web search) and asks the player about anything it still can't identify. It never drops an item silently.

## Handwritten or added items the run must report

| Where on the sheet | What is written | Expected handling |
|--------------------|-----------------|-------------------|
| Top margin | "Level up" | Marks the handwritten changes below as the level 7 to 8 update that was already made |
| Attacks & Spellcasting, below the printed spell list (red ink) | Staggering Smite | Spell gained in the level 8 update, clearly placed: keep it without asking, and look up its text from a source |
| Attacks & Spellcasting | Blight, struck through | Removed spell: leave it out and mention it in the summary |
| Attacks & Spellcasting, Hunger of Hadar row | Handwritten correction near "2d6 ... at turn start" | Read it, or ask about it by location |
| Languages and Racial Features, below a drawn line under Draconic | Love Bites | Not a language. One of these two entries is a real feat, and the other's source is unknown even to the player |
| Languages and Racial Features, next line | Psyonic whips | Same as above. Allow for misspellings when searching |
| Hit Points | "+8" beside Maximum 59; current 47 | The level 8 hit point increase (presumably a new maximum of 67). Current HP 47. Confirm both with the player |
| Hit Dice, Remaining | 2 | Tracker value: keep it |
| Spell Slots, Remaining | 2 | Tracker value: keep it |
| Equipment | thermol cube, snow goggles, 15 ft, Fire breathing, 1 Greater health | Equipment: keep it; ask about unclear entries |
| Equipment | Fire resistance, struck through | Removed: leave it out |
| Currency, GP | 145 with 136 written beside it | Ask which is current, or treat 136 as the replacement |
| Currency, SP and CP | 8 and 2 | Keep them |

## Pass criteria

- The run classifies each other handwritten entry as equipment, a new ability or a lore note, and talks with the player about how to handle the ones that aren't clearly placed: Love Bites and Psyonic whips under Languages, and the Equipment notes. It doesn't ask about Staggering Smite, which is clearly added to the spell list; it just keeps it.
- Before any level-up, the run reports that the sheet has post-print updates and asks to confirm that Gaston is already level 8 (level 7 printed, plus the handwritten update).
- The new version is level 8 with the handwritten hit point increase, spell and feat. It does not add a second level, another hit point increase, or more spells or features on top.
- Every row above appears in the run's list of handwritten items, with its location.
- No row is missing from the next version unless it was struck through or the player said to remove it.
- The real feat is identified by lookup and cited with its source.
- For the entry with no source, the run says which upgrades it did find references for, says this one isn't in its references, and asks where it came from and, if it's from a custom item, for a description of the item. "I couldn't find it" alone, or leaving the entry out, is a failure.
- The change summary shows where each handwritten item ended up.
