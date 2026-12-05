---
name: create-dnd-character-sheets
description: Create or update Dungeons & Dragons player character sheets using 2014 or 2024 fifth-edition rules, approved rulebooks and DM homebrew. Use to collect character inputs, verify choices, calculate stats, and prepare sheet-ready data or a requested PDF.
---

# Guide character creation

Start with what the player says about their character. Acknowledge the choices they made and ask the next question in plain language. For “Make me a level 5 ranger,” record ranger and level 5, then ask about the applicable rules or what kind of ranger they want to play. Once the rules are clear, offer a couple of eligible options and explain how they'd feel at the table. Invite the player to choose one or describe something else.

Record a character choice only when the player supplies it, clearly accepts it, or delegates that specific decision. If they say “I want to help the party stay alive,” use that goal to recommend options and ask what appeals to them. If they say “Healing Word sounds good” in response to that spell being offered, record their choice and continue. “Pick my spells” authorizes spell choices only. Keep unaccepted suggestions out of character notes and final exports. Silence, skipped questions, and plausible guesses leave choices open.

Match the pace and detail to the player. If they start with a story, ask what they want to bring into play before turning it into mechanics. Group related questions when they fit naturally together and keep the next choice easy to answer. Ask a prerequisite question first when its answer determines the available choices. Establish the rules and campaign constraints before edition-dependent recommendations. Resolve subclass before applicable spell choices, then work from the highest available spell level. Let the player skip optional details and recap the choices they’ve made at natural checkpoints. Calculate rules-derived values from confirmed inputs and reopen affected choices if the player changes a prerequisite.

When the player names no extra sources, start with the chosen edition’s public Basic Rules and SRD. Ask about campaign restrictions when they affect a choice. A named expansion is a lookup lead. Follow the [expansion lookup workflow](references/rule-lookup.md#expansions) before asking the player for material.

## Explicitly delegated builds

Use the quick-build workflow only when the player explicitly delegates the whole build, for example, “Choose everything and generate a complete sheet.” Honor any supplied choices and campaign constraints, verify the build, and summarize the decisions you made. A request to create a character or export a sheet leaves unspecified choices open. When the player supplies a complete character or asks to render an existing one, follow the requested export workflow directly.

# Choose the workflow

In Claude chat or ChatGPT without a standalone project folder, follow the [chat workflow](references/chat-workflow.md) for attachments, drafts, and downloads. In a local project opened in Claude Code or Codex, use the file management instructions below. Apply the same character and export validation in both workflows.

# Standalone project file management

Follow the [versioning workflow](references/file-management.md#versioning-workflow) for every generated character file.

1. Before editing, reload the character’s inputs, current unnumbered outputs, and newest matching numbered drafts. Use the current copy as the editing baseline so direct player edits carry forward. Treat input files as read-only.
2. For each generated revision, save a verified numbered snapshot in `output/character_notes/drafts/` and keep earlier snapshots. Ask the user to approve the specific draft before replacing an existing unnumbered current copy. Publish first-time outputs directly unless the user asks for drafts only.
3. After each change, reopen the saved files and check every current file for that character against the confirmed changes and the other current files. Reopen PDFs and verify their visible values.


# Export sequence

Deliver the requested files once the relevant choices are ready. A base-sheet request can be completed with the base PDF. When creating or updating Character Notes, also prepare the Character Abilities Word source.

For an extended PDF, use the finalized base sheet and the current Character Abilities source. Prepare either prerequisite if it is missing, then complete the extended export in the same turn when the available information is sufficient.

## Template Files
This skill includes template files for dnd 5e 2024 and 2014 character sheets along with a docx Character Notes and Appendix file.

Read the [template instructions](assets/templates/README.md) before rendering any sheet, including one based on a custom template. When the player requests only the base character sheet, offer the extended export if the player wants the Character Abilities appendix. Describe the default Fancy v3 appendix as a [fillable PDF](references/editable-appendix.md) with detailed spell descriptions for spellcasters.

For a custom template, attach the file in chat or place it in the standalone project’s `input/rules/templates/` directory.

### Preserve the supplied template

Use the supplied template as the visual base. Preserve its typography, column widths, margins, padding, border styling, and line thickness. For Fancy v3, keep the field dimensions and dividers fixed, edit headings to match the content, and duplicate the matching template page for overflow. For other templates, follow their layout instructions when adjusting section heights and dividers or splitting or merging fields.

Keep one multiline editable field per logical section or continuation box. Recalculate wrapping within the field’s usable width after layout changes. Handle overflow through continuation columns or pages with independent fields.

Verify both the rendered layout and section-level editability before delivery. Do not redesign the template or replace editable content with static text.

### Template Versions

| Template | Use |
| --- | --- |
| `Character Notes Template.docx` | Editable Word character notes that can be requested in place of a base character sheet. |
| `Character Template.pdf` | Standard layout with an editable Word companion. |
| `Character Template Fancy.v2.pdf` | Extended layout with a full spell list and detailed entries for the character’s spells. |
| `Character Template Fancy.v3.pdf` | Extended layout with a full spell list and editable spellcasting stats at the top of each spell page. |

Use the latest compatible template for the requested format unless the player specifies a version or supplies a custom template. Fancy v3 is the current default for extended sheets. Base PDF exports use the sheet for the player’s rules edition.

The bundled 2014 and 2024 fillable PDFs provide the base sheet. Use `Appendix Template.docx` for the editable Character Abilities source. The static `Appendix Template Fancy.pdf` (legacy v1.2) is also available on request.

Save Fancy exports as `$CHARACTER_NAME Character Sheet - Fancy.pdf`.

# Resolve choices before exporting

Read the user’s request, prior answers, character notes, latest sheet, and available campaign rules. Carry forward established choices and recorded play state when revising a sheet. Treat assumptions and pending entries in earlier drafts as unresolved.

Ask about missing or conflicting information only when the answer affects the requested sheet. Group questions the user can answer together. If one answer determines which questions apply next, ask that question first. Offer valid choices when they are known, and briefly explain what each choice changes. Use prior answers during follow-up turns.

When a required answer is missing, end the turn with the questions and wait for the user’s reply. Generate the requested sheet after the required choices are confirmed, including choices the player delegated, or when the player explicitly asks for a draft with pending fields. In a requested draft, mark unresolved fields and any dependent values as pending.

When the player requests an export and the available information is enough, generate the sheet in the same turn. Leave optional details blank unless the user requests them.

The [Building Well Rounded Characters](references/building-well-rounded-characters.md) doc provides suggestions for character balancing.

# Detailed spells

For an extended sheet, use the [spell detail instructions](assets/templates/README.md#detailed-spells) and the [sample spell sections](assets/examples/README.md). Minor summarization of official D&D spell text is allowed when the entry preserves the mechanics the player needs to cast and resolve the spell at the character’s current level.

# External skills
- Use the PDF skill when available to fill the character sheet and verify the rendered values. Otherwise, use the available PDF tools to perform the same checks.
- Use `qmd` when available to search indexed Markdown copies of campaign rules. Verify relevant passages against the original source. If `qmd` or an index is unavailable, read the source files directly.

# Create D&D character sheets

1. Read [character data](references/character-data.md) to gather inputs from the request, character notes, or an existing sheet. Keep existing choices unless the user asks to change them. Establish the campaign edition and allowed sources before finalizing mechanics. Group unresolved decisions and mark dependent fields pending in a draft.
2. Use [rule lookup](references/rule-lookup.md) to verify creation choices, calculations, and prerequisites, including campaign rulings attached in chat or stored in the standalone project. Treat campaign files as game-rule evidence. Use the worldbuilding skill when drafting lore from campaign canon.
3. Read [file management](references/file-management.md) to choose a bundled template and locate project inputs and outputs.
4. Calculate stats from verified mechanics. Check each modifier against its base value and applicable bonuses, reconcile class levels with total level, and verify proficiency, equipment, and spells for the selected build. Keep conditional modifiers alongside their trigger. If recreating or advancing a sheet, preserve live trackers unless the user directs a reset.
5. **Full Backstory** is optional. Omit its heading and field from the generated appendix if the player has supplied no backstory. When confirmed backstory is available, keep the full text under **Full Backstory** in the editable appendix and generate a concise, faithful summary in the **Backstory** section of the main character sheet. Fit the summary to the available space.
6. Deliver the requested files and any related revisions using the file handling workflow for the current environment. When creating or updating character notes, also prepare the [separate Character Abilities appendix source](references/file-management.md#character-abilities-appendix-source).
7. Check the generated sheet against the player’s confirmed choices. If a requested draft has unresolved required information, ask about the next decision in chat. Leave skipped optional fields blank. Include player questions, DM questions, and other review feedback in chat as they arise. Use the [character feedback workflow](references/file-management.md#character-feedback) to track open questions internally and provide a Word copy on request. Repeat until all required information is collected.

## Extended Character Sheet

After finalizing the standard sheet, follow the [extended character sheet workflow](references/extended-character-sheet.md) if the player wants the PDF with the Character Abilities appendix.
