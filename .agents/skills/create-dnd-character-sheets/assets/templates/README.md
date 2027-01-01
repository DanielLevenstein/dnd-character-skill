# Templates

All template files in this folder and what each one is for. The repository release places them in `dist/templates/`. Every version ships in the skill ZIP; for populated sheets, the skill uses the latest unless the player asks for an older one.

| Template                   | Source file                                | Used for                                                                | Distribution                                            |
|----------------------------|--------------------------------------------|-------------------------------------------------------------------------|---------------------------------------------------------|
| Classic Default Sheet      | `dnd-5e-2014-character-sheet-fillable.pdf` | Base sheet for every Classic layout                                     | `Classic-Default-Sheet.pdf`                             |
| Modern Default Sheet       | `dnd-5e-2024-character-sheet-fillable.pdf` | Base sheet for every Modern layout                                      | `Modern-Default-Sheet.pdf`                              |
| Christmas Sheet | `Character Template Christmas v1.pdf` | Standalone three-page holiday sheet | `Holiday-Christmas-Sheet.pdf` |
| Midnight Chimes Sheet | `Character Template New Year Midnight-Chimes.pdf` | Standalone three-page holiday sheet | `Holiday-New-Year-Midnight-Chimes.pdf` |
| New Year Festivals Sheet | `Character Template New Year New-Year-Festivals.pdf` | Standalone three-page holiday sheet | `Holiday-New-Year-Festivals.pdf` |
| New Year New Life Sheet | `Character Template New Year New-Year-New-Life.pdf` | Standalone three-page holiday sheet | `Holiday-New-Year-New-Life.pdf` |
| Fancy appendix v4          | `Character Template Fancy.v4.pdf`          | Fancy exports                                                           | `Classic-Fancy-Sheet.pdf`, `Modern-Fancy-Sheet.pdf`     |
| Fancy appendix v2          | `Character Template Fancy.v2.pdf`          | Old version, on request only                                            | None                                                    |
| Dynamic appendix v2        | `Appendix Template Dynamic v2.pdf`         | Dynamic exports (flowing spell levels)                                  | None                                                    |
| Dynamic appendix v1        | `Appendix Template Dynamic v1.pdf`         | Distributable version of dynamic export. Uses one page per spell level. | `Classic-Dynamic-Sheet.pdf`, `Modern-Dynamic-Sheet.pdf` |
| Dynamic appendix v0        | `Appendix Template Dynamic v0.pdf`         | Original Distributable layout, on request only                          | None                                                    |
| Extended appendix (PDF)    | `Appendix Template Extended.pdf`           | Visual reference for Extended PDF appendices                            | None                                                    |
| Extended appendix (Word) v1 | `Appendix Template Extended v1.docx` | Previous layout, on request only | None |
| Extended appendix (Word) v3 | `Appendix Template Extended v3.docx` | Character Abilities with spell tables. The skill fills this file | None |
| Extended appendix (Word) v2 | `Appendix Template Extended v2.docx` | Previous layout, on request only | None |
| Character Abilities download | `Extended-Character-Abilities.docx` | Blank file for the player. The skill does not fill it | `Extended-Character-Abilities.docx` |
| Character Notes (Word) v4 | `Character Notes Template v4.docx` | Editable notes with equipment and spell tables. The skill fills this file | None |
| Character Notes (Word) v3 | `Character Notes Template v3.docx` | Previous layout, on request only | None |
| Character Notes download | `Extended-Character-Notes.docx` | Blank file for the player. The skill does not fill it | `Extended-Character-Notes.docx` |
| Character Notes (Word) v2 | `Character Notes Template v2.docx` | Previous layout, on request only | None |
| Character Notes (Word) v1 | `Character Notes Template v1.docx` | Earlier blank layout, on request only | None |
| Character Notes (Word) v0  | `Character Notes Template v0.docx`         | Original character notes template, on request only                      | None                                                    |
| Character Notes (Markdown) | `Character Notes Template.md`              | Blank skeleton the model fills for running notes                        | None                                                    |
| Character Notes (JSON)     | `Character Notes Template.json`      | Keys of the JSON companion, the source of truth for sheet fields        | None                                                    |
| Question template          | `question_template.md`                     | Wording for the player question stages                                  | None                                                    |

## Template versions the model uses

The model uses the latest version of each template unless the player asks for an older one, so this table names templates without version numbers.

| Layout                           | Base sheet                                 | Appendix or notes template                                                            |
|----------------------------------|--------------------------------------------|---------------------------------------------------------------------------------------|
| Default Classic                  | `dnd-5e-2014-character-sheet-fillable.pdf` | None                                                                                  |
| Default Modern                   | `dnd-5e-2024-character-sheet-fillable.pdf` | None                                                                                  |
| Default Christmas | `Character Template Christmas v1.pdf` | None |
| Midnight Chimes | `Character Template New Year Midnight-Chimes.pdf` | None |
| New Year Festivals | `Character Template New Year New-Year-Festivals.pdf` | None |
| New Year New Life | `Character Template New Year New-Year-New-Life.pdf` | None |
| Fancy Classic / Fancy Modern     | 2014 / 2024 fillable                       | `Character Template Fancy` (latest)                                                   |
| Dynamic Classic / Dynamic Modern | 2014 / 2024 fillable                       | `Appendix Template Dynamic` (latest)                                                  |
| Extended PDF                     | 2014 / 2024 fillable                       | `Appendix Template Extended v3.docx` with `Appendix Template Extended.pdf` for formatting |
| Extended Word                    | None                                       | `Character Notes Template` .docx (latest) and `Appendix Template Extended v3.docx` |
| Custom Word                      | `Character Notes Template` .docx (latest)  | Player template or `Appendix Template Extended v3.docx`.                                                          |
| Custom PDF                       | Player-supplied PDF                        | None                                                                                  |
| Every layout (running notes)     | None                                       | `Character Notes Template.md` and `Character Notes Template.json`               |

## Template versions for blank character sheets

If Python can import `pymupdf`, run the [blank sheet generator](../../scripts/generate_blank_sheets.py) from the skill folder containing `SKILL.md`. Replace `WORKING_FOLDER/output/templates/STAGING` with the writable folder for the downloads.

```sh
python3 scripts/generate_blank_sheets.py --output-dir "WORKING_FOLDER/output/templates/STAGING"
```

Deliver the requested files from that folder. If Python or PyMuPDF is unavailable, use the [manual assembly steps](#assemble-a-blank-sheet-without-the-script) below.

The version constants at the top of [generate_blank_sheets.py](../../scripts/generate_blank_sheets.py) select the blank templates.
The `--template` option overrides Fancy for one run. These settings apply only to blank downloads.

Dynamic v1 reserves a full page for each included spell level so players have room to write.
The Word downloads are separate blank files. The skill fills Character Notes v4 and Extended appendix v3.

| Blank download                  | Start with                                 | Append after the base              |
|---------------------------------|--------------------------------------------|------------------------------------|
| `Classic-Default-Sheet.pdf`     | `dnd-5e-2014-character-sheet-fillable.pdf` | None                               |
| `Modern-Default-Sheet.pdf`      | `dnd-5e-2024-character-sheet-fillable.pdf` | None                               |
| `Holiday-Christmas-Sheet.pdf` | `Character Template Christmas v1.pdf` | None |
| `Holiday-New-Year-Midnight-Chimes.pdf` | `Character Template New Year Midnight-Chimes.pdf` | None |
| `Holiday-New-Year-Festivals.pdf` | `Character Template New Year New-Year-Festivals.pdf` | None |
| `Holiday-New-Year-New-Life.pdf` | `Character Template New Year New-Year-New-Life.pdf` | None |
| `Classic-Fancy-Sheet.pdf`       | `dnd-5e-2014-character-sheet-fillable.pdf` | `Character Template Fancy.v4.pdf`  |
| `Modern-Fancy-Sheet.pdf`        | `dnd-5e-2024-character-sheet-fillable.pdf` | `Character Template Fancy.v4.pdf`  |
| `Classic-Dynamic-Sheet.pdf`     | `dnd-5e-2014-character-sheet-fillable.pdf` | `Appendix Template Dynamic v1.pdf` |
| `Modern-Dynamic-Sheet.pdf`      | `dnd-5e-2024-character-sheet-fillable.pdf` | `Appendix Template Dynamic v1.pdf` |
| `Extended-Character-Notes.docx` | `Extended-Character-Notes.docx`    | None                               |
| `Extended-Character-Abilities.docx` | `Extended-Character-Abilities.docx` | None |

### Assemble a blank sheet without the script

1. Copy the source in the middle column to your output folder using the download filename. For Default PDFs, holiday sheets and both Word documents, that copy is the finished file.
2. For Fancy and Dynamic, open the copied base in a PDF editor that preserves interactive form fields when inserting pages. Append every page of the listed appendix in order. Keep the background, abilities, spell and Full Backstory pages even when empty.
3. For Dynamic, set each appendix field whose name ends in `_Base` to `Classic base layout` or `Modern base layout` to match the selected base. Center the subtitle and leave its field editable.
4. Continue the appendix’s printed footer numbers from the last base page. Preserve the template’s artwork, labels and field defaults, and leave character entries blank.
5. Save and reopen the PDF. Check that the page count equals the base and appendix counts combined and that the final page has the full-width Full Backstory field. In a disposable copy, type in a base field and an appendix field, then save and reopen it to verify that both entries remain visible and editable. Deliver the blank copy.

# Appendix Templates

## Default typography

Preserve the supplied template’s typography. When generating content without template typography, use Cambria Regular for body text and Cambria Bold for headings. The player can override the default by requesting a different font or specifying one in their custom template. Apply the chosen font consistently to generated text and verify that the text still fits. Embed the font in generated PDF text when available and permitted. If it is unavailable or cannot be embedded, use a readable fallback available for both formats and tell the player which font was used. Preserve fixed labels and artwork in existing PDF templates. For fillable fields that cannot use the chosen font, preserve the template’s supported font and verify that the values render correctly.

## Main Character Sheet Instructions
Generate a concise summary of Full Backstory in the Backstory section of the main character sheet. 
If the current backstory is short enough to fit on the main character sheet include it all. 

## Shared appendix instructions

Use these instructions for the editable Character Abilities Word appendix and every PDF layout. Edit the appendix content in the Character Abilities Word document.

Omit the character’s general stat block from the appendix. Within each section, include a stat bonus only when a feature in that section directly grants it. List the bonus with the feature that grants it.

Full Backstory is optional. Include it once at the end when the player provides it, including through existing notes. Otherwise, omit its heading and field from the generated appendix.
Keep the Full Backstory separate from Background Features.


## Detailed spells

Include a table-ready entry for every spell listed on the sheet, including cantrips. Verify each entry against the approved source for the character’s rule edition. In Character Notes Markdown, give each spell an explicit `Spell level: Cantrip` or `Spell level: <1-9>` line immediately below its heading; never infer a level from a group heading or spell text. Include the complete spell rules text, including all description paragraphs, lists, tables, higher-level effects, and cantrip scaling. Keep headings and spell metadata with their entries. Add the verified entries to the Character Abilities Word source before rendering the PDF. If an approved source is unavailable, identify the spell and ask the player for the rules text or source.

Include printed level, casting time (one of the fixed values in SKILL.md's Detailed spells section) with any trigger on its own `Trigger:` line, range, valid targets or area, components and any cost or consumption, and duration including concentration. Preserve attacks and saves, success and failure outcomes, damage or healing, conditions, repeat triggers, follow-up actions, and ending or escape rules as applicable. Include ritual availability and preparation or granting-feature restrictions when relevant.

Show the character’s current damage dice, attack bonus or save DC where used, and the effects of any higher slots they can use for that spell. Keep the source’s future-level scaling text. Keep every currently usable choice and its consequences. Use a continuation page when the mechanics need more room. See the [sample spell sections](../examples/README.md) for the expected level of detail.

## Earlier Character Notes templates

Use v0, v1, v2 or v3 only when requested.

## `Character Notes Template v4.docx`

Use this editable Word layout when the player wants character notes in place of a base PDF. Fill every column: Range in the weapons table (reach for melee weapons, such as `5 ft.`), and Granted By in the spell tables with the class or feature that grants the spell. List cantrips, prepared spells and unprepared spells in their own tables, and omit empty ones. When the file has a Spell Level heading, replace it with the level, such as Level 1, and repeat the heading and its table for each prepared spell level.

## `Appendix Template Extended v3.docx`

For new Character Abilities documents, fill a copy of v3. Follow the [Word template guidance](../../references/file-management.md#word-templates) to replace the example text while keeping its formatting. Repeat the spell name heading, six-column table and Granted By line for each spell. Keep the column labels and fill the data row with level, spell name, casting time, distance, duration and notes (components and ritual availability). Replace the source placeholder with the granting class or feature. Include the full spell description below the table.

Use the cantrip block for cantrips. Repeat the level heading for each prepared spell level, and do the same with the block under Unprepared Spells when needed. Omit empty groups and unused examples. Keep each spell heading with its table.

## `Appendix Template Extended.pdf`

Use this PDF as the visual reference when rendering a fresh Extended appendix. Include every approved spell and ability entry in full: cantrips and prepared spells first, by level
Unprepared spells and Rituals should have their own sections which aren't split up by spell level. 
## `Character Template Fancy.v4.pdf`

Use this fillable four-page template by default. Page 1 holds Character Abilities. For the Modern base layout, omit it when the filled base sheet already covers its content. See the [abilities page check](../../references/editable-appendix.md#decide-whether-to-include-character-abilities). Page 2 holds cantrips and 1st-level spells. Page 3 provides two full-height spell continuation columns. Either column can hold any spell level. Fill both available columns in reading order before adding another page. Page 4 holds the full-width editable Backstory and Sources fields after the spells. Sources sit at the bottom of the last page. Use a References page when only sources apply, and omit the final page when both sections are empty. Follow the [Fancy v4 workflow](../../references/editable-appendix.md) for spell detail, pagination, and verification.

The editable header repeats Spellcasting Ability, Spell Save DC, and Spell Attack Bonus from the main sheet. It also shows the character, class and level, rules edition, and spell slots by level.

## `Character Template Fancy.v2.pdf`

Previous fillable version, available on request. It has the same page roles and supports the same continuation workflow with its original fields.

## `Appendix Template Dynamic v1.pdf`

Page 1 is the Character Abilities page in Fancy's arrangement: Racial Abilities above Background on the left, Class Abilities on the right, and Feats & Magic Items across the bottom, each a fillable box. It is a standalone fillable template, like Fancy v4. Pages: 1 Character Abilities; 2 to 5 the Cantrips, Level 1, Level 2, and Level 3 spell pages; 6 Backstory and Sources (Full Backstory box, then Sources). One set of spell pages serves both bases; a subtitle field names the base. The blank template has no sample text. Each spell page has a heading field ("DETAILED SPELLS - LEVEL N"), Spellcasting Ability, Spell Save DC and Spell Attack Bonus fields, a level title field, Slots Total and Slots Expended on leveled pages, and one Spells field for the level's text. The blank template has no per-spell fields because no spells are defined yet; `layout_appendix.py` creates a bold name field and a description field for each spell when it fills a character's pages. Levels above 3 use a copy of the Level 3 page with their own titles. Render populated, content-sized spell pages with the [Dynamic spell workflow](../../references/dynamic-spells.md). Character sheet draft numbers still follow the Character Abilities source version.

Put Racial Abilities and Background in the left column and Class and Subclass features in the right column, with Feats & Magic Items at full width below both. Use the Letter-size PDF as a visual reference. If the export includes a running character name, render it once per page.

When exporting from Character Abilities, preserve the source headings and their order within each column and the full-width sections, with any Full Backstory placed last at full width. Carry additional source sections into full-width space.
Wrap and measure text at the final column width before drawing any section borders.
Start the full-width sections below the longer column.

Start with the template’s font sizes. Measure each section’s heading, wrapped text, padding, and borders against the printable space. If a section would otherwise spill across pages, you may slightly reduce the body text size to keep it together. Use the same body text size across all appendix sections and continuation pages, and keep headings at their template sizes. Remeasure the layout after changing the body text size.

If a section fits on a fresh page at the chosen size, move it there intact and preserve the section order. Split a section only when it exceeds the printable area of a fresh page at a readable size. Break at feature or paragraph boundaries where possible, or at a line boundary within a long paragraph. Repeat the section heading and clipped-corner double border on each continuation page.

## `Appendix Template Dynamic v0.pdf`

The original Dynamic layout (Dec 7, 2026), kept for reference: a Character Abilities page with Race, Class and Subclass, Background, Feats, Magic Items and Full Backstory boxes, and a sample Classic spell page. Not used by the scripts.

## `Appendix Template Dynamic v2.pdf`

The flowing variant of the Dynamic template, used for exports: `layout_appendix.py` draws each spell level's full "DETAILED SPELLS - LEVEL N" header, with the casting stats and slot fields, directly below the previous level's last spell, and continues a level under a "(CONTINUED)" header when it runs off the page. Field names match v1.

**Why exports use v2 but the download uses v1:** a blank sheet doesn't know how many spells each level will hold, so the standalone download (v1, in `dist/templates` and the skill ZIP) gives every level a full page to write in. An export knows the spell text, so v2 compresses the space between levels and saves pages.
