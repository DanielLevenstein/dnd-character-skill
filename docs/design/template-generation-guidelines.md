# Adding a character sheet template

Use this guide when adding or revising a reusable template in `dnd-character-skill`. Keep authoring instructions in the repository so a player creating a character only loads the instructions for using the sheet.

## 1. Define what the player can choose

Before drawing the sheet, record the player-facing name, exact JSON `layout`, supported editions, source version, blank download filename, page order, optional pages and appendix policy. Specify what happens when the player asks for the theme without naming an edition. Keep the campaign rules independent of the artwork. Preserve the normal default when the player requests no theme.

| Request | Implementation |
| --- | --- |
| New art for an existing version | Preserve the fields and behavior. If both looks remain selectable, give the new look an explicit selection path. |
| Standalone holiday sheet | Select the complete form directly. Specify which spell and story pages to keep. Do not attach a generic appendix. |
| New appendix | Identify compatible bases, where to append pages, and how repeated fields stay independent. Choose the populated and blank versions separately. |
| Editable Word documents | Specify which document holds each section and whether the export delivers Character Notes, Character Abilities or both. |
| One player's uploaded form | Follow the [custom sheet workflow](../../.agents/skills/create-dnd-character-sheets/references/sheet-export.md). Keep the original private and out of the bundled assets. |

**Proposed New Year’s example.** A request for “New Year’s 2027” could select `Default New Year`, load `Character Template New Year v1.pdf` and offer `Holiday-New-Year-Sheet.pdf`. Keep a spell page in the blank. In a populated copy omit it only when no spells or granted castings need it. These names and choices are illustrative until implemented.

## 2. Build an editable source

Work under [assets/templates](../../.agents/skills/create-dnd-character-sheets/assets/templates/README.md) in the source skill. Start from a working source or create a new one. Give a revision a new version and preserve older versions. Never use a file from `dist/` as input. Keep mockups, sample data and test exports outside the packaged folders.

- Place decoration behind the form. Keep labels, boxes and writing space legible in grayscale and at print size. Leave room for long names, signed modifiers, multi-digit totals and handwritten changes.
- For PDFs, preserve the form field tree, tab order, printable appearances and editable trackers. Align controls with the printed shapes. Independent fields need independent names. Link repeated fields only when changing one should update every copy.
- For Word, use named styles, real tables and body paragraphs beneath headings. Match corresponding spell table widths. Check wrapping, row breaks and the empty unprepared-spell case.
- Prefer 8 pt or larger for player text. Review anything smaller and never go below 6 pt. For overflow, reference the row and column in a labeled continuation below the table or in a linked notes area. Preserve the complete value.

Update the catalog, populated-version table, blank-version table and manual assembly steps in the template README. Record any intentional difference between versions, as with Dynamic.

## 3. Map every field before filling it

Inventory each page from the actual source. For PDF widgets record page, printed label, exact name, type, rectangle and allowed button states. For Word use section, table, column and row identity. Compare the inventory with the exporter in both directions. Explain every unmapped control and every expected value without a destination.

Use a mapping table like this one. Replace the example destinations with the actual identifiers.

| Destination | Source | Rendering and acceptance check |
| --- | --- | --- |
| Page 1 · `character_name` | Companion `name` | Preserve punctuation and check the longest fixture name after reopening. |
| Page 1 · `hit_points_current` | Current play state | Test an injured character. Editing current HP must leave maximum HP unchanged. |
| Page 1 · skill proficiency button | Confirmed proficiency | Test both states and verify the mark survives saving and printing. |
| Spell table · name | Spell group and level in notes and companion | Verify prepared, unprepared and always-prepared placement for this layout. |

Use the [character data rules](../../.agents/skills/create-dnd-character-sheets/references/character-data.md) for calculations and [sheet export rules](../../.agents/skills/create-dnd-character-sheets/references/sheet-export.md) for text and page selection. Keep reviewed overrides scoped to the chosen layout. Never infer a value from example text. Classify blanks as intentionally empty, inapplicable, missing fixture data or mapping defects. Supply known fixture values to exercise missing coverage.

## 4. Connect both export paths

Paths below are relative to [the source skill](../../.agents/skills/create-dnd-character-sheets/SKILL.md).

1. Add the player choice to the format question in `assets/templates/question_template.md` and selection instructions in `references/sheet-export.md`. Use the same layout name in the companion, renderer and tests. Update public download instructions when applicable.
2. For a new PDF base, trace `scripts/fill_base_sheet.py` through `LAYOUTS`, `base_for`, `template_path`, `field_names`, `values_from_notes` and `fill`. Verify the chosen file before filling. Adding only a layout name can silently route a non-Classic design to Modern. Check page filtering, spell ordering, button appearances and the font checker. For an appendix, verify field names and page order after merging.
3. Register the blank in `scripts/generate_blank_sheets.py`. Use the direct-copy list for complete forms and Word files, or an assembly step for combined PDFs. Keep all intended blank pages. Check the manual procedure produces the same form.
4. Add coverage under `tests/unit/` and a populated case under `tests/fixtures/`. Exercise the real selection path without substituting a template in the test. Assert the expected source, page identities and values, including at least one field unique to the design.

**Christmas precedent.** On this branch the Saint Nicolas fixture temporarily binds a Christmas form through Custom. The blank generator also omits Christmas even though the catalog lists it. A passing fixture or an old download surviving a release cannot establish native selection or blank generation for a new layout.

## 5. Verify the result from a clean directory

Run from the repository root in the project Python environment. Use a fresh output directory so a previous release cannot supply a missing file.

```bash
skill=.agents/skills/create-dnd-character-sheets
blank_dir=$(mktemp -d)
python3 "$skill/scripts/generate_blank_sheets.py" --output-dir "$blank_dir"
ls -1 "$blank_dir"
bash run_unit_tests.sh
bash run_fixture_population_tests.sh --fixture YOUR_FIXTURE_ID
```

Replace `YOUR_FIXTURE_ID` with the registered fixture. Inspect the actual outputs alongside the source and expected mapping.

- [ ] **Blank** — Confirm the exact filename, page count and field inventory. Check for sample text, hidden defaults and selected buttons, including parent values and reset states. Type, toggle, save, reopen and reset a disposable copy.
- [ ] **Populated** — Compare saved values and rendered pages with the fixture. Exercise a caster and a noncaster where applicable. Include a long weapon or spell entry, a changed tracker and an intentional blank. Check for clipping, missing marks, duplicated fields and extra pages. Run the matching PDF or Word font check.
- [ ] **Release** — After skill or template edits run `python3 release_skill.py`. Compare ZIP members and bytes with the source selection in `package_skill()`. Open every blank download, including the new one. Review both staged and unstaged distribution diffs. Stop on a failed build or missing output.
- [ ] **Player workflow** — From a fresh installation request the theme by name, generate the blank and export the example. Confirm the selected design, numbered draft and latest copy. Reopen and revise a value. Record any live checks that could not run separately from offline results.

Report the source version, exact selection phrase, generated filenames, expected and observed page counts, fixture IDs, checks run, visual findings and unresolved gaps. Keep release approval separate from template verification.
