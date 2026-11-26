# D&D Character Sheet Skill

Use [Create D&D Character Sheets](.agents/skills/create-dnd-character-sheets/SKILL.md) to create or update character sheets for the 2014 or 2024 fifth-edition ruleset.

## Use in Codex

1. Clone or download this repository, keeping the hidden `.agents/` directory.
2. Open the `dnd-character-skill` checkout as your project in Codex, or start Codex from that directory. Codex discovers the bundled skill in `.agents/skills/` automatically.
3. Invoke `$create-dnd-character-sheets` in your prompt and tell Codex what character to create or update.


## Template Files
This skill includes template files for dnd 5e 2024 and 2014 character sheets along with a docx Character Notes and Appendix file.

When generating characters, ask for the extended character sheet if you want the Character Abilities included at the bottom of your character sheet.

To use a custom PDF appendix layout, put the file in `input/rules/templates/` and name it in your export request. The PDF can be static. The export uses the editable Word appendix for content and headings.

### Included Templates
- `Appendix Template.docx`: Editable template for extended character sheet appendix
- `Appendix Template.pdf`: PDF version of extended template for formatting purposes.
- `Appendix Template Fancy.pdf`: Optional appendix layout with a running character name. See the [Fancy template instructions](.agents/skills/create-dnd-character-sheets/assets/templates/README.md#appendix-template-fancypdf).
- `Character Notes Template.docx`: Editable template for word or Google Docs version of a character sheet.
- `dnd-5e-2014-character-sheet-fillable.pdf`: Default 2014 character sheet.
- `dnd-5e-2024-character-sheet-fillable.pdf`: Default 2024 character sheet.

2014 and 2024 character templates can be used independently depending on player preference.

## Included Skills

This package includes a copy of the anthropic PDF editing skill to ensure output files don't get corrupted.
Formatting differences may occur between the PDF and Word versions of the same files, but the file text should be the same.  

If importing a full rulebook, I would recommend a document indexing skill as well.
```aiignore
brew install sqlite
npm install @tobilu/qmd
npx skills add tobi/qmd --skill qmd -a codex
```

## Project inputs and outputs

The paths below are relative to whichever project you opened in Codex.

Put any existing character notes in `input/character_notes/`. The unnumbered files in `output/character_notes/` are the current copies. You can edit them directly. The next generated update carries those edits forward, saves a numbered snapshot in `output/character_notes/drafts/`, and replaces the current copy. After each update, Codex checks the current sheet, notes, and other available character files for consistency.

The standard extended export uses `Appendix Template.pdf` when available and saves as `Character Sheet - Extended.pdf` with the character name as a prefix. Request the Fancy layout to export `Character Sheet - Fancy.pdf`. Edit the Character Abilities Word document to change the appendix content or headings for either PDF. Numbered PDF drafts use the version of the Character Abilities document they include. See the [extended character sheet workflow](.agents/skills/create-dnd-character-sheets/references/extended-character-sheet.md) for export and verification details.

See [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills) for details.



## Local appendix export tests

Run Ollama from the desktop app or start `ollama serve` in a separate terminal. From the skill checkout, run:

```sh
ollama pull gemma3:4b
../.venv/bin/python -m unittest discover -s tests -p test_appendix_export.py -v
```

Use any Python environment with PyMuPDF installed. The tests use Codex to apply the project skill and route model calls to local Ollama. They look for the Codex CLI on PATH and then in the macOS ChatGPT app. Set `CODEX_BIN` to override that search or `DND_CHAT_MODEL` to select another installed Ollama model. Run from a regular terminal so Ollama can open its loopback port and Codex can initialize its local state.
