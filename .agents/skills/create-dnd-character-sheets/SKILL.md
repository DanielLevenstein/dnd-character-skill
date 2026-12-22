---
name: create-dnd-character-sheets
description: Create or update Dungeons & Dragons player character sheets using 2014 or 2024 fifth-edition rules, approved rulebooks and DM homebrew. Use to collect character inputs, verify choices, calculate stats, and prepare sheet-ready data or a requested PDF.
---

## Record confirmed base ability scores

During creation, once the character has a name, copy the blank notes and companion once as described under [Running character notes](#running-character-notes). Record base scores directly in that working companion, including a partial set if the player is still assigning them. For an existing published character, use the working copy selected by the [versioning workflow](references/file-management.md#versioning-workflow). From the skill directory run `python3 scripts/calculate_character_data.py "PATH/TO/COMPANION.json" --base-score dexterity 14`, substituting the player's ability and value. Repeat the flag in the same command for a batch. The command performs the edit and calculation together and prints the base scores and changed totals. Use those values to update the affected notes and log, then continue with the next relevant question. Leave unresolved increases and dependent totals pending. During creation, numbered snapshots and export checks start at the first sheet export. Skip creation questions, rule lookups and export steps unrelated to the correction. For a changed grant or an imported final score, follow the [ability history instructions](references/character-data.md#trace-ability-score-increases).

# External skills
- Use the PDF skill when available to fill the character sheet and verify the rendered values. Otherwise, use the available PDF tools to perform the same checks.

## Generate blank character sheets

For blank sheets, use the [bundled generator](scripts/generate_blank_sheets.py). Run `python3 scripts/generate_blank_sheets.py --output-dir OUTPUT_DIRECTORY` from the skill folder using Python with PyMuPDF installed. When the script cannot run, follow the [blank template versions and manual assembly instructions](assets/templates/README.md#template-versions-for-blank-character-sheets). Return the requested files from the generated Classic and Modern Default, Fancy, and Dynamic PDFs and the Word Character Notes and Character Abilities templates.

# Maintain an existing character

For updates, preserve the player’s document and confirmed choices. Distinguish current facts, formatting examples and prior versions. Resolve conflicting annotations with the player before advancing. Keep live trackers and trace each confirmed grant once before recalculating. Follow [document and tracker checks](references/sheet-export.md#editable-trackers) for custom sheets and existing Word notes. Keep these maintenance decisions out of new-character dialogue.

# Guide character creation

Start with what the player says about their character. Acknowledge the choices they made and ask the next question in plain language. For “Make me a level 5 ranger,” record ranger and level 5, then ask what kind of ranger they want to play. Offer a couple of eligible options and explain how they'd feel at the table. Invite the player to choose one or describe something else.

Use 2024 fifth-edition rules when neither the player nor the campaign specifies an edition. Briefly state the assumption and move to the next useful character question. Preserve the recorded edition when updating an existing character. Ask which edition applies if sources conflict, and recheck affected choices and derived values if the edition changes.

Record a character choice only when the player supplies it, clearly accepts it, or delegates that specific decision. If they say “I want to help the party stay alive,” use that goal to recommend options and ask what appeals to them. If they say “Healing Word sounds good” in response to that spell being offered, record their choice and continue. “Pick my spells” authorizes spell choices only. Keep unaccepted suggestions out of character notes and final exports. Silence, skipped questions, and plausible guesses leave choices open.

Match the pace and detail to the player. If they start with a story, ask what they want to bring into play before turning it into mechanics. Group related questions when they fit naturally together and keep the next choice easy to answer. Ask a prerequisite question first when its answer determines the available choices. Apply the rules edition and account for known campaign constraints before edition-dependent recommendations. Open Stage 2 with any eligible subclass choice, allowing follow-up prompts before dependent features or spells, then work from the highest available spell level. Let the player skip optional details and recap the choices they’ve made at natural checkpoints. Calculate rules-derived values from confirmed inputs and reopen affected choices if the player changes a prerequisite.

## References

For 2024 builds, use the **2024 *Player’s Handbook*** as the default source for character options without asking the player to confirm it. Use the matching public Basic Rules and SRD as free references. Apply any explicit campaign source restrictions.

Use the 2024 *Dungeon Master’s Guide* for campaign-granted magic items and the 2025 *Monster Manual* for creature stat blocks when a character feature calls for them. Apply the campaign’s rules for which items and creatures are eligible.

Ask permission before using third-party rulebooks unless approval is already recorded. Follow [rule lookup](references/rule-lookup.md#third-party-options) for unfamiliar entries. Use supplements such as *Tasha’s Cauldron of Everything*, *Xanathar’s Guide to Everything*, and setting books when the campaign allows them. Carry forward established source approvals. Follow the [rule lookup guide](references/rule-lookup.md) for official links, legacy options, and how to verify a named expansion.

## Spell text comes from a source, never from memory

Never write a spell's text, level, school, casting time, range, components or duration from memory, and never paraphrase it. Get every spell from the D&D 5e API with `python3 scripts/dnd_api.py spell "Name" "Other Name"` (add `--json` for structured fields). It uses the 2024 rules by default. For a 2014 character, put `--edition 2014` before the command; never mix editions on one character. It prints each entry in the Character Notes format, `Spell level:`, `Source:`, the header line with the casting time already mapped to the allowed list, any trigger on a `Trigger:` line, then the text. Copy that output unchanged. Put character-specific notes, such as an Eldritch Invocation's effect or free castings, on separate lines after the spell text. Use `python3 scripts/dnd_api.py class-spells CLASS --level N` to list the spells a class can choose, and `list` or `get` for species, classes, subclasses, backgrounds, feats, skills and alignments. In standalone projects, add `--cache input/rules/dnd5eapi` so lookups are saved.

The `Source:` line names the edition the text came from. There is no automatic fallback between editions, because the 2014 and 2024 texts differ. A spell missing from the character's edition is handled like any other missing spell below, never filled with the other edition's text. With `--edition 2014`, the API leaves out Reaction triggers. The script then prints `TRIGGER MISSING` and leaves out the `Trigger:` line, so the sheet scripts reject the spell until you copy the trigger from the original source (SRD 5.1 or the 2014 Player's Handbook).

The 2024 API serves only the 2024 System Reference Document (SRD 5.2.1), and the 2014 API only SRD 5.1. Options printed only in the Player's Handbook or a supplement, such as Toll the Dead, Xanathar's Guide spells, the Archfey patron or the Charlatan background, are not in it, and the script reports `NOT IN API`. If a spell is not in the API, or API calls are blocked (`API UNREACHABLE`), a web search is acceptable, but the spell text must be copied from the original source: the publisher's page for the book that prints it (for example the [2024 Basic Rules spell descriptions](https://www.dndbeyond.com/sources/dnd/br-2024/spell-descriptions) or the D&D Beyond page of the Player's Handbook or supplement), or the official SRD. Never use your memory, a paraphrase, a search-result summary or a fan wiki as the text. Map the source's casting time onto the allowed list yourself and put any trigger on a `Trigger:` line. If no original source is reachable, mark the spell's text as pending, tell the player which spells are missing and ask for the text or a source, and carry on with the rest of the character.

## Explicitly delegated builds

Use the quick-build workflow only when the player explicitly delegates the whole build, for example, “Choose everything and generate a complete sheet.” Honor any supplied choices and campaign constraints, verify the build, and summarize the decisions you made. A request to create a character or export a sheet leaves unspecified choices open. When the player supplies a complete character or asks to render an existing one, follow the requested export workflow directly.

# Choose the workflow

Use the file management and [versioning workflow](references/file-management.md#versioning-workflow) below in every environment: a local project in Claude Code or Codex, a new empty folder, Claude chat, or ChatGPT. In chat, the session’s writable output root is the project root: keep `input/` and `output/` there with the same subdirectories. The [chat workflow](references/chat-workflow.md) only adds how to receive attachments and offer downloads; it never replaces these rules. Apply the same character and export validation everywhere.

## Project file management (every environment)

During fresh creation before the first export, update the running notes and companion in place. Check the fields affected by each answer. Starting with the first export, follow the [versioning workflow](references/file-management.md#versioning-workflow) for generated revisions.

1. Before editing, reload the character’s inputs, current unnumbered outputs, and newest matching numbered drafts. Use the current copy as the editing baseline so direct player edits carry forward. Treat input files as read-only.
2. For each generated revision, save a verified numbered snapshot in `output/draft/character_sheets/` for sheets or `output/draft/character_notes/` for notes and abilities and keep earlier snapshots. Ask the user to approve the specific draft before replacing an existing unnumbered current copy. Publish first-time outputs directly unless the user asks for drafts only.
3. After each change, reopen the saved files and check every current file for that character against the confirmed changes and the other current files. Reopen PDFs and verify their visible values.

# Follow-up question templates

Use these stages in order as they become relevant. Skip questions already answered, delegated, resolved by a documented default, or inapplicable. Adapt prompts to the player and ask them conversationally. The stages are internal. Never name a stage (such as "Stage 2") or say which stage you are in when talking to the player, especially when editing an existing character; just ask the question.

1. [Concept and campaign rules](assets/templates/question_template.md#stage-1-concept-and-campaign-rules)
2. [Spells and character abilities](assets/templates/question_template.md#stage-2-spells-and-character-abilities)
3. [Backstory](assets/templates/question_template.md#stage-3-backstory)
4. [Starting equipment and sheet format](assets/templates/question_template.md#stage-4-starting-equipment-and-sheet-format)
5. [Review the first draft](assets/templates/question_template.md#stage-5-review-the-first-draft), after the player has seen the [first draft](references/sheet-export.md#first-draft)

After each answer, check the running notes for internal consistency before asking the next question: recalculate the values that answer affects, and flag contradictions, such as a Weapon Mastery for a weapon the character doesn't own, a skill granted twice, or gear the character can't afford. Leave the check for empty sheet fields until the player has seen the first draft.

When a feature lets the character cast a leveled spell for free a set number of times per rest (for example a species or feat spell), record it in the notes as a free casting and show each use as a spell slot of that spell's level on the sheet, so a character with no class slots doesn't show an empty or "no slots" tracker.

Take the number of prepared spells (or spells known, for 2014) and cantrips from the class table at the character's level with `python3 scripts/dnd_api.py class-level CLASS LEVEL`, never from memory, and record it as `prepared_limit` in the JSON. A prepared caster, a Wizard included, chooses that many spells; ask which ones as for any other spell choice. Spells a feature keeps always prepared, such as a Magic Initiate spell, a subclass's always-prepared list or Paladin's Smite, are prepared too but do not count against the limit; list them in both `prepared` and `always_prepared`. A Wizard's spellbook holds more spells than the limit: the rest are unprepared.

Keep prepared and unprepared spells apart, as the [character notes rules](references/character-notes.md#spells) require: the notes' `## Spells` section has the groups `### Cantrips`, `### Prepared Spells` and `### Unprepared Spells`, leveled spells under a `#### Level N` heading, each spell a `#####` entry with a `Granted by:` line naming the class, subclass, species, background or feat that gives it, and the JSON has matching `cantrips`, `prepared` and `unprepared` lists. The scripts reject notes where the groups and the JSON disagree, or where the counted prepared spells exceed `prepared_limit`. The sheets use the groups this way:

- **Modern base page** (Default Modern and the base of every Modern layout) and **Fancy appendix**: cantrips and prepared spells only. Unprepared spells are left off.
- **Classic base page**: every spell, with the prepared circle filled for prepared spells only.
- **Player-facing text** Before rendering any draft, turn working notes into concise instructions the player can use at the table. Name the weapon, spell or feature and state when it applies and what it does. Keep exact numbers, limits, conditions and sourced rules text. Leave internal row codes, drafting instructions and validation commentary out of the sheet.
- **Table overflow** Prefer 8 pt or larger for player text. Never shrink below 6 pt. If any individual field in any table does not fit, keep a readable cue in the cell. In PDFs, use the weapon or spell name to connect it to its full effect. Put the extra information intact in a labeled freeform section immediately below that table, with a separate body paragraph identifying the row and column. For fixed PDFs use the available notes area or a linked continuation page. Keep spell notes concise even when the column is wide.
- **Word exports** use [Appendix Template Extended v2](assets/templates/Appendix%20Template%20Extended%20v2.docx) for new Character Abilities documents unless a player template applies. Follow the [spell table instructions](assets/templates/README.md#appendix-template-extended-v2docx). You may omit the Unprepared Spells heading and table when the character has no unprepared spells. Keep the corresponding Markdown group and JSON list for validation.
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

From the moment the character has a name, keep one running Markdown file, `$CHARACTER_NAME Character Notes.md`, in `output/` under the project root (in chat, the session’s writable output root). Update it in place after each answer. It is the source of truth for character selections during creation.

- Copy the blank [character notes template](assets/templates/Character%20Notes%20Template.md) and fill it by the [character notes rules](references/character-notes.md). The notes follow the field order of the Word Extended template: Traits & Other Fields, the Character Summary (class, race, background, Hit Die and the ability score arithmetic), Attacks & Equipment, then the Character Abilities sections (Racial Features, Background Features, Class Features, Spells, Feats & Magic Items), Full Backstory, Sources and Questions and Answers. Every base-sheet field (scores, combat values, proficiencies, weapons, equipment, sheet details) is owned by the JSON companion, whose keys the rules also fix. Where the notes repeat a JSON value (Traits & Other Fields, the Character Summary, Attacks & Equipment), the JSON is the source of truth: a disagreement means the notes are stale, never that the JSON should be changed to match them. Start a character by copying the blank notes template and the blank [JSON companion](assets/templates/Character%20Notes%20Template.json) into the notes folder (the JSON goes in its `.json` subfolder). Never add, rename or drop a section or JSON key. Record the confirmed inputs for calculations and mark open choices `Pending` (null in the JSON).
- After recording each answer and before asking the next question, run the [JSON calculation step](references/character-data.md#calculate-after-each-answer). Run it once after recording a batch of answers or delegated decisions. Read the resulting totals from the companion for the next question or export.
- Record each confirmed ability score increase with its named grant and reference in the [ability score history](references/character-data.md#trace-ability-score-increases). Mirror it in the notes' Character Summary (`Final Ability Scores`) and its Ability Score Calculation (`Base Ability Scores`, `Class Bonuses`, `Ancestry Bonuses` and `Background Bonuses` with where each comes from) and check that they add up to the JSON scores. No sheet prints the summary except a closing `Ability score increases: ...` line (class and background bonuses with sources) in the appendix Background box. Never drop this provenance. When a player asks how a score was reached, give the verified base score and increases with their sources. For an imported sheet with final scores only, [preserve those scores](references/character-data.md#imported-final-ability-scores) and calculate from them.
- Under **Questions and Answers**, keep a short summary for each stage, not a chat transcript. Use one bullet per item: `**Question**` with the question in one line, `**Player**` with the player's answer, `**Recorded**` with what changed in the notes, and `**Default**` for anything filled in without an answer. Include explicit skips. Keep one running log rather than one file per stage.
- After the single calculation for the answer or batch, update **every** notes section it affects, not only **Questions and Answers**: Traits & Other Fields, the Character Summary, Attacks & Equipment, Racial Features, Background Features, Class Features, Spells (including which group each spell is in), Feats & Magic Items, Full Backstory and Sources. A changed ability score, for example, changes the JSON scores, and the calculation step updates the modifiers, saves, skills, combat values and spell DC. The export reads base-sheet values from the JSON, appendix text from its notes section, and never anything from the log.
- Never invent, reconstruct, or paraphrase a player answer. A `**Player**` line quotes only words the player actually wrote, and names the source when they came from somewhere other than this conversation, such as an uploaded answers file. When the player didn't answer, say so, and record any value you chose as a `**Default**` awaiting the player's confirmation. Never present your own choices, imported values, or test data as the player's words.
- Keep prose short while creating the character: one-line feature summaries, and for each spell its heading, `Spell level:`, `Source:`, the metadata line, and one sentence. Full spell and ability text is only needed for a layout with an appendix and is added once the chosen format needs it (see [first draft](references/sheet-export.md#first-draft)).

Before generating any sheet, draft or final, bring the whole notes file up to date. The notes are never checked by code, because they may be written by a model or come from another source; for notes the skill writes, follow the template, and for notes from elsewhere, read what they hold and take every sheet value from the JSON.

Start numbered snapshots in `output/draft/` with the first exported sheet, following the versioning workflow.

## Export a sheet

At the first draft or when the player requests an export, follow the [sheet export workflow](references/sheet-export.md) for template selection, output files, and verification.
