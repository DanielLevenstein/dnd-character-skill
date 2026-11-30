# D&D Character Sheet Skill

Use [Create D&D Character Sheets](.agents/skills/create-dnd-character-sheets/SKILL.md) to create or update character sheets for the 2014 or 2024 fifth-edition ruleset.

## Included Character Sheet Templates


### Downloadable Templates
Four base character sheets are included in this project which can be used with or without the model. 
- [2014 Base Character Sheet](input/templates/dnd-5e-2014-character-sheet-fillable.pdf): Default 2014 character sheet.
- [2024 Base Character Sheet](input/templates/dnd-5e-2014-character-sheet-fillable.pdf): Default 2024 character sheet.
- [2014 Fancy Character Sheet](input/templates/DnD-2014-Extended-Character-Editable.pdf): Extended 2014 character sheet with editable appendix
- [2024 Fancy Character Sheet](input/templates/DnD-2024-Extended-Character-Editable.pdf): Extended 2024 character sheet with editable appendix

The model defaults to using the 2024-Fancy character sheet with flexible column breaks for the spell selection. 
## Install in Codex or claude

### Install with `npx skills add`

From the folder you want to use for your character files, run:

```sh
npx skills add DanielLevenstein/dnd-character-skill --skill create-dnd-character-sheets -a codex
```

Open that folder in a new Codex session. The skill includes its templates and references. Add local inputs under `input/` as needed and find generated files under `output/character_notes/`. Codex can work with these files even when the project started as an empty folder.

### Use the complete project

Clone the repository to get the character-sheet skill and the optional bundled PDF helper.

```sh
git clone https://github.com/DanielLevenstein/dnd-character-skill.git
cd dnd-character-skill
```

Open the checkout as a project in Codex, or start Codex from that directory. If you download the repository ZIP instead, extract it and open the folder containing `.agents/`. Codex discovers the skills in `.agents/skills/` automatically.

### Create or update a character

Invoke the skill by name in Codex. For example:

```text
$create-dnd-character-sheets Help me create a level 1 fighter using the 2024 rules.
```

The skill guides you through the choices that shape your character. You can make a choice, ask for a recommendation, or delegate a specific decision with a request like “Pick my starting equipment.” To delegate the whole build, ask it to “Choose everything and generate a complete sheet.”

## Template Files
This skill includes template files for dnd 5e 2024 and 2014 character sheets along with a docx Character Notes and Appendix file.

When generating characters, ask for the extended character sheet if you want the Character Abilities included at the bottom of your character sheet.

To use a custom PDF appendix layout, put the file in `input/rules/templates/` and name it in your export request. The PDF can be static. The export uses the editable Word appendix for content and headings.

### Included Templates
- `Appendix Template.docx`: Editable template for extended character sheet appendix
- `Appendix Template.pdf`: PDF version of extended template for formatting purposes.
- `Appendix-Template-Fancy.v2.pdf`: Default fillable appendix for extended sheets.
- `Appendix-Template-Fancy.v2.Example.pdf` shows how a spell level can continue into the second column.
- `Appendix Template Fancy.pdf`: Legacy static Fancy appendix (v1.2), available on request. See the [Fancy template instructions](.agents/skills/create-dnd-character-sheets/assets/templates/README.md).
- `Character Notes Template.docx`: Editable template for word or Google Docs version of a character sheet.
- `dnd-5e-2014-character-sheet-fillable.pdf`: Default 2014 character sheet.
- `dnd-5e-2024-character-sheet-fillable.pdf`: Default 2024 character sheet.

2014 and 2024 character templates can be used independently depending on player preference.

## Included Skills

This package includes a copy of Anthropic's PDF skill for filling character sheets and checking that the saved values render correctly.
Formatting differences may occur between the PDF and Word versions of the same files, but the file text should be the same.

`qmd` is optional. It can search indexed Markdown copies of campaign rules. The skill verifies relevant passages against the original source and can read source files directly when an index is unavailable.

```sh
brew install sqlite
npm install @tobilu/qmd
npx skills add tobi/qmd --skill qmd -a codex
```

## Project inputs and outputs

The paths below are relative to whichever project you opened in Codex.

Put any existing character notes in `input/character_notes/`. The unnumbered files in `output/character_notes/` are the current copies.

You can edit them directly. The next generated update carries those edits forward, saves a numbered snapshot in `output/character_notes/drafts/`, and presents it for review before replacing an existing current copy. 
First-time outputs can be published directly. After publishing, Codex checks the current sheet, notes, and other available character files for consistency.

Player and DM questions appear in chat. The skill tracks open questions in an internal `<character name> Character Feedback.md` file in the standalone character notes directory or the plugin session’s writable location. Ask for a Word copy if you want a downloadable document.

Open `output/character_notes/<character name> Character Abilities.docx` to read or edit your abilities directly. 
To revise an existing appendix using your notes, ask for the specific changes you want. 

For example, “Update the feats in my current Character Abilities document using the latest notes and keep the other sections as written.” 
Ask to rebuild from the raw notes when you want a fresh draft and review it before approving replacement.

Extended exports use the fillable Fancy v2 appendix by default and save as `<character name> Character Sheet - Fancy.pdf`. Request Standard, legacy Fancy, or a custom layout to choose a different template. Edit the Character Abilities Word document to update the appendix source.

Numbered PDF drafts use the version of the Character Abilities document they include. See the [extended character sheet workflow](.agents/skills/create-dnd-character-sheets/references/extended-character-sheet.md) for export and verification details.

See [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills) for details.

## Build the ChatGPT plugin

The ChatGPT plugin is currently disabled, but the skill can be installed manually using npx skills.

```sh
npx skills add DanielLevenstein/dnd-character-skill --skill create-dnd-character-sheets -a codex
```

## Contributor testing

From the skill repository root, run the export smoke test:

```sh
python3 -m pip install -r requirements.txt
python3 test_character_exports.py
```

The test uses an authenticated Codex CLI. It discovers `codex` on your
PATH or in the macOS ChatGPT app. Set `CODEX_BIN` to the CLI executable
if it lives elsewhere. The test defaults to `gpt-6.2-sol`. Pass
`--model MODEL` to use another model available to your account. From the
parent project root, install the same dependencies with
`python3 -m pip install -r dnd-character-skill/requirements.txt`, then run
`./test-character-exports.sh`. Use the same active environment for both
commands. The launcher checks the PDF and Word imports before starting
Codex and passes that Python executable to the export run.

Each run builds a fictional 2024 fighter and a 2014 cleric in a fresh
directory under `output/test-character-exports/`. It saves the base and
extended Fancy PDFs under the run's `output/character_notes/` and checks
that the extended PDFs retain the rendered base pages and have populated
editable appendix fields. The run directory also contains `codex.log` for
diagnosing failures. These runs explicitly delegate mechanical choices.
In player conversations, open choices stay with the player until they
confirm or delegate them.
