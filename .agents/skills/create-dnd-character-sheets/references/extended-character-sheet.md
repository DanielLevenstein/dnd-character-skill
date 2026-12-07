# Extended Character Sheet

Follow the [template selection table](../SKILL.md#template-selection) for delivery. Render the selected extended layout after finalizing the base sheet.

## Prepare the appendix

Use the entire latest matching Character Abilities document as the appendix source. Follow the [versioning workflow](file-management.md#versioning-workflow) to locate it. Preserve its heading text, order, and nesting, applying the selected template’s placement instructions. If creating an appendix without a saved version, use the heading structure in `Appendix Template Extended.docx` and populate it with verified character information.

For the **Extended** layout, reproduce each approved spell and character ability entry in full. Do not summarize, abridge, or replace an entry with a name or quick-reference note. Preserve rules text, examples supplied in the source, lists, tables, options, and scaling details. If an entry is incomplete, identify the missing material and request the approved source before calling the appendix complete. Use continuation pages when the full entries need more space.

## Choose the PDF layout

- **Fancy Classic and Fancy Modern.** Use `Character Template Fancy.v3.pdf` and the [fillable appendix workflow](editable-appendix.md). Use the Classic or Modern base design selected through the [template selection workflow](../SKILL.md#template-selection).
- **Extended PDF.** Use the base design resolved through the [template selection workflow](../SKILL.md#template-selection). Convert the complete current Character Abilities DOCX to PDF with LibreOffice, then append those pages to the finalized base sheet. Use `Appendix Template Extended.pdf` as the visual fallback if LibreOffice is unavailable: render the full approved content with PDF tools using its typography, spacing, and section layout, adding continuation pages as needed. The no-model export is a non-editable appendix. Produce an editable Extended appendix only after completing the model-assisted field JSON workflow; use `--editable --field-json FIELDS.json` with the appendix script.
- **Dynamic PDF.** Use the same base layout selection as Fancy PDF. Use `Appendix Template Dynamic.pdf` as the visual reference for the abilities and backstory pages. Insert the [Dynamic spell pages](dynamic-spells.md) between them when applicable. Preserve the base sheet and spell tracker form fields.
- **Custom.** When the player attaches a PDF appendix template in chat or names one in the project’s `input/rules/templates/`, use its page dimensions and visual style. Preserve editable fields in fillable custom templates. For static templates, render fresh appendix pages from the Word source. Keep the supplied PDF intact.

Follow the [shared appendix instructions](../assets/templates/README.md#shared-appendix-instructions) for every export and apply the layout instructions for the selected template.

If a requested Fancy or custom layout cannot be used, explain why and offer Extended PDF.

## Render, verify, and publish

For a non-editable Extended PDF, run `python3 scripts/append_sheet_notes.py NOTES.md BASE.pdf FINAL.pdf [--word-source CHARACTER_ABILITIES.docx]` from the skill directory with the approved structured notes and filled base. This converts the complete Word source through LibreOffice before merging it with the base. If LibreOffice is unavailable, use `Appendix Template Extended.pdf` and PDF tools to render the full content and continuation pages.

For an editable Extended PDF, first complete the model-assisted field JSON workflow and run `python3 scripts/append_sheet_notes.py NOTES.md BASE.pdf FINAL.pdf --editable --field-json FIELDS.json`. This produces editable appendix fields; do not use this option without the model-generated field draft. Keep existing base and slot tracker fields interactive.

For Dynamic PDFs, run `python3 scripts/append_sheet_notes.py NOTES.md BASE.pdf FINAL.pdf`. Verify that appendix and tracker edits survive reopening and that saved field text remains visible.

Use the PDF editing skill or available PDF tools to render the appendix with the selected layout and typography. For Fancy v3, populate the form fields, adjust their layout as needed, and follow the fillable appendix verification steps. For other layouts, populate existing fields where available and replace static template headings and placeholders with the source headings and content. Preserve source sections that have no matching template slot and add pages in the same style as needed. Append the rendered pages after the finalized standard sheet.

Reopen the extended PDF. Verify the visible heading text, order, and nesting against the Word source and the selected template’s placement instructions. For Fancy, also verify that Full Backstory appears once at the end when confirmed backstory is available, matches its source, and is summarized in the main sheet’s Backstory section. When the player has supplied no backstory, verify that the Full Backstory heading and field are absent. Check that all required content is visible across the base sheet and appendix, including any abilities covered on the base sheet when Fancy v3 page 1 is omitted. Check for leftover template text, clipping, or overlap. In every extended layout, compare each rendered spell entry against its complete approved source, including paragraphs, tables, options, and scaling text. For Extended, also compare each character ability against its complete approved entry. Use continuation pages as needed and verify the continuation retains every part of the entry.

## Version export

In a chat session, follow the [chat workflow](chat-workflow.md) for draft approval and delivery. Apply the filename conventions below when prior versions are available. The project paths below apply to standalone projects.

Use the version number of the exact Character Abilities DOCX snapshot rendered into the PDF. If the current DOCX differs from its latest numbered snapshot or has no numbered snapshot, save it as a new numbered revision through the [versioning workflow](file-management.md#versioning-workflow) before exporting. Use the same appendix version for every layout rendered from that revision.

Save the numbered PDF in `output/character_sheets/drafts/`. Follow the [versioning workflow](file-management.md#versioning-workflow) to publish it. Replacing an existing unnumbered PDF requires approval, including when the only change is the layout.


For fancy character sheet export default to using the latest version of the template. 
