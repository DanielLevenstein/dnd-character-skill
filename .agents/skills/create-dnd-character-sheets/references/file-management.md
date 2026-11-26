# File Management

Read character files from `input/character_notes/` and campaign rules from `input/rules/` in the working project. When working in the standalone repository, use `dnd-character-skill/` as the project root.

Use the bundled templates below. Their paths resolve from the skill directory containing `SKILL.md`.

- [2014 fillable character sheet](../assets/templates/dnd-5e-2014-character-sheet-fillable.pdf)
- [2024 fillable character sheet](../assets/templates/dnd-5e-2024-character-sheet-fillable.pdf)
- [Word character notes template](../assets/templates/Character%20Notes%20Template.docx)

Output files should be saved to the output directory and should have a directory structure which matches the one of the input files.

When generating files, use docx as your output format unless working from a PDF template. 

When resolving information from different versions of character sheet or rule books parse data in the following order.
1) rules/homebrew
2) rules/rulebooks
3) Default 5e rules
4) input/character_notes
5) output/character_notes

Information in the input directory trumps the output directory.
Agent should ignore Files in the draft folder by default. 

## File organization

Resolve the input and output paths relative to the working project root.

| Project-relative path                                                   | Contents                                                         |
|-------------------------------------------------------------------------|------------------------------------------------------------------|
| `output/character_notes/drafts/$FILE_NAME_$VERSION_NUMBER.format`       | Numbered character notes drafts in format matching final doc.    |
| `output/character_notes/$CHARACTER_NAME Character Notes.docx`           | Latest editable character notes in `.docx` format                |
| `output/character_notes/$CHARACTER_NAME Appendix.docx`                  | Editable source for the extended sheet appendix in `docx` format |
| `output/character_notes/$CHARACTER_NAME Character Sheet.pdf`            | Latest saved character sheet  in `.pdf` format                   |
| `output/character_notes/$CHARACTER_NAME Character Sheet - Extended.pdf` | Latest extended character sheet  in `.pdf` format                |
| `dm_questions/`                                                         | Agent’s questions for the DM in a Markdown (`.md`) file          |
| `player_questions/`                                                     | Agent’s questions for the player in a Markdown (`.md`) file      |

## Character Abilities appendix source

When creating or updating character notes, save the full notes as an editable Word document. Also save a separate Word document at `output/character_notes/$CHARACTER_NAME Character Abilities.docx`. Include only the abilities and related rules details intended to accompany the sheet. Build this document from the same confirmed character information used for the sheet and notes.

When revising a character, carry forward player edits to the appendix and update the entries affected by confirmed changes. For older notes without a separate appendix, draft one from the verified character information and ask the player to confirm any entries whose inclusion is unclear.

## Extended Character Sheet

After finalizing the standard character sheet, offer the extended version as an optional PDF. Create it when the player requests it or accepts the offer.

Use the entire matching Character Abilities document as the appendix. Render it as PDF pages with an available Word-to-PDF converter, or render the text directly with simple formatting that preserves headings, lists, and tables. Append those pages after the finalized character sheet.

Save the extended copy as `output/character_notes/$CHARACTER_NAME Character Sheet - Extended.pdf`. Replace `$CHARACTER_NAME` in both filenames with the character’s name. Keep the editable appendix and the standard sheet as separate files.
