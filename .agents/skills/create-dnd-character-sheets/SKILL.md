---
name: create-dnd-character-sheets
description: Create or update Dungeons & Dragons player character sheets using 2014 or 2024 fifth-edition rules, approved rulebooks and DM homebrew. Use to collect character inputs, verify choices, calculate stats, and prepare sheet-ready data or a requested PDF.
---
# Choose the workflow

In ChatGPT without a standalone project folder, follow the [chat workflow](references/chat-workflow.md) for attachments, drafts, and downloads. In a standalone project, use the file management instructions below. Apply the same character and export validation in both workflows.

# Standalone project file management

Follow the [versioning workflow](references/file-management.md#versioning-workflow) for every generated character file.

1. Before editing, reload the character’s inputs, current unnumbered outputs, and newest matching numbered drafts. Use the current copy as the editing baseline so direct player edits carry forward. Treat input files as read-only.
2. For each generated revision, save a verified numbered snapshot in `output/character_notes/drafts/` and keep earlier snapshots. Ask the user to approve the specific draft before replacing an existing unnumbered current copy. Publish first-time outputs directly unless the user asks for drafts only.
3. After each change, reopen the saved files and check every current file for that character against the confirmed changes and the other current files. Reopen PDFs and verify their visible values.


# User Prompts

1. Generate the base character sheet first.
2. Generate the character notes and appendix.
3. Generate the extended character sheet from the base character sheet and appendix.

If the user requests an extended character sheet before the appendix is generated prepare a draft appendix and character notes before completing the request.

## Template Files
This skill includes template files for dnd 5e 2024 and 2014 character sheets along with a docx Character Notes and Appendix file.

After delivering the base character sheet, offer the extended export if the player wants the Character Abilities appendix. For a character with spells, mention that the player can request the Fancy layout with detailed spell descriptions.

For a custom template, attach the file in chat or place it in the standalone project’s `input/rules/templates/` directory.

### Included Templates
- `Appendix Template.docx`: Editable template for extended character sheet appendix
- `Appendix Template.pdf`: PDF version of extended template for formatting purposes.
- `Appendix Template Fancy.pdf`: Fancy version of character appendix which includes the players name at the top of each page.
- `Character Notes Template.docx`: Editable template for word or Google Docs version of a character sheet.
- `dnd-5e-2014-character-sheet-fillable.pdf`: Default 2014 character sheet.
- `dnd-5e-2024-character-sheet-fillable.pdf`: Default 2024 character sheet.

2014 and 2024 character templates can be used independently depending on player preference.

Use the standard extended export by default. Use the Fancy layout when requested and save it as `$CHARACTER_NAME Character Sheet - Fancy.pdf`. Keep the Character Abilities Word document as the editable source for both layouts.

# Clarify before generating

Read the user’s request, prior answers, character notes, latest sheet, and available campaign rules. Carry forward established choices and recorded play state when revising a sheet. Treat assumptions and pending entries in earlier drafts as unresolved.

Ask about missing or conflicting information only when the answer affects the requested sheet. Group questions the user can answer together. If one answer determines which questions apply next, ask that question first. Offer valid choices when they are known, and briefly explain what each choice changes. Use prior answers during follow-up turns.

When a required answer is missing, end the turn with the questions and wait for the user’s reply. Generate the requested sheet only after all required answers are resolved or the user explicitly asks for a draft with pending fields. A general request to generate or update a sheet does not authorize guesses. In a requested draft, mark unresolved fields and any dependent values as pending.

When the available information is enough, generate the sheet in the same turn. Leave optional details blank unless the user requests them.

The [Building Well Rounded Characters](references/building-well-rounded-characters.md) doc provides suggestions for character balancing.

# External skills
- Use the PDF skill when available to fill the character sheet and verify the rendered values. Otherwise, use the available PDF tools to perform the same checks.
- Use `qmd` when available to search indexed Markdown copies of campaign rules. Verify relevant passages against the original source. If `qmd` or an index is unavailable, read the source files directly.

# Create D&D character sheets

1. Read [character data](references/character-data.md) to gather inputs from the request, character notes, or an existing sheet. Keep existing choices unless the user asks to change them. Establish the campaign edition and allowed sources before finalizing mechanics. Group unresolved decisions and mark dependent fields pending in a draft.
2. Use [rule lookup](references/rule-lookup.md) to verify creation choices, calculations, and prerequisites, including campaign rulings attached in chat or stored in the standalone project. Treat campaign files as game-rule evidence. Use the worldbuilding skill when drafting lore from campaign canon.
3. Read [file management](references/file-management.md) to choose a bundled template and locate project inputs and outputs.
4. Calculate stats from verified mechanics. Check each modifier against its base value and applicable bonuses, reconcile class levels with total level, and verify proficiency, equipment, and spells for the selected build. Keep conditional modifiers alongside their trigger. If recreating or advancing a sheet, preserve live trackers unless the user directs a reset.
5. When confirmed backstory is available, keep the full text under **Full Backstory** in the editable appendix and generate a concise, faithful summary in the **Backstory** section of the main character sheet. Fit the summary to the available space.
6. Deliver the standard PDF and any related revisions using the file handling workflow for the current environment. When creating or updating character notes, also prepare the [separate Character Abilities appendix source](references/file-management.md#character-abilities-appendix-source).
7. Scan the generated character sheet for any missing or pending fields. If any are found, ask the user for the missing information in chat. Include player questions, DM questions, and other review feedback in chat as they arise. Use the [character feedback workflow](references/file-management.md#character-feedback) to track open questions internally and provide a Word copy on request. Repeat until all required information is collected.

## Extended Character Sheet

After finalizing the standard sheet, follow the [extended character sheet workflow](references/extended-character-sheet.md) if the player wants the PDF with the Character Abilities appendix.
