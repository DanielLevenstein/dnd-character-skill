# Templates

The skill ZIP includes the full inventory. The Distribution column identifies standalone downloads built from these sources.

| Template                   | Source file                                | Used for                                                                | Distribution                                            |
|----------------------------|--------------------------------------------|-------------------------------------------------------------------------|---------------------------------------------------------|
| Classic Default Sheet      | `dnd-5e-2014-character-sheet-fillable.pdf` | Base sheet for every Classic layout                                     | `Classic-Default-Sheet.pdf`                             |
| Modern Default Sheet       | `dnd-5e-2024-character-sheet-fillable.pdf` | Base sheet for every Modern layout                                      | `Modern-Default-Sheet.pdf`                              |
| Christmas Sheet | `Character Template Christmas v1.pdf` | Standalone three-page holiday sheet | Manual copy only |
| Fancy appendix v4          | `Character Template Fancy.v4.pdf`          | Fancy exports                                                           | `Classic-Fancy-Sheet.pdf`, `Modern-Fancy-Sheet.pdf`     |
| Fancy appendix v2          | `Character Template Fancy.v2.pdf`          | Old version, on request only                                            | None                                                    |
| Dynamic appendix v2        | `Appendix Template Dynamic v2.pdf`         | Dynamic exports (flowing spell levels)                                  | None                                                    |
| Dynamic appendix v1        | `Appendix Template Dynamic v1.pdf`         | Distributable version of dynamic export. Uses one page per spell level. | `Classic-Dynamic-Sheet.pdf`, `Modern-Dynamic-Sheet.pdf` |
| Dynamic appendix v0        | `Appendix Template Dynamic v0.pdf`         | Original Distributable layout, on request only                          | None                                                    |
| Extended appendix (PDF)    | `Appendix Template Extended.pdf`           | Visual reference for Extended PDF appendices                            | None                                                    |
| Extended appendix (Word) v1 | `Appendix Template Extended v1.docx` | Previous layout, on request only | None |
| Extended appendix (Word) v2 | `Appendix Template Extended v2.docx` | Character Abilities with spell tables | `Extended-Character-Abilities.docx` |
| Character Notes (Word) v3 | `Character Notes Template v3.docx` | Editable notes with equipment and spell tables | `Extended-Character-Notes.docx` |
| Character Notes (Word) v2 | `Character Notes Template v2.docx` | Previous layout, on request only | None |
| Character Notes (Word) v1 | `Character Notes Template v1.docx` | Earlier blank layout, on request only | None |
| Character Notes (Word) v0  | `Character Notes Template v0.docx`         | Original character notes template, on request only                      | None                                                    |
| Character Notes (Markdown) | `Character Notes Template.md`              | Blank skeleton the model fills for running notes                        | None                                                    |
| Character Notes (JSON)     | `Character Notes Template.json`      | Keys for the sheet data kept in model context        | None                                                    |

See [layout selection](../../references/export/core.md#template-selection) and [blank assembly](../../references/export/blank-sheets.md).

# Appendix Templates

## Default typography

Preserve the supplied template’s typography. When generating content without template typography, use Cambria Regular for body text and Cambria Bold for headings. The player can override the default by requesting a different font or specifying one in their custom template. Apply the chosen font consistently to generated text and verify that the text still fits. Embed the font in generated PDF text when available and permitted. If it is unavailable or cannot be embedded, use a readable fallback available for both formats and tell the player which font was used. Preserve fixed labels and artwork in existing PDF templates. For fillable fields that cannot use the chosen font, preserve the template’s supported font and verify that the values render correctly.


## Earlier Character Notes templates

Use v0, v1 or v2 only when requested.

## `Character Notes Template v3.docx`

Use this editable Word layout when the player wants character notes in place of a base PDF.


See [Word spell tables](../../references/layouts/word.md#spells).

## `Appendix Template Extended.pdf`

Use this PDF as the visual reference when rendering a fresh Extended appendix. Include every approved spell and ability entry in full: cantrips and prepared spells first, by level, then the unprepared spells in their own `Level N Spells (Not Prepared)` sections, matching its typography and section layout; use continuation pages for overflow. Use the current Character Abilities document for the content and `Appendix Template Extended v2.docx` to create that source when needed.

## `Character Template Fancy.v4.pdf`

Use this fillable four-page template by default. Page 1 holds Character Abilities. For the Modern base layout, omit it when the filled base sheet already covers its content. See the [abilities page check](../../references/editable-appendix.md#decide-whether-to-include-character-abilities). Page 2 holds cantrips and 1st-level spells. Page 3 provides two full-height spell continuation columns. Either column can hold any spell level. Fill both available columns in reading order before adding another page. Page 4 holds the full-width editable Backstory and Sources fields after the spells. Sources sit at the bottom of the last page. Use a References page when only sources apply, and omit the final page when both sections are empty. Follow the [Fancy v4 workflow](../../references/editable-appendix.md) for spell detail, pagination, and verification.

The editable header repeats Spellcasting Ability, Spell Save DC, and Spell Attack Bonus from the main sheet. It also shows the character, class and level, rules edition, and spell slots by level.

## `Character Template Fancy.v2.pdf`

Previous fillable version, available on request. It has the same page roles and supports the same continuation workflow with its original fields.

## `Appendix Template Dynamic v1.pdf`

Page 1 is the Character Abilities page in Fancy's arrangement: Racial Abilities above Background on the left, Class Abilities on the right, and Feats & Magic Items across the bottom, each a fillable box. It is a standalone fillable template, like Fancy v4. Pages: 1 Character Abilities; 2 to 5 the Cantrips, Level 1, Level 2, and Level 3 spell pages; 6 Backstory and Sources (Full Backstory box, then Sources). One set of spell pages serves both bases; a subtitle field names the base. The blank template has no sample text. Each spell page has a heading field ("DETAILED SPELLS - LEVEL N"), Spellcasting Ability, Spell Save DC and Spell Attack Bonus fields, a level title field, Slots Total and Slots Expended on leveled pages, and one Spells field for the level's text. The blank template has no per-spell fields because no spells are defined yet; `layout_appendix.py` creates a bold name field and a description field for each spell when it fills a character's pages. Levels above 3 use a copy of the Level 3 page with their own titles. Render populated, content-sized spell pages with the [Dynamic spell workflow](../../references/layouts/dynamic.md#spells). Match the sheet number to its [notes snapshot](../../references/file-versioning.md).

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
