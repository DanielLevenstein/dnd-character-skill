# D&D Character Sheet Skill

Use [Create D&D Character Sheets](.agents/skills/create-dnd-character-sheets/SKILL.md) to create or update character sheets for the 2014 or 2024 fifth-edition ruleset.

## Included Character Sheet Templates

This skill includes template files for dnd 5e 2024 and 2014 character sheets along with a docx Character Notes and Appendix file.

To use a custom PDF appendix layout, upload the template and name it in your export request. The PDF can be static. The export uses the editable Word appendix for content and headings.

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
  - [Extended Character Abilities](dist/templates/Extended-Character-Abilities.docx)
<details>
<summary>🎄 Christmas character sheet preview</summary>

<img src="docs/screenshots/holiday_christmas4.png" alt="Preview of the fillable Christmas character sheet">

</details>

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

To rebuild the upload ZIP and all eight blank templates from this checkout, install the dependencies with `python3 -m pip install -r requirements.txt`, then run `python3 release_skill.py`. The ZIP goes in `dist/` and the templates go in `dist/templates/`.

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

## Project inputs and outputs

The same rules apply in Claude Code, Codex, Claude chat and ChatGPT. Paths are relative to the folder the skill runs in (in Claude chat, the session's output folder).

- **Your uploads stay safe.** Every file you give the skill (a sheet, a photo of a sheet, a Word file, notes, rules) is first copied exactly as it is into `input/uploads/`. For a character sheet, the skill also saves a second copy with the character’s name. Only direct uploads belong in `input/`. Generated notes, sheets and caches stay under `output/`. The skill verifies the copy before reading it and keeps the stored original unchanged. Different uploads with the same filename get separate copies.
- **Each download links to a numbered draft.** The latest copy in `output/character_sheets/drafts/` updates at the same time. A copy of the notes gets the same number as the download. See [How to save and share a sheet](.agents/skills/create-dnd-character-sheets/references/file-versioning.md).
- **Word files come from a template.** Every Word file is a filled copy of a template: one built from a Word document you supply, so it keeps your headings, tables, layout and wording, or else the bundled [Character Notes](dist/templates/Extended-Character-Notes.docx) and [Character Abilities](dist/templates/Extended-Character-Abilities.docx) templates.
- **Updating an existing character** starts by reading everything you supply, including handwritten changes on a photo of your sheet. The skill keeps the choices you already made, asks about anything unclear, and only offers options for genuinely new choices. Before saving, it shows a change summary with the source of every changed value.
- **Nothing is published without your approval.** The skill uploads a file to Google Drive or anywhere else only after you approve that exact version, and adds it next to your existing files instead of replacing them.

**Edit the unnumbered sheet in `output/character_sheets/drafts/`.** The skill reads your edits before each change. It keeps JSON in model memory. The first draft can have blanks if you still have choices to make.

Player and DM questions appear in chat. The skill tracks open questions in a numbered `<character name> Character Feedback_N.md` file in `output/character_notes/drafts/`. Ask for a Word copy if you want a downloadable document.

Open the latest `output/character_notes/drafts/<character name> Character Abilities_N.docx` to review your abilities. Edit your accepted copy in `output/character_notes/`. To revise an existing appendix using your notes, ask for the specific changes you want, for example “Update the feats in my current Character Abilities document using the latest notes and keep the other sections as written.” Ask to rebuild from the raw notes when you want a fresh draft.

Extended PDF drafts use the version of the Character Abilities document they include. See the [extended character sheet workflow](.agents/skills/create-dnd-character-sheets/references/extended-character-sheet.md) for export and verification details.

See [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills) for details.

## Testing the skill

Install dependencies with `python3 -m pip install -r requirements.txt` and run these commands from the repository root. Set `PYTHON` to choose a different interpreter.

| Command | Coverage | Model required |
|---|---|---|
| `./run_unit_tests.sh` | Tests in `tests/unit/`, including calculations, template checks, PDF regressions and scoring logic | No |
| `./run_fixture_population_tests.sh` | Populate and reopen nine full PDFs, two focused PDFs and six Word documents using saved character data | No |
| `./run_fixture_population_tests.sh --live-summary` | Generate a fresh summary from an existing story and check it in a PDF | Local Ollama |
| `./run_release_tests.sh` | Verify a temporary release, test Bob’s PDF revisions, run packaged unit and fixture population tests, and check six preset field reviews | No |
| `./run_performance_tests.sh` | Time four verified PDF exports and write a JSON report | No |
| `./run_performance_tests.sh --updates` | Measure character data processing and score updates | No |
| `./run_performance_tests.sh --codex` | Run four isolated character-update scenarios with the configured Codex account | Codex CLI |
| `./run_performance_tests.sh --qwen creation` | Time and score the four-turn interview | Local Qwen via llama.cpp on CPU |
| `./run_performance_tests.sh --questions creation` | Measure individual turns of the scored conversation | Local Ollama |
| `./run_e2e_tests.sh` | Test uploads, PDF edits and versioning with the scripts from a fresh ZIP | No |
| `./run_e2e_tests.sh --live` | Install a fresh skill ZIP and follow Bob’s download, edits and restart | Codex CLI with local Ollama |
| `./run_live_model_tests.sh` | Four-turn creation, Saint Nicolas inference and context probe | Qwen 2.5 7B via llama.cpp, or local Ollama |
| `python3 tests/skill_probe.py --chat` | Manual interview | Local llama.cpp |

Use `./run_unit_tests.sh -v` to list individual results or `-k LiveRunnerTests` to check the scorer with simulated replies. The unit runner blocks Python socket connections and direct Codex, Ollama and llama.cpp launches in the test process.

### Test file revisions offline

Run `./run_e2e_tests.sh` to build a fresh ZIP and run its scripts in an empty player folder. The test supplies Bob’s choices and writes his notes. The packaged scripts back up the upload, fill the Modern PDF, save drafts and publish each reviewed sheet.

The test edits HP in the latest PDF and gold in the notes while a draft is waiting for review. It checks that the old draft cannot overwrite those edits. It then reads the files again to add a rope and later a lantern. It checks the PDF fields, matching notes, upload backups and earlier drafts after each publication. The offline release suite runs this case too.

### Test live chat and download links

Run `./run_e2e_tests.sh --live` with Codex CLI and a running local Ollama server. The default model is `qwen2.5:7b`. It must already be installed and support tools. The runner creates a temporary model tag with a 32,768-token context and removes the tag when the session ends. It uses a fresh Codex home and a temporary player project. It does not need a paid account.

The live runner builds and checks a ZIP, installs it and gives the agent paths to the installed guide and Bob’s PDF. Use `--live --discovery` to test invocation by skill name alone. It follows the link in the reply. It changes HP in the latest sheet and gold in the notes. The next prompt asks for a rope without revealing the edits. A fresh session then adds a lantern. The runner checks the downloads, working files, original uploads and previous versions after each turn.

| Command | Purpose |
| --- | --- |
| `./run_unit_tests.sh -p test_e2e_checks.py` | Test the checker offline with synthetic results and deliberate errors. |
| `./run_e2e_tests.sh --seed 42` | Vary the edits while keeping the case repeatable. |
| `./run_e2e_tests.sh --live --format docx` | Request Word output from the same PDF input. This case is experimental. |
| `./run_e2e_tests.sh --live --model qwen2.5:7b --context 32768 --timeout 600` | Choose a local model, context and time limit in seconds per turn. |

Open `output/test/e2e/<run-id>/report.json` for the result. Exit 0 means the selected case passed, 1 means an observed check failed and 2 means a prerequisite or required evidence was missing. Offline evidence includes script commands, PDFs, notes and page images. Only live runs check agent replies and download links. A blocked run leaves the release check open. Keep reports private. They can include local paths and model output.

The live runner samples file changes every 100 ms. It can miss shorter writes. It checks stored PDF values and text in the field areas, and saves page images for visual review. Review of Word previews, exact file access order and hosted chat downloads still need separate verification. See the [test design](docs/design/file-versioning-e2e.md) for the full plan.

### Performance tests

Run `./run_performance_tests.sh` on an idle machine. It times three runs each for Fighting Fred, Saint Nicolas, Barbra Bard and Wired Wizard. Each run includes loading the notes, filling the form, rendering the sheet and reopening it for validation. PDF outputs are temporary. Select one or more characters with repeated `--fixture` flags and change the run count with `--repeat`.

For character updates, run `./run_performance_tests.sh --updates`. The five local operations (read, parse, calculate, serialize and atomic write) run 200 times each. Three command-line operations run 30 times each. They recalculate Barbra after an edit, correct her base Dexterity in one command and assign Aster six starting scores. Every result is checked after timing. Use `--repeat 1` for a quick check. The runner accepts older character-update `report.json` files as local baselines.

Codex runs are opt-in and consume account usage. Run `./run_performance_tests.sh --codex baseline` for a no-tool response, or select `fresh`, `json_only` or `full_skill`. Run `./run_performance_tests.sh --codex --repeat 3` for three rounds of all four cases in rotating order. Each query gets a separate working copy. The runner stops on the first failed case and keeps prompts, event logs, stderr and working files beside the JSON report. Tool calls can overlap, so summed tool times cannot be subtracted from total time to isolate model latency. Codex uses its configured model. The `--model` flag applies to Ollama.

For server-free model measurements, use `./run_performance_tests.sh --qwen creation`. Select `--qwen saint-nicolas` for the calculation case or `--qwen probe` for the context check. A bare `--qwen` runs all three. These tests use the same installed weights, interview sections, scoring and conversation history as the live tests. Set `--qwen-gguf PATH` to use a local Qwen GGUF instead. Use the same weights, hardware, context and sampling conditions across runs.

The runner saves each scored turn under `output/test/performance/`. Run `./generate_performance_report.sh` after the benchmark and choose Local Qwen in the suite selector. The Model turns table shows prompt processing, generation, wall time and any incorrect fields, including turns in failed cases. Each turn starts a new process. Prompt tokens include the conversation so far. The generation count uses llama.cpp evaluation steps. Its load timer can overlap prompt evaluation, so the chart does not add it to the total. Missing counters appear as dashes. Only passing cases can establish timing baselines.

For Ollama tests, use `--questions creation`, `--questions saint-nicolas` or `--questions probe`. Each case runs once by default. The report sums request times for each conversation and records elapsed seconds per turn, plus Ollama load time, prompt processing time, generation time and token counts when available. Scoring failures retain any available timings for diagnosis. Failed runs cannot serve as baselines.

The runner prints the path of each JSON report under `output/test/performance/`. To compare a later run, use the earlier report as `--baseline PATH`. Add `--max-regression-percent 20` to fail when a median increases by more than 20 percent. This example threshold is optional. Compare on the same machine with matching inputs, model, context and warm-up conditions.

### Compare performance across runs

Run `./generate_performance_report.sh` to build `output/test/performance/report.html` from all saved JSON reports in that directory. Open it in a browser. The page works offline and does not start any benchmarks. Regenerate it after collecting new runs. Use `--input-dir PATH` or `--output FILE.html` for another location.

Select a suite and settings, then a run and an earlier baseline. The default compares each case with its first earlier passing result. The previous column uses the most recent earlier pass. Positive changes mean slower runs. Failed and pending cases stay in history and cannot serve as baselines. A regression has a measured duration but cannot serve as a passing baseline. With just one run, the report displays trial ranges and leaves the comparison columns blank.

### Question generation and player choices

Run `./run_live_model_tests.sh --creation` for the four-turn interview. Omit selectors for all three cases or repeat `--case` to combine them. By default the runner uses llama.cpp’s `llama-completion` on CPU and reads the installed Qwen 2.5 7B weights from the Ollama model directory. No server or model download is required. Set `OLLAMA_MODELS` for a nonstandard model directory or use `--qwen-gguf PATH` for a local Qwen2.5 Instruct GGUF.

Each turn starts a fresh process with the conversation history and prints elapsed time including model startup. CPU turns can take several minutes. Use `--num-ctx` and `--timeout` to adjust the 16,384-token context and 600-second per-turn timeout.

Use `--ollama` to select the server. Supplying `--model` or `--ollama-url` also selects Ollama. Only this mode reads `OLLAMA_MODEL` and `OLLAMA_URL`. The endpoint must be local. The separate performance and live agent runners retain their own settings.

The [creation scenario](tests/fixtures/creation.json) sends `SKILL.md` and only the relevant section of the [interview guide](.agents/skills/create-dnd-character-sheets/references/character-interview.md). Each new turn includes the model's actual previous replies. The scorer checks corrections to level, name and background, carries forward confirmed choices, and checks that the weapon stays open, becomes confirmed and is later withdrawn. It checks the question topic in `next_question` and validates any scores supplied in `standard_array`. The expected state and scoring rules stay out of the conversation. Review the printed replies for tone and quality.

A full pass requires six live responses across three cases. Exit code 1 means a case failed. Exit code 2 indicates a missing model, unavailable runner, timeout, blocked connection or invalid arguments. All three cases score JSON fields only. The printed `reply` is for human review. It does not execute model tool calls or export sheets.

### Offline release check

`python3 release_skill.py` runs `test_agent_templates.py` before generation and `test_distribution_templates.py` before publishing. The latter checks each newly generated PDF and any additional PDFs the release will leave in the destination. A failing test stops the release before downloads are replaced.

The same release runs `test_word_fonts.py` and `test_pdf_fonts.py` before replacing any downloads. The Word checks cover Character Notes v3 and Character Abilities v2, including empty cells, headings, body text and populated spell rows. The PDF checks compare each source layout and its downloads with the reviewed page text and field styles in [pdf-fonts.json](tests/fixtures/pdf-fonts.json). Each page lists visible font and size counts and field groups. A `#` in a group stands for a number. Review intentional layout changes before updating these expectations.

The fixture runner checks the saved files against the templates. All three Word fixtures use the same PASS or FAIL summary as the PDFs. A matching export only establishes that the fixture writer preserved formatting. To check files created by a model, run the following commands from the skill folder with the actual output paths.

```sh
python3 scripts/check_word_fonts.py --notes "Character Notes.docx" --abilities "Character Abilities.docx"
python3 scripts/check_pdf_fonts.py Modern "Character Sheet.pdf"
```

Use `Classic`, `Modern` or `Christmas` for the editable base. The PDF check allows the renderer’s normal auto-fit and bold spell names. Sizes below 8 pt produce a readability warning. Sizes below 6 pt fail validation. Review generated appendix pages and viewer-specific font substitutions visually.

Run `./run_release_tests.sh` from the repository root. It builds a temporary candidate from source, compares every ZIP entry with source, checks the six blank PDFs and both Word downloads, and runs Bob’s PDF revision test, the unit suite and saved fixtures against the extracted skill. It leaves `dist/` and prior exports untouched. The temporary files disappear on exit.

Word Warrior and Unprepared Practitioner check Character Notes and Character Abilities with and without unprepared spells. Complex Captions checks weapon and spell overflow in both formats. The nine v1 characters test PDF rendering and field values. A fixture that needs a model summary fails with the missing keys. The six v0 characters test preset questions against fresh previews. This mode does not evaluate conversation quality, model-generated notes or live rules.

### Interactive offline interview

Run `python3 tests/skill_probe.py --chat` from the repository root with llama.cpp and a local Ollama copy of Qwen 2.5 7B installed. No server is needed. Use `--cpu` if GPU acceleration is unavailable, or `--qwen-gguf PATH` to supply a local model file. The first response can take several minutes on CPU.

Try “Make me a level 5 ranger” and then “Actually, make that level 3. I want to protect my party.” Watch which choices it remembers and which it reopens. Type `/exit` to quit.

Chat loads the complete `SKILL.md` and interview guide into one llama.cpp conversation. The default context is 16384 tokens. Use `--num-ctx 32768` for longer sessions if memory allows. Automatic context shifting is disabled to protect the initial instructions. This mode tests dialogue only. It cannot open other references, perform rules lookups, run the calculator, save character notes or export a PDF.

### Saint Nicolas inference test

Run `./run_live_model_tests.sh --saint-nicolas` for a server-free CPU run or add `--ollama` to use the local server. The model receives the full `SKILL.md`, a scripted exchange and a response format. Only the scorer reads the expected answers in [saint-nicolas.json](tests/fixtures/saint-nicolas.json).

The player accepts a suggested subclass, corrects the level from 5 to 10 and leaves a weapon undecided. The scorer checks the final decisions, default edition, unarmored AC, proficiency bonus, remaining Focus Points, export deferral and the `follow_up` flag. Review the printed reply for question quality. This tests one inferred response to a fixed history. It does not build a PDF. A missing model, malformed response or wrong result fails the command. Run this separately from the model-free release check.

### Local model check

Run `./run_live_model_tests.sh --probe` for a single Qwen response. Add `--ollama` to test the local server.

The probe sends all of `SKILL.md` with random codes at both ends and a level 5 ranger request. It checks both codes and the JSON fields `edition`, `class`, `level` and `follow_up`. Inspect the printed answer for quality. A failure can reflect instruction following or truncation. Adjust `--num-ctx` (default 16384) to compare. This single turn excludes linked references, tool calls and prior conversation.

### Fixture population

Run `./run_fixture_population_tests.sh` for all 13 fixtures. The runner saves numbered copies of the nine full PDFs, two focused PDFs and six Word documents together in `output/test/character_sheets/v1/`.

Each fixture counts once as passed, warning or failed. A warning means the exported file passed validation with text below the preferred 8 pt. Failures take precedence and return a nonzero exit status.

Run `./run_fixture_population_tests.sh --fixture rambling-ranger` to verify that a fixed backstory field rejects oversized text and the full journal survives across editable appendix pages. The fixture uses a saved summary in the base sheet.

Run `./run_fixture_population_tests.sh --fixture complex-captions` to check long weapon notes, spell casting times and spell notes in both Word documents and a focused Modern PDF. The checks follow the table references to the full text.

Each Word fixture generates and reopens Character Notes and Character Abilities. Use `--fixture word-warrior` to check unprepared rituals or `--fixture unprepared-practitioner` to check that the unused table and spell section disappear. To run both together, use

```bash
./run_fixture_population_tests.sh --fixture word-warrior --fixture unprepared-practitioner
```

Run `./run_fixture_population_tests.sh --fixture saint-nicolas` to generate the Christmas test sheet. The [saved notes](tests/fixtures/character_notes/v1/saint-nicolas.md) and companion use the corrected level and unspent Focus Points. The weapon remains undecided. Only the PDF fixture includes the joke about one level of exhaustion. This test binds the v2 Custom form filler to a temporary copy of the holiday template, omits the unused spell page and checks the printed page count. The packaged v2 renderer still lacks native `Default Christmas` layout selection. The separate Saint Nicolas inference test continues to score the model response.

Select individual PDFs with `--fixture barbra-bard` or repeat `--fixture` to combine characters. The nine v1 PDF fixtures contain all required field values. The test checks the saved values, appearance and appendix content after opening the generated PDF. Missing summaries with source text fail this mode.

For Classic and Modern, [fill_base_sheet.py](.agents/skills/create-dnd-character-sheets/scripts/fill_base_sheet.py) reads the form's widget names. Its `values_from_notes()` function maps companion keys such as `ac` to `armor_class`, `gear` to `equipment`, and `summary` to `backstory`. The field draft lists the layout's actual fields. The renderer matches each value by name. Custom templates require an inspection of the supplied form.

Use `./run_fixture_population_tests.sh --live-summary` to test the model-dependent step. It withholds Barbra's saved summary in memory and gives Ollama only the full backstory and a request to populate `backstory`. Use `--fixture` to choose another character with a full story. The test requires a model response, rejects extra keys and checks the returned summary is stored and visible. Review the prose for accuracy. The test leaves source notes intact.

Numbered PDFs go under `output/test/character_sheets/v1/`. Failed renders are retained under `failed/` when available. Live summary logs go under `output/test/logs/fixture_exports/`.

### Post-render field questions

Run `python3 tests/fixture_questions.py` to generate preset Stage 5 questions in `output/test/character_notes/v0/`. It reviews the latest matching v0 sheet or creates a preview if none exists. Add `--live` to test Ollama wording when fields require questions.

For direct base filling, start from the blank [character notes template](.agents/skills/create-dnd-character-sheets/assets/templates/Character%20Notes%20Template.md) (the field order of the Word Extended template) and follow the [character notes rules](.agents/skills/create-dnd-character-sheets/references/record/character-notes.md), which also fix the [JSON companion](.agents/skills/create-dnd-character-sheets/assets/templates/Character%20Notes%20Template.json) keys. Use [private temp files](.agents/skills/create-dnd-character-sheets/references/file-management.md#sheet-tools) for command-line tools. The notes themselves are never checked by code. Run `python3 .agents/skills/create-dnd-character-sheets/scripts/fill_base_sheet.py --help` for export options.

## What we learned from the character update experiment

An early version kept every draft but could bring back a change the player had rejected. Another test supplied handwritten notes as text, leaving image recognition untested. V5 separates reading the sheet, confirming the current character with the player and applying a level-up. That distinction matters when a player has already written the new level on the sheet.

The [V1–V5 implementation report](docs/analysis/context-based-implementation.md) explains how these issues surfaced and why passing source tests still left players with an older ZIP. The [experiment overview](docs/analysis/README.md) covers how the team transferred requirements between coding sessions.
