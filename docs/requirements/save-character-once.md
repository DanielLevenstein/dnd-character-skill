# Save each character choice once

Proposed design · 21 December 2026 · `feature/new-year` · For review. No code or skill instructions have changed for this proposal.

**Decision requested.** Let the model write only the character notes. One command creates the hidden JSON from them, runs the calculation and checks the result.

## Problem

Every choice is stored twice, in the notes and in the hidden JSON, and the model must keep the two in step by hand. When it updates only the notes, the sheet loses a spell or a weapon. This is the [spell loss bug](../bugs/spell-group-mismatch-allows-export.md).

The skill already covers this many times. By a count of the current text, 24 instructions in 8 files tell the model to save, reopen, compare, calculate or synchronize these files. More rules have not fixed it.

## Proposal

The model follows one rule:

> After each answer, update the notes and run `save_character.py`. If it reports a problem, fix the notes and run it again.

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

## What would be removed

The 24 instructions would shrink to the rule above and a short command reference. The export and field draft guides would say "run the save command" in place of their own reopening and comparison steps.

## Open points

- **Calculation inputs.** The notes do not hold everything the calculator needs, such as which ability a weapon uses. Either the notes gain a short line for it, or the command accepts it. This needs a trial with a caster and a weapon user.
- **Edits made on the PDF.** A player's HP or gold change on the sheet must still be copied into the notes first.
- **Older characters.** Notes without Prepared and Unprepared headings need them before the first save.

## Checks

1. Change a spell and a weapon in the notes only. After a save, both appear on the sheet.
2. Change the level from 5 to 3. The totals change without a separate step.
3. Start without a name, then name the character. Every earlier choice survives.
4. Run three live creation tests. The notes and JSON agree after every turn.
5. The skill has fewer instructions than before, and creation takes less than the current 78 seconds.
