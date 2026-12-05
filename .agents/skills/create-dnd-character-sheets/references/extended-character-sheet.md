# Extended Character Sheet

Follow the [template selection table](../SKILL.md#template-selection) for delivery. Render the selected extended layout after finalizing the base sheet.

## Prepare the appendix

Use the entire latest matching Character Abilities document as the appendix source. Follow the [versioning workflow](file-management.md#versioning-workflow) to locate it. Preserve its heading text, order, and nesting, applying the selected template’s placement instructions. If creating an appendix without a saved version, use the heading structure in `Appendix Template.docx` and populate it with verified character information.

## Choose the PDF layout

- **Fancy Classic and Fancy Modern.** Use `Character Template Fancy.v3.pdf` and the [fillable appendix workflow](editable-appendix.md). Use the Classic or Modern base design selected through the [template selection workflow](../SKILL.md#template-selection).
- **Fancy v2.** Use `Character Template Fancy.v2.pdf` when requested. Follow the fillable workflow for its existing fields.
- **Extended PDF.** Use the Modern base design unless the player requests Classic. Use the bundled `Character Template Extended.pdf` when available. If it is unavailable, use an available Word-to-PDF converter or render the appendix directly, preserving headings, lists, and tables.
- **Legacy Fancy (v1.2).** Use the static `Appendix Template Fancy.pdf` when the player explicitly requests the original Fancy layout.
- **Custom.** When the player attaches a PDF appendix template in chat or names one in the project’s `input/rules/templates/`, use its page dimensions and visual style. Preserve editable fields in fillable custom templates. For static templates, render fresh appendix pages from the Word source. Keep the supplied PDF intact.

Follow the [shared appendix instructions](../assets/templates/README.md#shared-appendix-instructions) for every export and apply the layout instructions for the selected template.

If a requested Fancy or custom layout cannot be used, explain why and offer Extended PDF.

## Render, verify, and publish

Use the PDF editing skill or available PDF tools to render the appendix with the selected layout and typography. For Fancy v3, populate the form fields, adjust their layout as needed, and follow the fillable appendix verification steps. For other layouts, populate existing fields where available and replace static template headings and placeholders with the source headings and content. Preserve source sections that have no matching template slot and add pages in the same style as needed. Append the rendered pages after the finalized standard sheet.

Reopen the extended PDF. Verify the visible heading text, order, and nesting against the Word source and the selected template’s placement instructions. For Fancy, also verify that Full Backstory appears once at the end when confirmed backstory is available, matches its source, and is summarized in the main sheet’s Backstory section. When the player has supplied no backstory, verify that the Full Backstory heading and field are absent. Check that all required content is visible across the base sheet and appendix, including any abilities covered on the base sheet when Fancy v3 page 1 is omitted. Check for leftover template text, clipping, or overlap.

## Version export

In a chat session, follow the [chat workflow](chat-workflow.md) for draft approval and delivery. Apply the filename conventions below when prior versions are available. The project paths below apply to standalone projects.

Use the version number of the exact Character Abilities DOCX snapshot rendered into the PDF. If the current DOCX differs from its latest numbered snapshot or has no numbered snapshot, save it as a new numbered revision through the [versioning workflow](file-management.md#versioning-workflow) before exporting. Use the same appendix version for every layout rendered from that revision.

Save the numbered PDF in `output/character_notes/drafts/`. Follow the [versioning workflow](file-management.md#versioning-workflow) to publish it. Replacing an existing unnumbered PDF requires approval, including when the only change is the layout.


For fancy character sheet export default to using the latest version of the template. 
