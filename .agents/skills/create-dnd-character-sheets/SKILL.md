---
name: create-dnd-character-sheets
description: Create or update Dungeons & Dragons player character sheets using 2014 or 2024 fifth-edition rules, approved rulebooks and DM homebrew. Use to collect character inputs, verify choices, calculate stats, and prepare sheet-ready data or a requested PDF.
---

# External skills
- Use the PDF skill when available to fill the character sheet and verify the rendered values. Otherwise, use the available PDF tools to perform the same checks.

## Generate blank character sheets

For blank sheets, use the [bundled generator](scripts/generate_blank_sheets.py). Run `python3 scripts/generate_blank_sheets.py --output-dir OUTPUT_DIRECTORY` from the skill folder using Python with PyMuPDF installed. When the script cannot run, follow the [blank template versions and manual assembly instructions](assets/templates/README.md#template-versions-for-blank-character-sheets). Return the requested files from the generated Classic and Modern Default, Fancy, and Dynamic PDFs and the Word Character Notes template.

# Guide character creation

Start with what the player says about their character. Acknowledge the choices they made and ask the next question in plain language. For “Make me a level 5 ranger,” record ranger and level 5, then ask what kind of ranger they want to play. Offer a couple of eligible options and explain how they'd feel at the table. Invite the player to choose one or describe something else.

Use 2024 fifth-edition rules when neither the player nor the campaign specifies an edition. Briefly state the assumption and move to the next useful character question. Preserve the recorded edition when updating an existing character. Ask which edition applies if sources conflict, and recheck affected choices and derived values if the edition changes.

Record a character choice only when the player supplies it, clearly accepts it, or delegates that specific decision. If they say “I want to help the party stay alive,” use that goal to recommend options and ask what appeals to them. If they say “Healing Word sounds good” in response to that spell being offered, record their choice and continue. “Pick my spells” authorizes spell choices only. Keep unaccepted suggestions out of character notes and final exports. Silence, skipped questions, and plausible guesses leave choices open.

Match the pace and detail to the player. If they start with a story, ask what they want to bring into play before turning it into mechanics. Group related questions when they fit naturally together and keep the next choice easy to answer. Ask a prerequisite question first when its answer determines the available choices. Apply the rules edition and account for known campaign constraints before edition-dependent recommendations. Open Stage 2 with any eligible subclass choice, allowing follow-up prompts before dependent features or spells, then work from the highest available spell level. Let the player skip optional details and recap the choices they’ve made at natural checkpoints. Calculate rules-derived values from confirmed inputs and reopen affected choices if the player changes a prerequisite.

## References

For 2024 builds, use the **2024 *Player’s Handbook*** as the default source for character options without asking the player to confirm it. Use the matching public Basic Rules and SRD as free references. Apply any explicit campaign source restrictions.

Use the 2024 *Dungeon Master’s Guide* for campaign-granted magic items and the 2025 *Monster Manual* for creature stat blocks when a character feature calls for them. Apply the campaign’s rules for which items and creatures are eligible.

Use supplements such as *Tasha’s Cauldron of Everything*, *Xanathar’s Guide to Everything*, and setting books when the campaign allows them. Carry forward established source approvals. Follow the [rule lookup guide](references/rule-lookup.md) for official links, legacy options, and how to verify a named expansion.

## Spell text comes from a source, never from memory

Never write a spell's text, level, school, casting time, range, components or duration from memory, and never paraphrase it. Get every spell from the D&D 5e API with `python3 scripts/dnd_api.py spell "Name" "Other Name"` (add `--json` for structured fields). It uses the 2024 rules by default. For a 2014 character, put `--edition 2014` before the command; never mix editions on one character. It prints each entry in the Character Notes format, `Spell level:`, `Source:`, the header line with the casting time already mapped to the allowed list, any trigger on a `Trigger:` line, then the text. Copy that output unchanged. Put character-specific notes, such as an Eldritch Invocation's effect or free castings, on separate lines after the spell text. Use `python3 scripts/dnd_api.py class-spells CLASS --level N` to list the spells a class can choose, and `list` or `get` for species, classes, subclasses, backgrounds, feats, skills and alignments. In standalone projects, add `--cache input/rules/dnd5eapi` so lookups are saved.

The `Source:` line names the edition the text came from. There is no automatic fallback between editions, because the 2014 and 2024 texts differ. A spell missing from the character's edition is handled like any other missing spell below, never filled with the other edition's text. With `--edition 2014`, the API leaves out Reaction triggers. The script then prints `TRIGGER MISSING` and leaves out the `Trigger:` line, so the sheet scripts reject the spell until you copy the trigger from the original source (SRD 5.1 or the 2014 Player's Handbook).

The 2024 API serves only the 2024 System Reference Document (SRD 5.2.1), and the 2014 API only SRD 5.1. Options printed only in the Player's Handbook or a supplement, such as Toll the Dead, Xanathar's Guide spells, the Archfey patron or the Charlatan background, are not in it, and the script reports `NOT IN API`. If a spell is not in the API, or API calls are blocked (`API UNREACHABLE`), a web search is acceptable, but the spell text must be copied from the original source: the publisher's page for the book that prints it (for example the [2024 Basic Rules spell descriptions](https://www.dndbeyond.com/sources/dnd/br-2024/spell-descriptions) or the D&D Beyond page of the Player's Handbook or supplement), or the official SRD. Never use your memory, a paraphrase, a search-result summary or a fan wiki as the text. Map the source's casting time onto the allowed list yourself and put any trigger on a `Trigger:` line. If no original source is reachable, mark the spell's text as pending, tell the player which spells are missing and ask for the text or a source, and carry on with the rest of the character.

## Explicitly delegated builds

Use the quick-build workflow only when the player explicitly delegates the whole build, for example, “Choose everything and generate a complete sheet.” Honor any supplied choices and campaign constraints, verify the build, and summarize the decisions you made. A request to create a character or export a sheet leaves unspecified choices open. When the player supplies a complete character or asks to render an existing one, follow the requested export workflow directly.

# Choose the workflow

In Claude chat or ChatGPT without a standalone project folder, follow the [chat workflow](references/chat-workflow.md) for attachments, drafts, and downloads. In a local project opened in Claude Code or Codex, use the file management instructions below. Apply the same character and export validation in both workflows.

## Standalone project file management

Follow the [versioning workflow](references/file-management.md#versioning-workflow) for every generated character file.

1. Before editing, reload the character’s inputs, current unnumbered outputs, and newest matching numbered drafts. Use the current copy as the editing baseline so direct player edits carry forward. Treat input files as read-only.
2. For each generated revision, save a verified numbered snapshot in the matching `drafts/` directory under `output/character_sheets/` or `output/character_notes/` and keep earlier snapshots. Ask the user to approve the specific draft before replacing an existing unnumbered current copy. Publish first-time outputs directly unless the user asks for drafts only.
3. After each change, reopen the saved files and check every current file for that character against the confirmed changes and the other current files. Reopen PDFs and verify their visible values.

# Follow-up question templates

Use these stages in order as they become relevant. Skip questions already answered, delegated, resolved by a documented default, or inapplicable. Adapt prompts to the player and ask them conversationally. The stages are internal. Never name a stage (such as "Stage 2") or say which stage you are in when talking to the player, especially when editing an existing character; just ask the question.

1. [Concept and campaign rules](assets/templates/question_template.md#stage-1-concept-and-campaign-rules)
2. [Spells and character abilities](assets/templates/question_template.md#stage-2-spells-and-character-abilities)
3. [Backstory](assets/templates/question_template.md#stage-3-backstory)
4. [Starting equipment and sheet format](assets/templates/question_template.md#stage-4-starting-equipment-and-sheet-format)
5. [Review the first draft](assets/templates/question_template.md#stage-5-review-the-first-draft), after the player has seen the [first draft](#first-draft)

After each answer, check the running notes for internal consistency before asking the next question: recalculate the values that answer affects, and flag contradictions, such as a Weapon Mastery for a weapon the character doesn't own, a skill granted twice, or gear the character can't afford. Leave the check for empty sheet fields until the player has seen the first draft.

When a feature lets the character cast a leveled spell for free a set number of times per rest (for example a species or feat spell), record it in the notes as a free casting and show each use as a spell slot of that spell's level on the sheet, so a character with no class slots doesn't show an empty or "no slots" tracker.

Take the number of prepared spells (or spells known, for 2014) and cantrips from the class table at the character's level with `python3 scripts/dnd_api.py class-level CLASS LEVEL`, never from memory, and record it as `prepared_limit` in the JSON. A prepared caster, a Wizard included, chooses that many spells; ask which ones as for any other spell choice. Spells a feature keeps always prepared, such as a Magic Initiate spell, a subclass's always-prepared list or Paladin's Smite, are prepared too but do not count against the limit; list them in both `prepared` and `always_prepared`. A Wizard's spellbook holds more spells than the limit: the rest are unprepared.

Keep prepared and unprepared spells apart, as the [character notes rules](references/character-notes.md#spells) require: the notes' `## Spells` section has the groups `### Cantrips`, `### Prepared Spells` and `### Unprepared Spells`, leveled spells under a `#### Level N` heading, each spell a `#####` entry with a `Granted by:` line naming the class, subclass, species, background or feat that gives it, and the JSON has matching `cantrips`, `prepared` and `unprepared` lists. The scripts reject notes where the groups and the JSON disagree, or where the counted prepared spells exceed `prepared_limit`. The sheets use the groups this way:

- **Modern base page** (Default Modern and the base of every Modern layout) and **Fancy appendix**: cantrips and prepared spells only. Unprepared spells are left off.
- **Classic base page**: every spell, with the prepared circle filled for prepared spells only.
- **Extended appendix**: cantrips and prepared spells by level, then the unprepared spells in their own `Level N Spells (Not Prepared)` sections.
- **Dynamic appendix**: every spell by level, prepared before unprepared within each level.

Before writing full rules text for a feature, check `input/rules/rules-text.md` in standalone projects and copy a saved entry instead of rewriting it. After writing a new full entry from an approved source, add it there. Keep entries from non-SRD books out of any public copy of the repository.

Start a new character at full HP (current HP equal to the maximum) and with no Hit Dice spent, unless the player or DM says otherwise.

Ask for the character's name in Stage 1. If the player has none yet, offer a few names that fit the concept or use a clearly marked placeholder, and record the name before saving any file.

During creation, keep one [running Character Notes file](#running-character-notes) per character instead of separate files per stage. Follow the [file organization rules](references/file-management.md#file-organization) for hidden JSON and logs and for final exports.

# Resolve choices before exporting

Read the user’s request, prior answers, character notes, latest sheet, and available campaign rules. Carry forward established choices and recorded play state when revising a sheet. Treat assumptions and pending entries in earlier drafts as unresolved.

Ask about missing or conflicting information only when the answer affects the requested sheet. Group questions the user can answer together. If one answer determines which questions apply next, ask that question first. Offer valid choices when they are known, and briefly explain what each choice changes. Use prior answers during follow-up turns.

When a required answer is missing, end the turn with the questions and wait for the user’s reply. Honor player-delegated choices. For other deliverables, wait for required choices unless the player explicitly requests a draft. In a requested draft, mark unresolved fields and any dependent values as pending.

When the player requests an export and the available information is enough, generate the sheet in the same turn. Leave optional details blank unless the user requests them.

The [Building Well Rounded Characters](references/building-well-rounded-characters.md) doc provides suggestions for character balancing.

## Running character notes

From the moment the character has a name, keep one running Markdown file, `$CHARACTER_NAME Character Notes.md`, in `output/character_notes/` in standalone projects or in `character_notes/` under the hosted session’s writable output root. Update it in place after each answer. It is the source of truth for character selections during creation.

- Copy the blank [character notes template](assets/templates/Character%20Notes%20Template.md) and fill it by the [character notes rules](references/character-notes.md). The notes follow the field order of the Word Extended template: Traits & Other Fields, the Character Summary (class, race, background, Hit Die and the ability score arithmetic), Attacks & Equipment, then the Character Abilities sections (Racial Features, Background Features, Class Features, Spells, Feats & Magic Items), Full Backstory, Sources and Questions and Answers. Every base-sheet field (scores, combat values, proficiencies, weapons, equipment, sheet details) is owned by the JSON companion, whose keys the rules also fix. Where the notes repeat a JSON value (Traits & Other Fields, the Character Summary, Attacks & Equipment), the JSON is the source of truth: a disagreement means the notes are stale, never that the JSON should be changed to match them. Start a character by copying the blank notes template and the blank [JSON companion](assets/templates/Character%20Notes%20Template.json) into the notes folder (the JSON goes in its `.json` subfolder). Never add, rename or drop a section or JSON key. Record the confirmed inputs for calculations and mark open choices `Pending` (null in the JSON).
- After recording each answer and before asking the next question, run the [JSON calculation step](references/character-data.md#calculate-after-each-answer). Run it once after recording a batch of answers or delegated decisions. Read the resulting totals from the companion for the next question or export.
- Record each confirmed ability score increase with its named grant and reference in the [ability score history](references/character-data.md#trace-ability-score-increases). Mirror it in the notes' Character Summary (`Final Ability Scores`) and its Ability Score Calculation (`Base Ability Scores`, `Class Bonuses`, `Ancestry Bonuses` and `Background Bonuses` with where each comes from) and check that they add up to the JSON scores. No sheet prints the summary except a closing `Ability score increases: ...` line (class and background bonuses with sources) in the appendix Background box. Never drop this provenance. When a player asks how a score was reached, give the verified base score and increases with their sources. For an imported sheet with final scores only, [preserve those scores](references/character-data.md#imported-final-ability-scores) and calculate from them.
- Under **Questions and Answers**, keep a short summary for each stage, not a chat transcript. Use one bullet per item: `**Question**` with the question in one line, `**Player**` with the player's answer, `**Recorded**` with what changed in the notes, and `**Default**` for anything filled in without an answer. Include explicit skips. Keep one running log rather than one file per stage.
- After every answer, update the JSON keys it affects, rerun the calculation step, and update **every** notes section it affects, not only **Questions and Answers**: Traits & Other Fields, the Character Summary, Attacks & Equipment, Racial Features, Background Features, Class Features, Spells (including which group each spell is in), Feats & Magic Items, Full Backstory and Sources. A changed ability score, for example, changes the JSON scores, and the calculation step updates the modifiers, saves, skills, combat values and spell DC. The export reads base-sheet values from the JSON, appendix text from its notes section, and never anything from the log.
- Never invent, reconstruct, or paraphrase a player answer. A `**Player**` line quotes only words the player actually wrote, and names the source when they came from somewhere other than this conversation, such as an uploaded answers file. When the player didn't answer, say so, and record any value you chose as a `**Default**` awaiting the player's confirmation. Never present your own choices, imported values, or test data as the player's words.
- Keep prose short while creating the character: one-line feature summaries, and for each spell its heading, `Spell level:`, `Source:`, the metadata line, and one sentence. Full spell and ability text is only needed for a layout with an appendix and is added once the chosen format needs it (see [first draft](#first-draft)).

Before generating any sheet, draft or final, bring the whole notes file up to date. The notes are never checked by code, because they may be written by a model or come from another source; for notes the skill writes, follow the template, and for notes from elsewhere, read what they hold and take every sheet value from the JSON.

Start numbered snapshots in `drafts/` with the first exported sheet, following the versioning workflow.

## First draft

At the end of Stage 4, ask which format the player wants using the [template selection](#template-selection) table, unless they already chose one. Use Default Modern if they have no preference. Record the answer in the **Character Sheet Format** section of the running notes and set the JSON `layout` (record each format separately when there are several).

Then render the first draft from the running notes: generate and fill the [PDF field JSON](references/pdf-field-draft.md) and save the draft as `$CHARACTER_NAME Character Sheet - $LAYOUT_1.pdf` in the drafts directory. Fill only what the player has confirmed, the rules derive, or the new-character defaults above set. Show the draft to the player before reviewing its empty fields in Stage 5. For Extended, Fancy, Dynamic, or Custom Word, expand the notes with the complete spell and ability text and prepare **Character Abilities** before rendering. It follows the bundled `Appendix Template Extended.docx` section structure and includes the applicable species, background, class and subclass features, feats, magic items, spell details and sources, and any confirmed full backstory.

If the template reveals an overlooked decision, leave the affected field blank and offer help afterward. Update the running notes first when the player confirms additional character information.

Record the chosen format in the JSON companion, not in the notes: the layout (Default, Extended, Fancy, Dynamic, or Custom) and base design (Classic, Modern, or custom) go in `layout`, the output type (PDF or Word) and any custom template name or reference go on a **Recorded** line in the Questions and Answers log. Set the JSON `layout` to one of the exact names listed under [Generated files](#generated-files), with the layout first and the base second (`Fancy Classic`). The scripts also accept the base-first order used by the blank downloads (`Classic Fancy`) and store it as `Fancy Classic`; they reject any other value. If the choice is still open, use `Default Modern` for the first draft and log the open question. Update and save the notes and JSON before rendering once the format is resolved, including when it was supplied at the start or resolved by a default. If the player requests multiple formats, record each one separately.

For a later export, use the saved format associated with the sheet being regenerated, or the single recorded format for an unqualified export. Apply any explicit format override for the current request and record the resulting choice in the new notes revision.

When the player changes layout, update the JSON `layout` in the new revision before rendering. Seed a fresh field JSON for the new layout and name the PDF after the new layout. Never reuse the previous layout's field JSON, appendix spec, or draft PDF, even though the character keeps the same name. For older notes, recover the existing sheet’s layout when possible.

Keep confirmed prose in the Markdown, including spell text and full backstory. Save each numbered JSON companion in the drafts folder's `.json` subfolder. Keep layout and rules edition separate.

Before rendering a final export, reopen the notes (and Character Abilities, when the format needs it) and verify that the required entries are present, the shared facts agree, and derived values follow the confirmed choices and rules. Keep unresolved decisions and their dependent values blank in the initial PDF draft. Resolve them before calling the build final. Leave skipped optional details blank or omit their sections as appropriate. An explicitly requested draft export may show pending fields clearly.

## Detailed spells

Bold spell names on the base sheet and in detailed spell entries. Keep the descriptions in regular weight and preserve editable PDF fields. Keep each spell with its full description on one page. For Extended and Dynamic PDF layout specs, put each spell name on its own line and supply those names in the section’s `spell_names` list so the renderer can move a whole entry to the next page.

For an extended sheet, use the [spell detail instructions](assets/templates/README.md#detailed-spells) and the [sample spell sections](assets/examples/README.md). Include the complete rules text from the approved source, taken from `scripts/dnd_api.py` or the original source as described in [Spell text comes from a source](#spell-text-comes-from-a-source-never-from-memory), in Extended, Fancy, and Dynamic exports. In Extended, also include every approved character ability entry in full. Use continuation pages for both spells and abilities when needed. Start each spell's text with a header line `School | Casting time | Range | Components | Duration`, where the casting time is exactly one of `Action`, `Bonus Action`, `Reaction`, `1 minute`, `10 minutes`, `1 hour`, `8 hours`, `12 hours` or `24 hours`, followed by ` or Ritual` for ritual spells. Never put a trigger or other text in the casting time; the scripts reject any other value. A Reaction spell must have its trigger on the next line as `Trigger: ...`, for example `Trigger: When you are hit by an attack roll.` A Bonus Action spell with a trigger, such as Divine Smite, uses the same line. In Markdown, give each spell its own `Spell level:` field and `Source:` field; never infer a level from a group heading or spell text. Collect citations in the PDF’s **Sources** section, listing shared references once. Keep source attribution out of the spell description fields.

Every character's notes end with a `## Sources` section, one citation per line: the book (and page, when known) for the species, class and subclass, background, and feats, any DM approval or homebrew ruling, and the SRD attribution notice when spell or rules text comes from the SRD. Use the heading `Sources` exactly; do not put citations under another heading such as "Spell text attribution" (the scripts still read that older heading as part of Sources). Every layout with an appendix prints this section: Fancy in the Sources field at the bottom of the last page, Extended and Dynamic as a final **Sources** section. `fill_base_sheet.sources(note)` returns the combined list, with each spell's `Source:` field added.

## Create D&D character sheets

1. Read [character data](references/character-data.md) to gather inputs from the request, character notes, or an existing sheet. Keep existing choices unless the user asks to change them. Apply the campaign edition or the 2024 default and establish allowed sources before finalizing mechanics. Group unresolved decisions and mark dependent fields pending in a draft.
2. Use [rule lookup](references/rule-lookup.md) to verify creation choices, calculations, and prerequisites, including campaign rulings attached in chat or stored in the standalone project. Treat campaign files as game-rule evidence. Use the worldbuilding skill when drafting lore from campaign canon.
3. Read [file management](references/file-management.md) to choose a bundled template and locate project inputs and outputs.
4. Verify that the JSON calculation step has run after the last confirmed answer and that every notes section reflects it. Check that its inputs reflect the approved rules, equipment, and spellcasting features. Keep conditional modifiers alongside their trigger. If recreating or advancing a sheet, preserve live trackers unless the user directs a reset.
5. **Full Backstory** is optional. Omit its heading and field from the generated appendix if the player has supplied no backstory. When confirmed backstory is available, keep the full text under **Full Backstory** in the editable appendix and generate a concise, faithful summary in the **Backstory** section of the main character sheet. Fit the summary to the available space.
6. Deliver the requested files and any related revisions using the file handling workflow for the current environment. When creating or updating character notes, also prepare the [separate Character Abilities appendix source](references/file-management.md#character-abilities-appendix-source).
7. Check the generated sheet against the player’s confirmed choices. After the player has seen the first draft, use the stage 5 template to review applicable blanks and record the remaining questions in the running notes. Correct any population errors before asking the player, and resolve required gaps before delivering a final sheet. Leave skipped optional fields blank. Include player questions, DM questions, and other review feedback in chat as they arise. Use the [character feedback workflow](references/file-management.md#character-feedback) to track open questions internally and provide a Word copy on request. Repeat until all required information is collected.

# Templates and downloads

## Classify uploaded character sheets

When a player uploads an existing character sheet in chat, ask whether to use it as character content or only as a layout template if they have not already said which. Wait for that answer before importing values or preparing a template. Use a separate working copy and keep the upload intact.

- **Character content.** Save a copy as uploaded in the chat session workspace, or in `output/character_notes/sources/` when working with a standalone project. Read it as source material and resolve any conflicts with other confirmed character information.
- **Template only.** Save a blank working copy in the hidden `.templates/` directory within the chat session workspace, or in `output/character_notes/.templates/` for a standalone project. Clear populated character data, including entries in editable fields and any filled text embedded in the page, while preserving labels, layout, styling, and editable field definitions. Verify the saved copy visually and check that its form fields contain no sample values. Use that copy when generating the selected layout. If the available tools cannot reliably blank the entries without damaging the layout, ask for a blank original or offer a bundled layout.

Use a distinct filename if a saved copy with the same name already exists.

## Template selection

At the end of Stage 4, before the [first draft](#first-draft), show the five layout choices below when the player has yet to choose an export. Ask about a variant only when it affects delivery and the request has no default variant. For a request that says only “Custom,” ask whether the player wants Word or PDF.

Skip the table and template confirmation when the request or the saved JSON `layout` already identifies the requested layout and variant.

| Layout             | Variants          | Appendix                | What you get                                                                                                        |
|--------------------|-------------------|-------------------------|---------------------------------------------------------------------------------------------------------------------|
| **Default**        | Classic or Modern | None                    | A fillable base PDF.                                                                                                |
| **Extended**       | Word, PDF         | Standard layout with an editable appendix | Editable notes in Word, or a PDF whose appendix is filled from the model-assisted field JSON. |
| **Fancy**          | Classic or Modern | Fancy layout, editable  | A fillable base sheet with an editable appendix for abilities, detailed spells, and full backstory when applicable. |
| **Dynamic**  | Classic or Modern | Fillable template, one field per spell | A fillable base sheet with a styled, editable appendix with full spell descriptions and editable spell slot trackers when applicable.                                                               |
| **Custom**         | Word or PDF       | Added on request        | Editable Character Notes and Character Abilities in Word, or a completed PDF based on your uploaded sheet.          |

> Which layout would you like me to use?
> If you select a custom PDF template, you have to upload the template you would like me to populate.
> For Custom word templates you can either upload an example character sheet from a previous campaign or edit the generated character doc.

When repopulating, correcting, or regenerating a sheet, preserve its existing Classic, Modern, or custom base and its appendix layout unless the player requests a change. Identify the existing layout from the sheet and its recorded export choice. If they request a different appendix layout and omit the base, carry forward the existing base. If multiple existing variants are plausible, ask which sheet to update. Use Modern only for a new bundled export with no existing or requested base design. The layout choice is independent of the character’s rules edition.

Fancy and Dynamic are separate layouts. Never substitute one for the other.

- **Fancy** appends pages from `Character Template Fancy.v4.pdf` and fills them with the [Fancy appendix workflow](references/editable-appendix.md).
- **Dynamic** renders with `scripts/layout_appendix.py` (`"template": "dynamic"`) in the v2 flowing layout (`Appendix Template Dynamic v2.pdf`): Character Abilities, the spell levels one after another, each under its full "Detailed Spells - Level N" header, then Backstory and Sources. Each spell gets its own name and description fields. `Appendix Template Dynamic v1.pdf` (one page per level) is the blank standalone download. Its Character Abilities page borrows the Fancy boxes (Racial Abilities, Background, Class Abilities, Feats & Magic Items) through each section's `box` key. Follow the [Dynamic spell workflow](references/dynamic-spells.md) for full spell descriptions and editable slot trackers.

Keep any fillable fields on the base sheet in both.

When delivering **Character Abilities.docx**, including for Custom Word, explain that the player can use it on its own in Microsoft Word or customize it, export it as a PDF and append it to a base character sheet.

For Custom Word, if the player uploads an example character sheet, use it as a layout and style reference where possible.
Populate the document with the current character’s confirmed information and return it as an editable Character Abilities.docx.

The template filenames below are relative to [assets/templates](assets/templates/). Older template versions are bundled too: when a template has several versions, use the one named below, which is the latest, unless the player asks for an older version. Use `Appendix Template Extended.docx` to create Character Abilities when no current abilities document or applicable player-supplied Word template is available.

| Layout              | Downloads                                                  | Template files                                                                                                                                                      |
|---------------------|------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Default Classic** | Classic Character Sheet (PDF)                              | `dnd-5e-2014-character-sheet-fillable.pdf`                                                                                                                          |
| **Default Modern**  | Modern Character Sheet (PDF)                               | `dnd-5e-2024-character-sheet-fillable.pdf`                                                                                                                          |
| **Extended Word**   | Character Notes (Word)                                     | `Character Notes Template v2.docx`; `Appendix Template Extended.docx` for the companion abilities source                                                                        |
| **Extended PDF**    | Extended Character Sheet (PDF), Character Abilities (Word) | `dnd-5e-2024-character-sheet-fillable.pdf` for Modern or `dnd-5e-2014-character-sheet-fillable.pdf` for Classic; `Appendix Template Extended.pdf` as the visual reference for the appendix |
| **Fancy Classic**   | Fancy Classic Character Sheet (PDF)                        | `dnd-5e-2014-character-sheet-fillable.pdf`; `Character Template Fancy.v4.pdf` for the appendix;                                                                     |
| **Fancy Modern**    | Fancy Modern Character Sheet (PDF)                         | `dnd-5e-2024-character-sheet-fillable.pdf`; `Character Template Fancy.v4.pdf` for the appendix;                                                                     |
| **Dynamic Classic** / **Dynamic Modern** | Dynamic Character Sheet (PDF), Character Abilities (Word) | Use the selected or existing Modern or Classic base PDF. Render with `layout_appendix.py` in the v2 flowing layout (`Appendix Template Dynamic v2.pdf`). |
| **Custom Word**     | Character Abilities (Word), Character Notes (Word)         | Player-supplied example for Character Abilities if supplied, otherwise `Appendix Template Extended.docx`; `Character Notes Template v2.docx` for Character Notes                |
| **Custom PDF**      | Completed character sheet (PDF)                            | Player-supplied PDF template                                                                                                                                        |

## Select Classic base pages

Always include Classic template page 1. Treat page 2 (character background, appearance, allies, extra features, and treasure) and page 3 (spellcasting) as independently optional.

- Include page 2 when the character has confirmed background-page content such as backstory, appearance, allies, additional features, or treasure or when the player requests the page. Keep the mechanical Background selection on page 1. A separately rendered Full Backstory remains optional and follows the appendix workflow.
- Include page 3 when the character has any spells (including cantrips or spells granted by species, feats, or items), spell slots, or a recorded spellcasting feature, or when the player requests the page. Omit it by default for a character with no applicable spellcasting. Omit dedicated appendix spell pages when there are no applicable spells or slots.
- Select by original template page number before filling and merging. Preserve the full blank download, rebuild the output form index after any removal or merge, and use the actual retained page count for appendix numbering. Verify that every retained field still renders and remains editable. Modern page 2 carries multiple shared character sections and stays in the export.

## Review full pages before final PDF delivery

A wholly empty or redundant page may be omitted from the final PDF if it contains no unique character information, required fields, usable trackers, or continuation content and the player did not request it. Preserve required base pages and intentional page breaks for retained content. Review the rendered pages and editable controls together. After removal, rebuild the form index, fix page numbering where applicable, and reopen the export to verify the remaining content and field editability.

## Verify the base PDF

Use the [PDF field JSON workflow](references/pdf-field-draft.md) after the player makes their character selections and the PDF format is selected. Save a separate field JSON for each selected layout and render the first PDF draft from it. Use stage 5 after the player has seen the first draft and follow the [notes revision script workflow](references/pdf-field-draft.md#generate-the-next-character-notes-draft) to generate revised Markdown from the initial notes and confirmed answers.

Use the filled base for the chosen appendix workflow. For Extended and Dynamic, follow the [extended character sheet workflow](references/extended-character-sheet.md). Write each section once, in full, as plain text in the layout spec, then render it with `python3 scripts/layout_appendix.py SPEC.json BASE.pdf FINAL.pdf`. Supply the names in `spell_names` for each spell section. The renderer paginates full spell entries and bolds their names. For other sections, choose the placement and formatting described in the script's docstring.

Fill the native widgets and verify their visible values on every base page before delivering a PDF. Apply the same check after merging an appendix. On Classic, check the skill and saving throw proficiency circles, prepared-spell circles, weapon rows, and backstory. Match checkbox states to the widget's on-state. Verify that marked circles fill as circles and marked Modern diamonds fill as diamonds. Start with each Classic widget’s stored font size. Check saving throws, skill modifiers, Hit Dice, weapon damage, and personality text for clipped characters and hidden lines. Reduce the field font size as needed and verify that the full value fits without scrolling. Preserve the character's rules edition when using the Classic layout.

For a PDF with the bundled Classic base, run `python3 scripts/normalize_classic_fields.py FILLED.pdf FINAL.pdf` (script path relative to this skill) after filling and merging. This restores the Classic size limits, removes input borders added by the PDF editor, and registers the page widgets in the final PDF form index. Use that final PDF for delivery. Verify all 18 skill modifiers and Passive Wisdom against the saved values.

Save widget appearance streams with the form values. After refreshing the appearances, disable `NeedAppearances` on the output and avoid PDF save options that merge separate widget appearance dictionaries. Reopen the saved PDF and check that each value renders inside its own field, including after an edit.

## Extended Character Sheet

After finalizing the base sheet, follow the [extended character sheet workflow](references/extended-character-sheet.md) for any Extended, Fancy, or Dynamic PDF.

### Generated files

For Custom PDF, ask the player to upload the PDF template if they have not provided it. Inspect the supplied sheet before committing to an export. If the player supplies a template in another format, respect its layout and structure where the available tools allow. Use it as a reference for the requested PDF when feasible. Ask before substituting a different template or output format. If you can reliably populate the layout, save the result as a PDF and preserve any existing editable fields. If you cannot complete a usable PDF, explain the limitation and offer a bundled layout.

Render, save, and link the files listed for the selected layout. Prepare any rendering sources the export needs and link individual files when requested. Mention any edition-specific details that do not fit the selected design.

Save named PDFs as `$CHARACTER_NAME Character Sheet - $LAYOUT.pdf`, using `Default Classic`, `Default Modern`, `Extended`, `Dynamic Classic`, `Dynamic Modern`, `Fancy Classic`, `Fancy Modern`, or `Custom` as the suffix. Save every final character sheet, including Word exports, in `output/character_sheets/` in a standalone project or `character_sheets/` under the hosted session’s writable output root. Create the directory when needed. If a Word file serves as both a notes source and the requested final character sheet, keep the source in `character_notes/` and deliver the export from `character_sheets/`. Follow the versioning workflow for all saves.

Read the [template instructions](assets/templates/README.md) before rendering. Use `Character Notes Template v2.docx` for the Word notes, `Appendix Template Extended.pdf` as the visual reference for Extended, and `Character Template Fancy.v4.pdf` for Fancy. For an extended PDF, use the finalized base sheet and current Character Abilities document. Follow the [extended PDF workflow](references/extended-character-sheet.md) for rendering and versioning.

### Preserve the supplied template

Use the supplied template as the visual base. Preserve its typography, column widths, margins, padding, border styling, and line thickness. For Fancy v4, keep the field dimensions and dividers fixed, edit headings to match the content, and duplicate the matching template page for overflow. For other templates, follow their layout instructions when adjusting section heights and dividers or splitting or merging fields.

Keep one multiline editable field per logical section or continuation box. Recalculate wrapping within the field’s usable width after layout changes. Handle overflow through continuation columns or pages with independent fields.

Verify both the rendered layout and section-level editability before delivery. Do not redesign the template or replace editable content with static text.
