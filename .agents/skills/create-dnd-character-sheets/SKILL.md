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


# Templates and downloads

## Template selection

Classic uses the 2014 sheet design and Modern uses the 2024 sheet design. Apply the character’s confirmed rules edition to either design. A rules edition choice alone does not select a template.

An explicit layout or file request authorizes that export. Skip the table and template confirmation when the request identifies the files or layout. Generate them when the required character choices are confirmed. Treat explicit requests for the “2014 template” and “2024 template” as Default Classic and Default Modern, respectively. An unqualified “Default layout” requests both Default PDFs. For “Fancy” without a style, or when the player delegates the layout choice, use Fancy Classic for 2014 rules and Fancy Modern for 2024 rules. “Extended” without a format requests all three files: Extended Character Sheet (PDF), Character Notes (Word), and Character Abilities (Word).

Show the full table when the player has yet to choose an export.

| Layout              | Downloads                           | Description                                                                                                                                                       |
|---------------------|-------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Default Classic** | Classic Character Sheet (PDF)       | A fillable sheet using the official 2014 design.                                                                                                                  |
| **Default Modern**  | Modern Character Sheet (PDF)        | A fillable sheet using the official 2024 design.                                                                                                                  |
| **Extended Word**   | Character Notes (Word)              | Editable character sheet in Word format which can be used instead of the traditional PDF files.                                                                   |
| **Extended PDF**    | Extended Character Sheet (PDF)      | A base sheet with a detailed abilities appendix with character spells and abilities populated by the model.                                                       |
| **Fancy Classic**   | Fancy Classic Character Sheet (PDF) | The Classic base sheet with an appendix for abilities, detailed spells when applicable, and full backstory when supplied.                                         |
| **Fancy Modern**    | Fancy Modern Character Sheet (PDF)  | The Modern base sheet with detailed spells and full backstory when applicable. The abilities page appears when the base sheet needs more space for those details. |
| **Custom Word**     | Character Abilities (Word)          | An editable abilities document you can use on its own or export as a PDF appendix for a Default character sheet.                                                  |
| **Custom PDF**      | Completed character sheet (PDF)     | Upload a third-party PDF character sheet for the skill to populate.                                                                                               |

> Which layout would you like me to use?
> If you select a custom PDF template, you have to upload the template you would like me to populate.

For Extended exports that include a PDF, use Modern unless the player specifies Classic.

When delivering **Character Abilities.docx**, including for Custom Word, explain that the player can use it on its own in Microsoft Word or customize it, export it as a PDF, and append it to either the Default Classic or Default Modern character sheet.

## Generated files

For Custom PDF, inspect the supplied sheet before committing to an export. If the player supplies a template in another format, respect its layout and structure where the available tools allow. Use it as a reference for the requested PDF when feasible. Ask before substituting a different template or output format. If you can reliably populate the layout, save the result as a PDF and preserve any existing editable fields. If you cannot complete a usable PDF, explain the limitation and offer a bundled layout.

Render, save, and link the files listed for the selected layout. Prepare any rendering sources the export needs and link individual files when requested. Mention any edition-specific details that do not fit the selected design.

Save named PDFs as `$CHARACTER_NAME Character Sheet - $LAYOUT.pdf`, using `Default Classic`, `Default Modern`, `Extended`, `Fancy Classic`, `Fancy Modern`, or `Custom` as the suffix. In standalone projects save exports to `output/character_notes/`. In hosted chat use the session’s writable output directory. Follow the versioning workflow for all saves.

Read the [template instructions](assets/templates/README.md) before rendering. Use `Character Notes Template.docx` for the Word notes, `Character Template Extended.pdf` for Extended, and `Character Template Fancy.v3.pdf` for Fancy. For an extended PDF, use the finalized base sheet and current Character Abilities document. Follow the [extended PDF workflow](references/extended-character-sheet.md) for rendering and versioning.

### Preserve the supplied template

Use the supplied template as the visual base. Preserve its typography, column widths, margins, padding, border styling, and line thickness. For Fancy v3, keep the field dimensions and dividers fixed, edit headings to match the content, and duplicate the matching template page for overflow. For other templates, follow their layout instructions when adjusting section heights and dividers or splitting or merging fields.

Keep one multiline editable field per logical section or continuation box. Recalculate wrapping within the field’s usable width after layout changes. Handle overflow through continuation columns or pages with independent fields.

Verify both the rendered layout and section-level editability before delivery. Do not redesign the template or replace editable content with static text.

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

After finalizing the base sheet, follow the [extended character sheet workflow](references/extended-character-sheet.md) for the default Fancy PDF and any explicitly requested extended PDF.
