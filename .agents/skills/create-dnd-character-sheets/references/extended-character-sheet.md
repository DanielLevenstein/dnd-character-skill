# Extended Character Sheet

After finalizing the standard character sheet, offer the extended version as an optional PDF. Create it when the player requests it or accepts the offer. Introduce the default Fancy v3 appendix as fillable and mention the full spell descriptions for spellcasters.

## Prepare the appendix

Use the entire latest matching Character Abilities document as the appendix source. Follow the [versioning workflow](file-management.md#versioning-workflow) to locate it. Preserve its heading text, order, and nesting, applying the selected template’s placement instructions. If creating an appendix without a saved version, use the heading structure in `Appendix Template.docx` and populate it with verified character information.

## Choose the PDF layout

- **Fancy v3 (default).** Use `Character Template Fancy.v3.pdf` and the [fillable appendix workflow](editable-appendix.md). A request for Fancy or Editable selects Fancy v3.
- **Fancy v2.** Use `Character Template Fancy.v2.pdf` when requested. Follow the fillable workflow for its existing fields.
- **Standard.** Use the bundled `Character Template.pdf` when available and provide the editable Character Abilities Word companion. If it is unavailable, use an available Word-to-PDF converter or render the appendix directly, preserving headings, lists, and tables.
- **Legacy Fancy (v1.2).** Use the static `Appendix Template Fancy.pdf` when the player explicitly requests the original Fancy layout.
- **Custom.** When the player attaches a PDF appendix template in chat or names one in the project’s `input/rules/templates/`, use its page dimensions and visual style. Preserve editable fields in fillable custom templates. For static templates, render fresh appendix pages from the Word source. Keep the supplied PDF intact.

Follow the [shared appendix instructions](../assets/templates/README.md#shared-appendix-instructions) for every export and apply the layout instructions for the selected template.

If a requested Fancy or custom layout cannot be used, explain why and offer the standard export.

## Render, verify, and publish

Use the PDF editing skill or available PDF tools to render the appendix with the selected layout and typography. For Fancy v3, populate the form fields, adjust their layout as needed, and follow the fillable appendix verification steps. For other layouts, populate existing fields where available and replace static template headings and placeholders with the source headings and content. Preserve source sections that have no matching template slot and add pages in the same style as needed. Append the rendered pages after the finalized standard sheet.

Reopen the extended PDF. Verify the visible heading text, order, and nesting against the Word source and the selected template’s placement instructions. For Fancy, also verify that Full Backstory appears once at the end when confirmed backstory is available, matches its source, and is summarized in the main sheet’s Backstory section. When the player has supplied no backstory, verify that the Full Backstory heading and field are absent. Check that all appendix content is present and that the pages contain no leftover template text, clipping, or overlap.

## Version export

In a chat session, follow the [chat workflow](chat-workflow.md) for draft approval and delivery. Apply the filename conventions below when prior versions are available. The project paths below apply to standalone projects.

Use the version number of the exact Character Abilities DOCX snapshot rendered into the PDF. If the current DOCX differs from its latest numbered snapshot or has no numbered snapshot, save it as a new numbered revision through the [versioning workflow](file-management.md#versioning-workflow) before exporting. Use the same appendix version for every layout rendered from that revision.

Save the numbered PDF in `output/character_notes/drafts/`. Follow the [versioning workflow](file-management.md#versioning-workflow) to publish it. Replacing an existing unnumbered PDF requires approval, including when the only change is the layout.

| Layout   | Current filename                                 | Numbered draft filename                            |
|----------|--------------------------------------------------|----------------------------------------------------|
| Standard | `$CHARACTER_NAME Character Sheet - Extended.pdf` | `$CHARACTER_NAME Character Sheet - Extended_N.pdf`            |
| Fancy    | `$CHARACTER_NAME Character Sheet - Fancy.pdf`    | `$CHARACTER_NAME Character Sheet - Fancy_N.pdf`    |
| Custom   | `$CHARACTER_NAME Character Sheet - Custom.pdf`   | `$CHARACTER_NAME Character Sheet - Custom_N.pdf`   |

For fancy character sheet export default to using the latest version of the template. 

### Example File Names
For example, `Mira Testwood Character Abilities_4.docx` produces `Mira Testwood Character Sheet - Fancy_4.pdf` using the default Fancy v3 template. Keep the Editable filename when refreshing a previously published Editable export. For a custom layout, record the exact template filename in the PDF’s Subject metadata so later updates can reuse it.

Treat the draft suffix as a source version optionally followed by an export revision. The first PDF for a given layout and source version uses `_N`. If a saved PDF represents the same export, reuse it. If the same layout and source version produce a different PDF, preserve earlier drafts and append the next export revision in the same drafts directory. For example, keep `Mira Testwood Character Sheet - Fancy_4.pdf` and save the changed export as `Mira Testwood Character Sheet - Fancy_4.1.pdf`. Continue with `_4.2` and count export revisions as integers. When locating the latest PDF draft, compare source versions first, then export revisions, treating an absent export revision as zero. A new source version starts again with the plain suffix, such as `_5`.

Advance the Character Abilities version only when its content changes. A different template or a refreshed base sheet keeps the existing appendix version when the appendix is unchanged. When a confirmed backstory changes, update the Character Abilities source before exporting and use its new version. When a confirmed character change affects an existing export, refresh it using its existing layout.
