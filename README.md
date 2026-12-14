# D&D Character Sheet Skill

Use [Create D&D Character Sheets](.agents/skills/create-dnd-character-sheets/SKILL.md) to create or update character sheets for the 2014 or 2024 fifth-edition ruleset.

## Included Character Sheet Templates

This skill includes template files for dnd 5e 2024 and 2014 character sheets along with a docx Character Notes and Appendix file.

To use a custom PDF appendix layout, put the file in `input/rules/templates/` and name it in your export request. The PDF can be static. The export uses the editable Word appendix for content and headings.

### Blank template downloads

Download and fill these templates directly.

- **Classic Sheets:** PDF templates based on the default D&D character sheets.
  - [Classic Default Sheet](dist/templates/Classic-Default-Sheet.pdf)
  - [Modern Default Sheet](dist/templates/Modern-Default-Sheet.pdf)
- **Fancy appendix:** abilities, detailed spells when applicable, and a full backstory when supplied.
  - [Classic Fancy Sheet](dist/templates/Classic-Fancy-Sheet.pdf)
  - [Modern Fancy Sheet](dist/templates/Modern-Fancy-Sheet.pdf)
- **Dynamic appendix:** full spell descriptions, backstory, and editable slot trackers when applicable.
  - [Classic Dynamic Sheet](dist/templates/Classic-Dynamic-Sheet.pdf)
  - [Modern Dynamic Sheet](dist/templates/Modern-Dynamic-Sheet.pdf)
- **Word character sheet & appendix:** an editable character sheet in DOCX format that works on its own or as a character sheet appendix.
  - [Extended Character Notes](dist/templates/Extended-Character-Notes.docx)

Fancy Template Preview:
![Fancy Template](docs/screenshots/fancy_dist.png)

### Skill-Generated Character Sheets

The model can use any of the above character templates along with the following additional formats.


| Layout             | Description                                                    |
| ------------------ | -------------------------------------------------------------- |
| **Fancy Layout**   | Static field placement; extra spells reuse the last spell page |
| **Dynamic Layout** | A separate field per spell, with condensed spacing             |
| **Extended PDF**   | Fillable base with a model-filled editable appendix            |
| **Custom Word**    | Editable abilities appendix for your own layout changes        |
| **Custom PDF**     | A third-party PDF sheet, filled in by the skill                |

The Dynamic blank download gives each spell level its own page; the model's version places each level right after the previous one.

Dynamic Template Preview:
![Dynamic Template](docs/screenshots/dynamic_model_output2.png)

For a third-party layout, upload a PDF character sheet and request **Custom PDF**. The completed sheet is delivered as a PDF when possible.

For Custom word templates you can either upload an example character sheet from a previous campaign or edit the generated character doc.

## Install in Claude

### Claude chat

1. Download [create-dnd-character-sheets.zip](dist/create-dnd-character-sheets.zip?raw=true).
2. In Claude, open **Plugins → Add → Upload plugin** and upload the ZIP as-is. The upload screen accepts skill ZIPs. If your sidebar still shows **Customize**, use **Customize → Skills → + → Create skill → Upload a skill**. Make sure the skill is enabled and that code execution and file creation are available.
3. Start a new chat and try “Use Create D&D Character Sheets to help me create a level 1 fighter using the 2024 rules.” Once your choices are ready, ask for a fillable PDF or editable Word notes. Attach your latest exports when revising a character in a new chat.

To generate just the blank downloads from an installed skill, run `python3 scripts/generate_blank_sheets.py --output-dir PATH` from the skill folder with PyMuPDF installed.

To rebuild the upload ZIP and all seven blank templates from this checkout, install the dependencies with `python3 -m pip install -r requirements.txt`, then run `python3 release_skill.py`. The ZIP goes in `dist/` and the templates go in `dist/templates/`.

### Claude Code

From the directory where you want to keep your character files, run:

```sh
npx skills add DanielLevenstein/dnd-character-skill --skill create-dnd-character-sheets -a claude-code
```

Start Claude Code in that directory and try:

```text
/create-dnd-character-sheets Help me create a level 1 fighter using the 2024 rules.
```

The skill keeps your files in `input/` and its own in `output/`, both in the folder you start it from (it creates them if they're missing). See [Project inputs and outputs](#project-inputs-and-outputs).

## Install in Codex

### Install with `npx skills add`

From the folder you want to use for your character files, run:

```sh
npx skills add DanielLevenstein/dnd-character-skill --skill create-dnd-character-sheets -a codex
```

Open that folder in a new Codex session. The skill includes its templates and references. It creates `input/` and `output/` in that folder on first use, even when the folder started empty. See [Project inputs and outputs](#project-inputs-and-outputs).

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

The same rules apply in Claude Code, Codex, Claude chat and ChatGPT. Paths are relative to the folder the skill runs in (in Claude chat, the session's output folder).

- **Your files are never changed.** Every file you give the skill (a sheet, a photo of a sheet, a Word file, notes, rules) is first copied exactly as it is into `input/uploads/`. You can also put character notes in `input/character_notes/` and campaign rules in `input/rules/`. The skill verifies the copy before reading it and keeps the stored original unchanged. Different uploads with the same filename get separate copies.
- **Every draft gets a new number in `output/draft/`.** Notes go in `output/draft/character_notes/` (`<name> Character Notes_3.md`, with its JSON in `.json/`), sheets in `output/draft/character_sheets/` (`<name> Character Sheet - Default Classic_2.pdf`), and templates built from your files in `output/draft/templates/`. The highest number is the current draft. Earlier numbers are never overwritten, so you can always go back.
- **Word files come from a template.** Every Word file is a filled copy of a template: one built from a Word document you supply, so it keeps your headings, tables, layout and wording, or else the bundled [Extended Character Notes](dist/templates/Extended-Character-Notes.docx) template.
- **Updating an existing character** starts by reading everything you supply, including handwritten changes on a photo of your sheet. The skill keeps the choices you already made, asks about anything unclear, and only offers options for genuinely new choices. Before saving, it shows a change summary with the source of every changed value.
- **Nothing is published without your approval.** The skill uploads a file to Google Drive or anywhere else only after you approve that exact version, and adds it next to your existing files instead of replacing them.

After you approve a draft, the skill copies it directly into `output/` using your naming convention. For example, approving `Bo Character Sheet_3.pdf` can update `output/Bo - Campaign.pdf`. Draft 4 stays separate until you approve it. You can edit the accepted copy and carry your changes into the next draft.

After choosing a PDF layout, the skill saves a separate field JSON with mapped values and any sheet-sized summaries. The first PDF draft keeps unsupported fields blank and comes with an offer to help fill relevant gaps.

Player and DM questions appear in chat. The skill tracks open questions in a numbered `<character name> Character Feedback_N.md` file in `output/draft/character_notes/`. Ask for a Word copy if you want a downloadable document.

Open the latest `output/draft/character_notes/<character name> Character Abilities_N.docx` to review your abilities. Edit your accepted copy in `output/`. To revise an existing appendix using your notes, ask for the specific changes you want, for example “Update the feats in my current Character Abilities document using the latest notes and keep the other sections as written.” Ask to rebuild from the raw notes when you want a fresh draft.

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

For direct base filling, start from the blank [character notes template](.agents/skills/create-dnd-character-sheets/assets/templates/Character%20Notes%20Template.md) (the field order of the Word Extended template) and follow the [character notes rules](.agents/skills/create-dnd-character-sheets/references/character-notes.md), which also fix the [JSON companion](.agents/skills/create-dnd-character-sheets/assets/templates/Character%20Notes%20Template.json) keys. Save the companion under the notes folder's `.json` subfolder with the same filename stem. The notes themselves are never checked by code. Run `python3 .agents/skills/create-dnd-character-sheets/scripts/fill_base_sheet.py --help` for export options.
