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
Keep Full Backstory separate from Background Features.


## `Appendix-Template-Fancy.v2.pdf`

Use this fillable template by default. It contains the last three pages of the downloadable 2024 Editable sheet. Follow the [Fancy v2 workflow](../../references/editable-appendix.md) to size and populate the sections.

## `Appendix-Template-Fancy.v2.Example.pdf`

Use this example as a visual reference for content-sized spell boxes, a Level 1 spillover into the second column, and a full-width backstory. Start each export from the Fancy v2 template and build the box layout around the character’s actual content.

## `Appendix Template Fancy.pdf`

Legacy static template version **1.2**. Use it when explicitly requested. Character sheet draft numbers still follow the Character Abilities source version.

Use the left column for Race features and the right column for Class and Subclass features. Set Background, Feats, Magic Items, and Spells at full width below both columns. Use the Letter-size PDF as a visual reference. If the export includes a running character name, render it once per page.

When exporting from Character Abilities, preserve the source headings and their order within each column and the full-width sections, with any Full Backstory placed last at full width. Carry additional source sections into full-width space.
Wrap and measure text at the final column width before drawing any section borders.
Start the full-width sections below the longer column.

Start with the template’s font sizes. Measure each section’s heading, wrapped text, padding, and borders against the printable space. If a section would otherwise spill across pages, you may slightly reduce the body text size to keep it together. Use the same body text size across all appendix sections and continuation pages, and keep headings at their template sizes. Remeasure the layout after changing the body text size.

If a section fits on a fresh page at the chosen size, move it there intact and preserve the section order. Split a section only when it exceeds the printable area of a fresh page at a readable size. Break at feature or paragraph boundaries where possible, or at a line boundary within a long paragraph. Repeat the section heading and clipped-corner double border on each continuation page.
