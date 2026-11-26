# Extended Character Sheet

After finalizing the standard character sheet, offer the extended version as an optional PDF. Create it when the player requests it or accepts the offer.

## Prepare the appendix

Use the entire latest matching Character Abilities document as the appendix source. Follow the [versioning workflow](file-management.md#versioning-workflow) to locate it. Preserve its heading text, order, and nesting. If creating an appendix without a saved version, use the heading structure in `Appendix Template.docx` and populate it with verified character information.

## Choose the PDF layout

- **Standard.** Use the bundled `Appendix Template.pdf` when available. If it is unavailable, use an available Word-to-PDF converter or render the appendix directly, preserving headings, lists, and tables.
- **Fancy.** Use the bundled `Appendix Template Fancy.pdf` when the player requests Fancy. Follow the [Fancy template instructions](../assets/templates/README.md#appendix-template-fancypdf).
- **Custom.** When the player names a PDF appendix template in `input/rules/templates/`, use its page dimensions and visual style. Static PDFs are supported. Render fresh appendix pages from the Word source and leave the supplied PDF intact.

If a requested Fancy or custom layout cannot be used, explain why and offer the standard export.

## Render, verify, and publish

Use the PDF editing skill to render the appendix with the selected layout and typography. Replace template headings and placeholders with the source headings and content. Preserve source sections that have no matching template slot and add pages in the same style as needed. Append the rendered pages after the finalized standard sheet.

Reopen the extended PDF. Verify the visible heading text, order, and nesting against the Word source. Check that all appendix content is present and that the pages contain no leftover template text, clipping, or overlap.

## Version the export

Use the version number of the exact Character Abilities DOCX snapshot rendered into the PDF. If the current DOCX differs from its latest numbered snapshot or has no numbered snapshot, save it as a new numbered revision through the [versioning workflow](file-management.md#versioning-workflow) before exporting. Use the same appendix version for every layout rendered from that revision.

Publish the numbered PDF in `output/character_notes/drafts/` and replace the corresponding unnumbered current copy in `output/character_notes/`.

| Layout | Current filename | Numbered draft filename |
| --- | --- | --- |
| Standard | `$CHARACTER_NAME Character Sheet - Extended.pdf` | `$CHARACTER_NAME Character Sheet - Extended_N.pdf` |
| Fancy | `$CHARACTER_NAME Character Sheet - Fancy.pdf` | `$CHARACTER_NAME Character Sheet - Fancy_N.pdf` |
| Custom | `$CHARACTER_NAME Character Sheet - Custom.pdf` | `$CHARACTER_NAME Character Sheet - Custom_N.pdf` |

For example, `Mira Testwood Character Abilities_4.docx` produces `Mira Testwood Character Sheet - Fancy_4.pdf` when the player selects Fancy. For a custom layout, record the exact template filename in the PDF’s Subject metadata so later updates can reuse it.

Treat the draft suffix as a source version optionally followed by an export revision. The first PDF for a given layout and source version uses `_N`. If a saved PDF represents the same export, reuse it. If the same layout and source version produce a different PDF, preserve earlier drafts and append the next export revision in the same drafts directory. For example, keep `Mira Testwood Character Sheet - Fancy_4.pdf` and save the changed export as `Mira Testwood Character Sheet - Fancy_4.1.pdf`. Continue with `_4.2` and count export revisions as integers. When locating the latest PDF draft, compare source versions first, then export revisions, treating an absent export revision as zero. A new source version starts again with the plain suffix, such as `_5`.

Advance the Character Abilities version only when its content changes. A different template or a refreshed base sheet keeps the existing appendix version when the appendix is unchanged. When a confirmed character change affects an existing export, refresh it using its existing layout.
