# Sheet export

Run commands from the skill directory. For uploads, save the original in `input/uploads/` and [classify the copy](../layouts/custom.md#fields-and-pages) before processing.

## Template selection

Ask only about unsettled choices. Offer these formats when the player has no recorded preference. Read the selected guide. Use the current templates in `assets/templates/` unless the player requests another version.

| Format | Delivery |
| --- | --- |
| [Default](../layouts/modern.md) | Fillable Classic or Modern PDF |
| [Fancy](../layouts/fancy.md) | Classic or Modern PDF with editable Fancy appendix |
| [Dynamic](../layouts/dynamic.md) | Classic or Modern PDF with flowing spell fields and separate Word abilities |
| [Extended PDF](../layouts/extended.md) | Classic or Modern PDF with standard editable appendix and Word abilities |
| [Extended Word](../layouts/word.md) | Editable Word notes |
| [Christmas or Custom](../layouts/custom.md) | Holiday PDF, supplied PDF or custom Word documents |

Keep edition separate from layout. Preserve the existing base and appendix unless asked to change them. Ask which sheet if ambiguous. Use Default Modern for a new draft without a preference. Ask Word or PDF for Custom. Never substitute Dynamic for Fancy.

## First draft

[Reload edits](../file-versioning.md) before revising. Log each layout, output type and custom template separately under **Recorded**. Refresh the in-memory companion. For PDF bases set `layout` to Default, Fancy, Dynamic or Extended followed by Classic or Modern, e.g. `Fancy Classic`. Use `Custom` for supplied PDFs. Start fresh field data, specs and output when changing layouts.

Check notes, current calculations, campaign rules and live trackers. Preserve conditional modifiers with their triggers. Use only confirmed values, derived facts and applicable defaults. Leave open decisions and dependent fields blank. For appendices and Custom Word, prepare [Character Abilities](../file-management.md#character-abilities-appendix-source) with [complete entries](appendix.md) before rendering. For PDFs follow the [field workflow](../pdf-field-draft.md). In the main sheet’s Backstory section, include the full backstory if it fits. Otherwise write a concise, faithful summary.

[Share the numbered draft](../file-versioning.md) before reviewing blanks. Repair rendering errors first. Ask about unresolved choices, log [feedback](../file-management.md#character-feedback), then update notes and recalculate before revising. Resolve required gaps before final delivery. Leave declined options blank.

## Handle table overflow

Use 8 pt as the recommended minimum for populated text and 6 pt as the absolute minimum. Preserve the template’s font and column widths. Check each cell independently in every table, including weapons and spells. A wider Notes column still serves as a quick reference. Keep full spell descriptions in the detailed spell section.

When a value would clip, require scrolling, or crowd the row, leave a concise identifier and a matching marker in the cell. In Word, add a freeform section immediately below the affected table before the next section. Give it a separate heading and put each marked detail in a normal body paragraph naming the row and column. Preserve the full approved wording. In a fixed PDF use the freeform area below the table when available, or point to a labeled continuation. Verify every reference and its full visible text after saving. If the details cannot fit, report the field and resolve the overflow before delivery.

## Verify the base PDF

Preserve supplied typography, margins, artwork, column widths and editable fields. Default to Cambria Regular and Bold for new text unless overridden. Embed when permitted or report the fallback. Bold spell names and keep descriptions regular. Check maximum, current and temporary HP separately and give each coin denomination its own editable field. Preserve zeroes and leave unknown values blank.

Fill native widgets. Verify their appearance, checkbox on-states and independent editability before and after merging.

Save widget appearance streams with the form values. After refreshing the appearances, disable `NeedAppearances` on the output and avoid PDF save options that merge separate widget appearance dictionaries. Reopen the saved PDF and check that each value renders inside its own field, including after an edit.

A wholly empty or redundant page may be omitted from the final PDF if it contains no unique character information, required fields, usable trackers, or continuation content and the player did not request it. Preserve required base pages and intentional page breaks for retained content. Review the rendered pages and editable controls together. After removal, rebuild the form index, fix page numbering where applicable, and reopen the export to verify the remaining content and field editability.

## Check font consistency on completed exports

Run these checks from the skill folder on the actual saved documents before delivery. Preserve the formatting of player-supplied layouts separately.

- For the bundled Word layouts, run `python3 scripts/check_word_fonts.py --notes "NOTES.docx" --abilities "ABILITIES.docx"`. Omit the flag for a document you did not create. Preserve the source paragraph and run fonts, including the point size on the blank row when adding spell entries.
- For a bundled editable base PDF, run `python3 scripts/check_pdf_fonts.py Modern "SHEET.pdf"` after merging. Use `Classic` or `Christmas` for those bases. Review warnings below 8 pt. A size below 6 pt fails the check. Keep approved text intact.
- Correct unexpected font changes in the working copy and recheck it. These checks complement visual inspection of the rendered pages. If a check cannot run, report what remains unverified.

## Generated files

Reopen notes and any abilities source, compare all shared facts with the saved export and inspect rendered pages. Report details that cannot fit. Deliver the selected files using [versioning](../file-versioning.md). Use the character name and distinguish extra formats with short labels. Keep one set of notes and provide rendering sources on request.
