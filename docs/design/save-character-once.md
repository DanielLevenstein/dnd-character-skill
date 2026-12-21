# Save each character choice once

Approved by Daniel, 21 December 2026 · `feature/new-year` · Built locally, uncommitted. Not tested with a live model.

**Decision.** The model writes choices only in the character notes. One command creates the hidden JSON from them, runs the calculation and checks the result.

## Problem

Every choice is stored twice, in the notes and in the hidden JSON, and the model must keep the two in step by hand. When it updates only the notes, the sheet loses a spell or a weapon. This is the [spell loss bug](../bugs/spell-group-mismatch-allows-export.md).

The skill already covers this many times. By a count of the current text, 24 instructions in 8 files tell the model to save, reopen, compare, calculate or synchronize these files. More rules have not fixed it.

## Proposal

The model follows one rule:

> After each answer, update the notes and run `save_character.py`. If it reports a problem, fix it and run it again.

The script does the rest.

| Today the model must | Proposed |
| --- | --- |
| Copy each choice into the JSON | The script reads name, class, level, species, background, layout, weapons and spell groups from the notes |
| Remember to calculate | The script calculates on every save |
| Compare spell groups | Not needed. The groups come from one place. |
| Choose a file for an unnamed character | The script uses `Unnamed Character` until the notes have a name |
| Copy files and log a rename | `save_character.py --rename Robin` does both and keeps Rowan |
| Merge player edits to the notes into the JSON | The next save picks them up |

The existing export check stays as a safety net.

## What was removed

The instructions to copy choices into the JSON, compare the files, synchronize them and calculate separately are gone. Other guides now say "save the notes". `SKILL.md` is about 10% shorter. The reference files are about the same length, because they now describe names, manual edits and private notes in one place.

## Unnamed characters

This is a directory management problem, so it is part of this change. `--new` creates `Unnamed Character`, then `Unnamed Character 2` and so on. Naming the character copies the pair to the new name. The originals are kept and the change is logged in both notes.

## Manual edits stay supported

| Where the player edits | What happens |
| --- | --- |
| Notes | The next save picks the change up, including zeros and cleared values |
| JSON, for a value only it holds, such as current HP | Kept |
| JSON, for a value the notes also hold, such as level | Kept and reported, so the model can settle it with the player |
| Sheet | Copied into the notes, or into the JSON for a value only it holds, before the next draft. This step is still an instruction, not a check. |

## Weapons and private notes

Later changes to its dice, damage type, range or properties in the notes update the attack. If the JSON was also changed by hand, the difference is reported. A new weapon uses Strength or Dexterity by its type, with proficiency, and the command says so. Exceptions are corrected in the JSON and survive later saves.

The reason for an exception goes in `private_notes`, an unstructured list in the JSON. Three steps check that this text is not on a sheet: filling the base sheet, reviewing a draft and publishing. The last two read the finished PDF or Word file. They also enforce the spell check, so it now covers Word sheets. The check finds a whole note or any full sentence of four words or more. It cannot recognize a reworded note. A note under four words is reported when saved, because it is too short to check.

## Limits

- The model still enters calculation inputs in the JSON, such as armor, hit points and saving throws. The notes have no lines for them.
- A multiclass character needs a line such as `Fighter 5 (Champion) / Wizard 3`. Its spellcasting is still entered in the JSON.
- Older characters without calculation inputs keep their recorded totals.

## Checks

1. Change a spell and a weapon in the notes only. After a save, both appear on the sheet.
2. Change the level from 5 to 3. The totals change without a separate step.
3. Start without a name, then name the character. Every earlier choice survives.
4. Run three live creation tests. The notes and JSON agree after every turn.
5. The skill has fewer instructions than before, and creation takes less than the current 78 seconds.
