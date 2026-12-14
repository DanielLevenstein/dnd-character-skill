# Templates

All template files in this folder and what each one is for. The repository release places them in `dist/templates/`. Every version ships in the skill ZIP; for populated sheets, the skill uses the latest unless the player asks for an older one.

| Template                   | Source file                                | Used for                                                                | Distribution                                            |
|----------------------------|--------------------------------------------|-------------------------------------------------------------------------|---------------------------------------------------------|
| Classic Default Sheet      | `dnd-5e-2014-character-sheet-fillable.pdf` | Base sheet for every Classic layout                                     | `Classic-Default-Sheet.pdf`                             |
| Modern Default Sheet       | `dnd-5e-2024-character-sheet-fillable.pdf` | Base sheet for every Modern layout                                      | `Modern-Default-Sheet.pdf`                              |
| Fancy appendix v5          | `Character Template Fancy.v5.pdf`          | Blank Fancy downloads only: v4 plus an Equipment & Session Notes page   | `Classic-Fancy-Sheet.pdf`, `Modern-Fancy-Sheet.pdf`     |
| Fancy appendix v4          | `Character Template Fancy.v4.pdf`          | Fancy exports                                                           | None                                                    |
| Fancy appendix v2          | `Character Template Fancy.v2.pdf`          | Old version, on request only                                            | None                                                    |
| Dynamic appendix v2        | `Appendix Template Dynamic v2.pdf`         | Dynamic exports (flowing spell levels)                                  | None                                                    |
| Dynamic appendix v1        | `Appendix Template Dynamic v1.pdf`         | Distributable version of dynamic export. Uses one page per spell level. | `Classic-Dynamic-Sheet.pdf`, `Modern-Dynamic-Sheet.pdf` |
| Dynamic appendix v0        | `Appendix Template Dynamic v0.pdf`         | Original Distributable layout, on request only                          | None                                                    |
| Equipment & Session Notes page v1 | `Page Equipment and Session Notes v1.pdf` | Optional page appended when equipment, magic items or session notes no longer fit the sheet | `pages/Equipment-and-Session-Notes.pdf` |
| Classic Backstory page v1  | `Page Classic Backstory v1.pdf`            | Page 2 of the Classic sheet on its own                                  | `pages/Classic-Backstory.pdf`                           |
| Spell List (Dynamic) v1    | `Page Spell List Dynamic v1.pdf`           | The four spell pages of Dynamic appendix v1 on their own                | `pages/Spell-List-Dynamic.pdf`                          |
| Spell List (Fancy) v1      | `Page Spell List Fancy v1.pdf`             | The two spell pages of Fancy appendix v4 on their own                   | `pages/Spell-List-Fancy.pdf`                            |
| Character Abilities page v1 | `Page Character Abilities v1.pdf`         | Page 1 of Dynamic appendix v1 on its own                                | `pages/Character-Abilities.pdf`                         |
| Full Backstory page v1     | `Page Full Backstory v1.pdf`               | Last page of Dynamic appendix v1 (Full Backstory and Sources) on its own | `pages/Full-Backstory.pdf`                             |
| Extended appendix (PDF)    | `Appendix Template Extended.pdf`           | Visual reference for Extended PDF appendices                            | None                                                    |
| Extended appendix (Word)   | `Appendix Template Extended.docx`          | Section structure for the Character Abilities document                  | None                                                    |
| Character Notes (Word) v2  | `Character Notes Template v2.docx`         | Extended Word and Custom Word notes made by the skill                   | None                                                    |
| Character Notes (Word) v1  | `Character Notes Template v1.docx`         | Blank notes for players to fill in                                      | `Extended-Character-Notes.docx`                         |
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
| Fancy Classic / Fancy Modern     | 2014 / 2024 fillable                       | `Character Template Fancy.v4.pdf` (not v5, which is for blank downloads only)         |
| Dynamic Classic / Dynamic Modern | 2014 / 2024 fillable                       | `Appendix Template Dynamic` (latest)                                                  |
| Extended PDF                     | 2014 / 2024 fillable                       | `Appendix Template Extended.docx` with `Appendix Template Extended.pdf` for formating |
| Extended Word                    | None                                       | `Character Notes Template` .docx (latest)                                             |
| Custom Word                      | `Character Notes Template` .docx (latest)  | Player upload template file.                                                          |
| Custom PDF                       | Player-supplied PDF                        | None                                                                                  |
| Updating an existing character only (equipment and notes overflow) | The character's current sheet | `Page Equipment and Session Notes` (latest)                          |
| Every layout (running notes)     | None                                       | `Character Notes Template.md` and `Character Notes Template.json`               |

## Template versions for blank character sheets

If Python can import `pymupdf`, run the [blank sheet generator](../../scripts/generate_blank_sheets.py) from the skill folder containing `SKILL.md`. Replace `OUTPUT_DIRECTORY` with the writable folder for the downloads.

```sh
python3 scripts/generate_blank_sheets.py --output-dir "OUTPUT_DIRECTORY"
```

Deliver the requested files from that folder. If Python or PyMuPDF is unavailable, use the [manual assembly steps](#assemble-a-blank-sheet-without-the-script) below.

Use the exact files below for blank downloads.
Dynamic v1 reserves a full page for each included spell level so players have room to write.
Character Notes v1 is the Word layout prepared for players to fill in.

| Blank download                  | Start with                                 | Append after the base              |
|---------------------------------|--------------------------------------------|------------------------------------|
| `Classic-Default-Sheet.pdf`     | `dnd-5e-2014-character-sheet-fillable.pdf` | None                               |
| `Modern-Default-Sheet.pdf`      | `dnd-5e-2024-character-sheet-fillable.pdf` | None                               |
| `Classic-Fancy-Sheet.pdf`       | `dnd-5e-2014-character-sheet-fillable.pdf` | `Character Template Fancy.v5.pdf`  |
| `Modern-Fancy-Sheet.pdf`        | `dnd-5e-2024-character-sheet-fillable.pdf` | `Character Template Fancy.v5.pdf`  |
| `Classic-Dynamic-Sheet.pdf`     | `dnd-5e-2014-character-sheet-fillable.pdf` | `Appendix Template Dynamic v1.pdf` |
| `Modern-Dynamic-Sheet.pdf`      | `dnd-5e-2024-character-sheet-fillable.pdf` | `Appendix Template Dynamic v1.pdf` |
| `Extended-Character-Notes.docx` | `Character Notes Template v1.docx`         | None                               |

### Assemble a blank sheet without the script

1. Copy the source in the middle column to your output folder using the download filename. For Default PDFs and Word notes, that copy is the finished file.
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

## `Character Notes Template v0.docx`, `v1.docx` and `v2.docx`

Versions of the Word notes template: v0 is the last committed version, kept for reference; v1 is the blank download that the release copies to `dist/templates/Extended-Character-Notes.docx`; v2 is the latest, which the skill uses. Edit v2, and copy it to v1 when it is ready to publish.

## `Character Notes Template v2.docx`

Use this editable Word layout when the player wants character notes in place of a base PDF.

## `Appendix Template Extended.pdf`

Use this PDF as the visual reference when rendering a fresh Extended appendix. Include every approved spell and ability entry in full: cantrips and prepared spells first, by level, then the unprepared spells in their own `Level N Spells (Not Prepared)` sections, matching its typography and section layout; use continuation pages for overflow. Use the current Character Abilities document for the content and `Appendix Template Extended.docx` to create that source when needed.

## `Character Template Fancy.v5.pdf`

Fancy v4 with one more page, Equipment & Session Notes, placed before Full Backstory (pages: Character Abilities, two spell pages, Equipment & Session Notes, Full Backstory). It uses Fancy's own artwork: session notes, lore and allies on the left, additional equipment on the right and magic items across the bottom, all plain multiline fields (`Appendix_SessionNotes`, `Appendix_AdditionalEquipment`, `Appendix_MagicItems`) that players can fill with or without the skill. There are no coin boxes, because currency stays on the base sheet. Only the blank Fancy downloads use v5. Fancy exports for characters keep using v4. `build_page_templates.py` builds v5 from v4, so edit v4 and rebuild rather than editing v5.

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

## Standalone pages

New characters never use these pages: they get one whole layout from the template selection table. When updating an existing character, the model may add or swap these pages as described in [Add or swap pages when updating a sheet](../../references/sheet-export.md#add-or-swap-pages-when-updating-a-sheet). Each `Page ... v1.pdf` is one fillable page or one section of pages, so a player can add or replace a single page without downloading a full sheet. The full downloads stay the same. Five of them are cut from the full templates by `build_page_templates.py` in the repository root, so the full templates stay the source of truth: after editing a full template, re-run that script instead of editing the page copy. The release copies every page into `dist/templates/pages/`.

| Page | Cut from | Field names |
|------|----------|-------------|
| `Page Classic Backstory v1.pdf` | `dnd-5e-2014-character-sheet-fillable.pdf`, page 2 | Same as the Classic sheet (`backstory`, `appearance`, `treasure`, ...) |
| `Page Spell List Dynamic v1.pdf` | `Appendix Template Dynamic v1.pdf`, pages 2-5 (Cantrips, Levels 1-3) | `Dynamic_*` as in Dynamic v1 |
| `Page Spell List Fancy v1.pdf` | `Character Template Fancy.v4.pdf`, pages 2-3 | `Appendix_*` as in Fancy v4 |
| `Page Character Abilities v1.pdf` | `Appendix Template Dynamic v1.pdf`, page 1 | `Dynamic_*` as in Dynamic v1 |
| `Page Full Backstory v1.pdf` | `Appendix Template Dynamic v1.pdf`, page 6 | `Dynamic_FullBackstory`, `Dynamic_Sources` |
| `Page Equipment and Session Notes v1.pdf` | Drawn by the script (no full template has it) | `EquipmentNotes_*`, below |

A page that keeps its full template's field names shares values with that template when both are in one PDF. Before appending one to a sheet that already has the same page, rename its fields with a `_2` suffix.

The Fancy spell pages keep Fancy's page size (603 x 774, like the Modern sheet) and its printed footer numbers.

**Choosing a spell list:** use the one the player names. Otherwise choose by spell count. The Fancy spell list has one column each for cantrips and levels 1 to 3 on two pages, so use it when all the spells fit on those two pages; some overflow between columns is expected and fine. If the spells would need a third Fancy page, switch to `Page Spell List Dynamic v1.pdf`, which gives every level its own page (four pages by default).

**Final border pass:** pages from different templates have different borders: the Classic sheet has its own art, the Dynamic pages use plain double rounded boxes, and the Fancy pages have a coloured page frame and use the Modern page size. Before showing an assembled sheet to the player, render every page and make the page borders, box frames and page size consistent across the whole document, so the appended pages look like part of one sheet.

## `Page Equipment and Session Notes v1.pdf`

A one-page fillable page in the Dynamic appendix style (session notes and lore on the left, Additional Equipment on the right, magic items across the bottom like the Character Abilities page), for equipment and campaign notes that no longer fit the base sheet. Every box is a plain multiline text field, so players can fill it by hand or in a PDF reader without the skill. Offer it as described in [Offer an Equipment & Session Notes page](../../SKILL.md#offer-an-equipment--session-notes-page); append it only when the player agrees. Fields:

| Field | Contents |
|-------|----------|
| `EquipmentNotes_Character` | Character name (centered in the header) |
| `EquipmentNotes_AdditionalEquipment` | Equipment, loot, consumables and valuables such as gems and art that don't fit the sheet's Equipment box, one item per line with quantity and value when known |
| `EquipmentNotes_MagicItems` | Magic items, one per line; note attunement in the text if the player wants it |
| `EquipmentNotes_SessionNotes` | Session notes, lore, allies, contacts, quests and other campaign notes |

Copy the page from the template, fill its fields, and append it after the last page of the new numbered sheet version with `insert_pdf` into the opened sheet (inserting into an empty document drops the widgets). Currency stays in the base sheet's coin boxes only; never copy it onto this page, because two places would drift apart. If it overflows, append a second copy and rename its fields with a `_2` suffix before filling, so the two pages don't share values.
