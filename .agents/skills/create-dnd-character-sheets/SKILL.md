---
name: create-dnd-character-sheets
description: Create or update Dungeons & Dragons player character sheets using 2014 or 2024 fifth-edition rules, approved rulebooks and DM homebrew. Use to collect character inputs, verify choices, calculate stats, and prepare sheet-ready data or a requested PDF.
---
# File Management

Before editing or saving character files: Treat input/ as read-only. Save each revision as a new numbered file under output/, including final revisions. Preserve prior versions. Reopen the saved PDF and confirm that the visible values match the intended updates before presenting it as verified. See [File Management](references/file-management.md) for paths and naming.

# Clarify before generating

Read the user’s request, prior answers, character notes, latest sheet, and available campaign rules. Carry forward established choices and recorded play state when revising a sheet. Treat assumptions and pending entries in earlier drafts as unresolved.

Ask about missing or conflicting information only when the answer affects the requested sheet. Group questions the user can answer together. If one answer determines which questions apply next, ask that question first. Offer valid choices when they are known, and briefly explain what each choice changes. Use prior answers during follow-up turns.

When a required answer is missing, end the turn with the questions and wait for the user’s reply. Generate the requested sheet only after all required answers are resolved or the user explicitly asks for a draft with pending fields. A general request to generate or update a sheet does not authorize guesses. In a requested draft, mark unresolved fields and any dependent values as pending.

When the available information is enough, generate the sheet in the same turn. Leave optional details blank unless the user requests them.

The [Building Well Rounded Characters](references/building-well-rounded-character) doc provides suggestions for character balancing. 

# External skills
When available, use the PDF skill to fill and verify the character sheetUse qmd to search indexed Markdown copies of campaign rules, then verify the passage against the original source. If an index is unavailable, read the source files directly.

# Create D&D character sheets

1. Read [character data](references/character-data.md) to gather inputs from the request, character notes, or an existing sheet. Keep existing choices unless the user asks to change them. Establish the campaign edition and allowed sources before finalizing mechanics. Group unresolved decisions and mark dependent fields pending in a draft.
2. Use [rule lookup](references/rule-lookup.md) to verify creation choices, calculations, and prerequisites, including campaign rulings in `rules/homebrew/`. Treat campaign files as game-rule evidence. Use the worldbuilding skill when drafting lore from campaign canon.
3. Read [file management](references/file-management.md) to choose a bundled template and locate project inputs and outputs.
4. Calculate stats from verified mechanics. Check each modifier against its base value and applicable bonuses, reconcile class levels with total level, and verify proficiency, equipment, and spells for the selected build. Keep conditional modifiers alongside their trigger. If recreating or advancing a sheet, preserve live trackers unless the user directs a reset.
5. Save the versioned standard PDF to `output/character_notes/`. When creating or updating character notes, save the editable notes and the [separate Character Abilities appendix source](references/file-management.md#character-abilities-appendix-source) to `output/character_notes/`.
6. Scan the generated character sheet for any missing or pending fields. If any are found, output a list of missing fields to output/questions.md and ask the user to provide the missing information. Repeat until all required information is collected.

## Extended Character Sheet

After finalizing the standard sheet, follow the [extended character sheet workflow](references/file-management.md#extended-character-sheet) if the player wants the PDF with the Character Abilities appendix.
