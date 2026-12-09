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

## `Character Notes Template.docx`

Use this editable Word layout when the player wants character notes in place of a base PDF.

## `Appendix Template Extended.pdf`

Use this PDF as the visual reference when rendering a fresh Extended appendix. Include every approved spell and ability entry in full, matching its typography and section layout; use continuation pages for overflow. Use the current Character Abilities document for the content and `Appendix Template Extended.docx` to create that source when needed.

## `Character Template Fancy.v4.pdf`

Use this fillable four-page template by default. Page 1 holds Character Abilities. For the Modern base layout, omit it when the filled base sheet already covers its content. See the [abilities page check](../../references/editable-appendix.md#decide-whether-to-include-character-abilities). Page 2 holds cantrips and 1st-level spells. Page 3 provides two full-height spell continuation columns. Either column can hold any spell level. Fill both available columns in reading order before adding another page. Page 4 holds the full-width editable Backstory and Sources fields after the spells. Sources sit at the bottom of the last page. Use a References page when only sources apply, and omit the final page when both sections are empty. Follow the [Fancy v4 workflow](../../references/editable-appendix.md) for spell detail, pagination, and verification.

The editable header repeats Spellcasting Ability, Spell Save DC, and Spell Attack Bonus from the main sheet. It also shows the character, class and level, rules edition, and spell slots by level.

## `Character Template Fancy.v2.pdf`

Previous fillable version, available on request. It has the same page roles and supports the same continuation workflow with its original fields.

## `Appendix Template Dynamic.pdf`

Page 1 is the visual reference for Dynamic abilities and backstory. Pages 2 and 3 show the Modern and Classic treatments for dedicated spell pages. Render populated, content-sized spell pages with the [Dynamic spell workflow](../../references/dynamic-spells.md). Character sheet draft numbers still follow the Character Abilities source version.

Use the left column for Race features and the right column for Class and Subclass features. Set Background, Feats, and Magic Items at full width below both columns. Use the Letter-size PDF as a visual reference. If the export includes a running character name, render it once per page.

When exporting from Character Abilities, preserve the source headings and their order within each column and the full-width sections, with any Full Backstory placed last at full width. Carry additional source sections into full-width space.
Wrap and measure text at the final column width before drawing any section borders.
Start the full-width sections below the longer column.

Start with the template’s font sizes. Measure each section’s heading, wrapped text, padding, and borders against the printable space. If a section would otherwise spill across pages, you may slightly reduce the body text size to keep it together. Use the same body text size across all appendix sections and continuation pages, and keep headings at their template sizes. Remeasure the layout after changing the body text size.

If a section fits on a fresh page at the chosen size, move it there intact and preserve the section order. Split a section only when it exceeds the printable area of a fresh page at a readable size. Break at feature or paragraph boundaries where possible, or at a line boundary within a long paragraph. Repeat the section heading and clipped-corner double border on each continuation page.
