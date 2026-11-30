# D&D Character Sheet Skill

Use [Create D&D Character Sheets](.agents/skills/create-dnd-character-sheets/SKILL.md) to create or update character sheets for the 2014 or 2024 fifth-edition ruleset.

## Install in Codex

### Use the complete project

Clone the repository to get both bundled skills, the templates, and the input and output folders.

```sh
git clone https://github.com/DanielLevenstein/dnd-character-skill.git
cd dnd-character-skill
```

Open the checkout as a project in Codex, or start Codex from that directory. If you download the repository ZIP instead, extract it and open the folder containing `.agents/`. Codex discovers the skills in `.agents/skills/` automatically.

### Install in an existing project

Clone the repository separately. Copy the entire `.agents/skills/create-dnd-character-sheets/` directory from the checkout into `.agents/skills/` in your existing project. Copy the sibling `pdf/` directory there too if you want the bundled PDF helper and your project does not already have one. To make the skills available across your projects, copy them to `~/.agents/skills/` instead.

Start a new Codex session in the project where you want to keep your character files.

### Create or update a character

Invoke the skill by name in Codex. For example:

```text
$create-dnd-character-sheets Help me create a level 1 fighter using the 2024 rules.
```

## Template Files
This skill includes template files for dnd 5e 2024 and 2014 character sheets along with a docx Character Notes and Appendix file.

When generating characters, ask for the extended character sheet if you want the Character Abilities included at the bottom of your character sheet.

To use a custom PDF appendix layout, put the file in `input/rules/templates/` and name it in your export request. The PDF can be static. The export uses the editable Word appendix for content and headings.

### Included Templates
- `Appendix Template.docx`: Editable template for extended character sheet appendix
- `Appendix Template.pdf`: PDF version of extended template for formatting purposes.
- `Appendix Template Fancy.pdf`: Optional static appendix with Race and Class columns. Request Fancy to use it. See the [Fancy template instructions](.agents/skills/create-dnd-character-sheets/assets/templates/README.md).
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

The standard extended export uses `Appendix Template.pdf` when available and saves as `Character Sheet - Extended.pdf` with the character name as a prefix. 
Request the Fancy layout to export `Character Sheet - Fancy.pdf`. Edit the Character Abilities Word document to change the appendix content or headings for either PDF. 

Numbered PDF drafts use the version of the Character Abilities document they include. See the [extended character sheet workflow](.agents/skills/create-dnd-character-sheets/references/extended-character-sheet.md) for export and verification details.

See [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills) for details.

## Build the ChatGPT plugin

From the repository root, run:

```sh
python3 scripts/build_plugin.py
```

This creates `dist/dnd-character-builder.zip` for the OpenAI Platform plugin upload. It includes the manifest, the character sheet skill, and its templates and references. The plugin uses chat attachments and returns download links. Players can start with “Help me make a level 3 ranger” or attach a sheet and ask to level up.

Before public submission, confirm redistribution permission for the bundled templates. Test the package in a fresh ChatGPT conversation by creating a character, downloading the base and Fancy PDFs, and attaching the current sheet in a new conversation to revise it.

Generated Word and PDF character sheets use Cambria by default. Ask for a different font to override it. In chat, ask for the Character Abilities Word document when you want to edit the appendix source manually.
