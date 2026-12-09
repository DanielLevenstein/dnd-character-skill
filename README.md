# D&D Character Sheet Skill

Use [Create D&D Character Sheets](.agents/skills/create-dnd-character-sheets/SKILL.md) to create or update character sheets for the 2014 or 2024 fifth-edition ruleset.

## Included Character Sheet Templates
This skill includes template files for dnd 5e 2024 and 2014 character sheets along with a docx Character Notes and Appendix file.

To use a custom PDF appendix layout, put the file in `input/rules/templates/` and name it in your export request. The PDF can be static. The export uses the editable Word appendix for content and headings.


### Blank template downloads

Download and fill these templates directly.

| Download | Template |
| --- | --- |
| [Classic PDF](dist/templates/Classic-Fillable.pdf) | 2014 fillable base sheet |
| [Modern PDF](dist/templates/Modern-Fillable.pdf) | 2024 fillable base sheet |
| [Fancy PDF](dist/templates/Fancy-Fillable.pdf) | Modern sheet with a fillable Fancy appendix |
| [Word](dist/templates/Character-Notes-Template.docx?raw=true) | Editable Character Notes template |

Template Preview:
![Extended Template](docs/screenshots/detailed_spells.png)

### Skill-Generated Character Sheets

The skill defaults to 2024 rules and the Modern layout when those choices are unspecified. You can choose a rules edition and layout independently.

Choose an option when you want the skill to generate files filled in for your character.

Classic uses the 2014 sheet design and Modern uses the 2024 sheet design. Either can be used with your character’s confirmed rules edition.

| Layout                 | Downloads                            | Description                                                                                                                                                       |
|------------------------|--------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Default Classic**    | Classic Character Sheet (PDF)        | A fillable sheet using the official 2014 design.                                                                                                                  |
| **Default Modern**     | Modern Character Sheet (PDF)         | A fillable sheet using the official 2024 design.                                                                                                                  |
| **Extended Word**      | Character Notes (Word)               | Editable character sheet in Word format which can be used instead of the traditional PDF files.                                                                   |
| **Extended PDF**       | Extended Character Sheet (PDF)       | Fillable base with an editable appendix filled from model-assisted field generation.                                                                 |
| **Fancy Classic**      | Fancy Classic Character Sheet (PDF)  | The Classic base sheet with an editable appendix for abilities, detailed spells when applicable, and full backstory when supplied.                                         |
| **Fancy Modern**       | Fancy Modern Character Sheet (PDF)   | The Modern base sheet with an editable appendix for detailed spells and full backstory when applicable. The abilities page appears when the base sheet needs more space for those details. |
| **Dynamic PDF** | Dynamic Character Sheet (PDF) | Fillable Classic or Modern base, styled editable appendix with full spell descriptions, backstory, and editable slot trackers when applicable.                                                                                                    |
| **Custom Word**        | Character Abilities (Word)           | Editable abilities appendix which can used to make your own layout changes.                                                                                       |
| **Custom PDF**         | Completed character sheet (PDF)      | Upload a third-party PDF character sheet for the skill to populate.                                                                                               |

Classic exports include background and spellcasting pages when the character has applicable content or the player requests them. The blank Classic download includes all pages.

For a third-party layout, upload a PDF character sheet and request **Custom PDF**. The completed sheet is delivered as a PDF when possible.
For Custom word templates you can either upload an example character sheet from a previous campaign or edit the generated character doc.

## Install in Claude

### Claude chat

1. Download [create-dnd-character-sheets.zip](dist/create-dnd-character-sheets.zip?raw=true).
2. In Claude, open **Plugins → Add → Upload plugin** and upload the ZIP as-is. The upload screen accepts skill ZIPs. If your sidebar still shows **Customize**, use **Customize → Skills → + → Create skill → Upload a skill**. Make sure the skill is enabled and that code execution and file creation are available.
3. Start a new chat and try “Use Create D&D Character Sheets to help me create a level 1 fighter using the 2024 rules.” Once your choices are ready, ask for a fillable PDF or editable Word notes. Attach your latest exports when revising a character in a new chat.

To rebuild the upload ZIP and all four blank templates from this checkout, install the dependencies with `python3 -m pip install -r requirements.txt`, then run `python3 release_skill.py`. The ZIP goes in `dist/` and the templates go in `dist/templates/`.

### Claude Code

From the directory where you want to keep your character files, run:

```sh
npx skills add DanielLevenstein/dnd-character-skill --skill create-dnd-character-sheets -a claude-code
```

Start Claude Code in that directory and try:

```text
/create-dnd-character-sheets Help me create a level 1 fighter using the 2024 rules.
```

Use `input/` for campaign rules and existing character files. Character sheet PDFs go under `output/character_sheets/`. Editable notes and abilities go under `output/character_notes/`.

## Install in Codex

### Install with `npx skills add`

From the folder you want to use for your character files, run:

```sh
npx skills add DanielLevenstein/dnd-character-skill --skill create-dnd-character-sheets -a codex
```

Open that folder in a new Codex session. The skill includes its templates and references. Add local inputs under `input/` as needed and find PDFs under `output/character_sheets/` and notes under `output/character_notes/`. Codex can work with these files even when the project started as an empty folder.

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

Put any existing character notes in `input/character_notes/`. Unnumbered files in `output/character_notes/` and `output/character_sheets/` are the current copies.

The Character Notes Markdown records the selected layout, file type, and base design under **Character Sheet Format** so future exports can reuse that choice.

After choosing a PDF layout, the skill saves a separate field JSON with mapped values and any sheet-sized summaries. The first PDF draft keeps unsupported fields blank and comes with an offer to help fill relevant gaps.



You can edit them directly. The next generated update carries those edits forward, saves a numbered snapshot in the corresponding `drafts/` directory, and presents it for review before replacing an existing current copy.
First-time outputs can be published directly. After publishing, Codex checks the current sheet, notes, and other available character files for consistency.

Player and DM questions appear in chat. The skill tracks open questions in an internal `<character name> Character Feedback.md` file in the standalone character notes directory or the plugin session’s writable location. Ask for a Word copy if you want a downloadable document.

Open `output/character_notes/<character name> Character Abilities.docx` to read or edit your abilities directly. 
To revise an existing appendix using your notes, ask for the specific changes you want. 

For example, “Update the feats in my current Character Abilities document using the latest notes and keep the other sections as written.” 
Ask to rebuild from the raw notes when you want a fresh draft and review it before approving replacement.

Numbered PDF drafts use the version of the Character Abilities document they include. See the [extended character sheet workflow](.agents/skills/create-dnd-character-sheets/references/extended-character-sheet.md) for export and verification details.

See [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills) for details.


## PDF template regression tests

From the repository root, run:

```sh
python3 -m pip install -r requirements.txt
tests/run_unit_tests.sh -v
```

`tests/run_unit_tests.sh` runs `python3 -m unittest discover -s tests` with the project's virtual environment when it finds one (`.venv1` or `.venv`); set `PYTHON` to use another interpreter.

The tests fill and reopen both base layouts, rebuild and check the Modern Fancy download, verify the two static appendix references can be merged with either fillable base, and compare the PDF templates in the Claude ZIP with their source files. The tests use fixed inputs and require no model or credentials. They test the static references and PDF merge, while live character generation and model-rendered appendix content require a separate run.

### End-to-end model fixture exports

Install Ollama, start its local server, and download the default model:

```sh
ollama pull qwen2.5:7b
tests/run_e2e_tests.sh
```

`tests/run_e2e_tests.sh` checks that Ollama is reachable (set `OLLAMA_URL` to change it), runs `tests/e2e_fixture_v1.py` with any options you pass, then runs `tests/e2e_fixture_questions.py` on the v0 fixtures. It exits non-zero if either fails.

The runner uses `qwen2.5:7b` through the Ollama API on loopback only. It reads the v1 fixtures and accepts `--model`, `--ollama-url` (loopback URLs only), `--num-ctx`, `--timeout`, and repeatable `--fixture` options. Ollama summarizes existing sections for blank summary boxes. Fixtures with confirmed summaries or no source sections skip Ollama. First-draft PDFs are validated and saved under `output/test/character_sheets/v1/`. Both PDF fixture runners print the path to any sheet retained for troubleshooting. Failed exports go into the `failed/` folder under the corresponding version and still count as failures. If appendix rendering fails after the base sheet is filled, the runner retains the base PDF. The logs under `output/test/logs/e2e_fixture_v1/` include model timings and token counts when Ollama provides them. Extended exports include editable appendix fields.

`tests/e2e_fixture_questions.py` generates the Stage 5 field questions for the v0 fixture characters and saves them under `output/test/character_notes/v0/`. It reviews the latest matching sheet in `output/test/character_sheets/v0/`, or a seed-based preview when there is none. Add `--live` to also test the local model's question wording.

For direct base filling, use the [Character Notes Markdown template](.agents/skills/create-dnd-character-sheets/assets/templates/Character%20Notes%20Template.md) with the [JSON companion](.agents/skills/create-dnd-character-sheets/assets/templates/.json/Character%20Notes%20Template.json). Save the companion under the notes folder's `.json` subfolder with the same filename stem. The fixtures use the same structure. Run `python3 .agents/skills/create-dnd-character-sheets/scripts/fill_base_sheet.py --help` for export options.
