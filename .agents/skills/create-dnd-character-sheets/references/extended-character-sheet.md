# Extended Character Sheet

Follow the [template selection table](sheet-export.md#template-selection) for delivery. Render the selected extended layout after finalizing the base sheet.

## Prepare the appendix

Use the entire latest matching Character Abilities document as the appendix source. Follow the [versioning workflow](file-management.md#versioning-workflow) to locate it. Preserve its heading text, order, and nesting, applying the selected template’s placement instructions. If creating an appendix without a saved version, use the heading structure in `Appendix Template Extended.docx` and populate it with verified character information.

For the **Extended** layout, reproduce each approved spell and character ability entry in full. Do not summarize, abridge, or replace an entry with a name or quick-reference note. Preserve rules text, examples supplied in the source, lists, tables, options, and scaling details. If an entry is incomplete, identify the missing material and request the approved source before calling the appendix complete. Use continuation pages when the full entries need more space.

## Choose the PDF layout

- **Fancy Classic and Fancy Modern.** Use `Character Template Fancy.v4.pdf` and the [fillable appendix workflow](editable-appendix.md). Use the Classic or Modern base design selected through the [template selection workflow](sheet-export.md#template-selection).
- **Extended PDF.** Use the base design resolved through the [template selection workflow](sheet-export.md#template-selection). Use `Appendix Template Extended.pdf` as the visual reference for typography, spacing, and section layout. Complete the model-assisted field JSON workflow first, then render the full approved content as an editable appendix with `--editable --field-json FIELDS.json`, adding continuation pages as needed. Append the pages to the finalized base sheet.
- **Dynamic Classic and Dynamic Modern.** This is not the Fancy appendix and does not use `Character Template Fancy.v4.pdf`. Use the Classic or Modern base design selected through the [template selection workflow](sheet-export.md#template-selection). Render the appendix with `layout_appendix.py` and `"template": "dynamic"`. Exports use the v2 flowing layout (`Appendix Template Dynamic v2.pdf`): Character Abilities, the [Dynamic spell pages](dynamic-spells.md), then a full Backstory and Sources page. Put the Full Backstory and Sources sections on one `text` page so they fill that last page. Preserve the base sheet and spell tracker form fields. Lay out the first Character Abilities page like the Fancy one: give each section a `box` of `racial` (species name on the first line, then its traits), `background`, `class` (class and subclass features), or `feats` (feats and magic items). The renderer draws all four boxes in the Fancy arrangement with Dynamic's panels, sizes them toward the content, and moves sections without a box to a continuation page. If a box's text cannot fit, move the extra entries to a section without a box.
- **Custom.** When the player attaches a PDF appendix template in chat or names one in the project’s `input/rules/templates/`, use its page dimensions and visual style. Preserve editable fields in fillable custom templates. For static templates, render fresh appendix pages from the Word source. Keep the supplied PDF intact.

Follow the [shared appendix instructions](../assets/templates/README.md#shared-appendix-instructions) for every export and apply the layout instructions for the selected template.

If a requested Fancy or custom layout cannot be used, explain why and offer Extended PDF.

## Render, verify, and publish

For Extended, list the cantrips and prepared spells by level first, then put the unprepared spells (the notes' `### Unprepared Spells` group) in their own `Level N Spells (Not Prepared)` sections after them. For Dynamic, keep one panel per level and list prepared spells before unprepared ones within it.

Write the appendix as a layout spec and render it with `python3 scripts/layout_appendix.py SPEC.json BASE.pdf FINAL.pdf`. The script starts each page from the bundled Extended or Dynamic template. Set the section order, column (Dynamic), heading style (Extended), and font size for manually placed sections. Write each section once, in full, as plain text. Supply `spell_names` in each spell section so the renderer can bold each name and move whole spells to the next page as needed. For other sections that do not fit, move them to the next page or split them at an entry or paragraph boundary. See the script's docstring for the spec format. Keep existing base and slot tracker fields interactive.

For Dynamic PDFs, follow the [Dynamic spell pages](dynamic-spells.md) guidance. Verify that appendix and tracker edits survive reopening and that saved field text remains visible.

Use the PDF editing skill or available PDF tools to render the appendix with the selected layout and typography. For Fancy v4, populate the form fields, adjust their layout as needed, and follow the fillable appendix verification steps. For other layouts, populate existing fields where available and replace static template headings and placeholders with the source headings and content. Preserve source sections that have no matching template slot and add pages in the same style as needed. Append the rendered pages after the finalized standard sheet.

Reopen the extended PDF. Verify the visible heading text, order, and nesting against the Word source and the selected template’s placement instructions. For Fancy, verify that the confirmed Full Backstory follows the spells, matches its source, and is summarized in the main sheet’s Backstory section. Verify that Sources appear once in their own editable field at the bottom of the last page. When the player has supplied no backstory, verify that the Full Backstory heading and box are absent. Check that all required content is visible across the base sheet and appendix, including any abilities covered on the base sheet when Fancy v4 page 1 is omitted. Check for leftover template text, clipping, or overlap. In every extended layout, compare each rendered spell entry against its complete approved source, including paragraphs, tables, options, and scaling text. For Extended, also compare each character ability against its complete approved entry. Use continuation pages as needed and verify the continuation retains every part of the entry.

## Version export

These paths are relative to the working folder in every environment; in chat, also follow the [chat workflow](chat-workflow.md) for delivery.

Use the version number of the exact Character Abilities DOCX rendered into the PDF. If that DOCX has been changed since it was numbered, or has no number, save it as a new numbered version through the [versioning workflow](file-management.md#versioning-workflow) before exporting. Use the same appendix version for every layout rendered from that revision.

Save the numbered PDF in `output/character_sheets/drafts/`. If a sheet with that name and number already exists, use the next free number (`scripts/file_safety.py next-version`); never replace it. Follow the [versioning workflow](file-management.md#versioning-workflow) for approval, which is needed again for each new version, including when the only change is the layout.


For fancy character sheet export default to using the latest version of the template. 
