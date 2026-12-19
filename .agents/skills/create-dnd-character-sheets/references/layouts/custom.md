# Christmas and custom sheets

## Template

Use `Character Template Christmas v1.pdf` for the three-page holiday sheet. Fill its own widgets with PDF tools. Custom PDF uses a blank working copy of the upload. Neither takes an appendix. Keep overflow in notes or offer a bundled layout. For Custom Word deliver both [Word files](word.md).

## Fields and pages

[Preserve the upload](../file-management.md#preserve-uploads) in `input/uploads/` before processing it. For an existing character sheet, ask whether to use it as character content or only as a layout template if they have not already said which. Wait for that answer before importing values or preparing a template. Use a separate working copy and keep the upload intact.

- **Character content.** Read the verified backup as source material and resolve any conflicts with other confirmed character information.
- **Template only.** Save a blank working copy in `output/character_notes/.templates/` under the project root. Clear populated character data, including entries in editable fields and any filled text embedded in the page, while preserving labels, layout, styling, and editable field definitions. Verify the saved copy visually and check that its form fields contain no sample values. Use that copy when generating the selected layout. If the available tools cannot reliably blank the entries without damaging the layout, ask for a blank original or offer a bundled layout.

Use a distinct filename if a saved copy with the same name already exists.

For Custom PDF, ask the player to upload the PDF template if they have not provided it. Inspect the supplied sheet before committing to an export. If the player supplies a template in another format, respect its layout and structure where the available tools allow. Use it as a reference for the requested PDF when feasible. Ask before substituting a different template or output format. If you can reliably populate the layout, save the result as a PDF and preserve any existing editable fields. If you cannot complete a usable PDF, explain the limitation and offer a bundled layout.

For Custom Word, follow the [existing document workflow](../file-management.md#existing-word-documents) and build a template from the player's example document as described in [Word templates](../file-management.md#word-templates), fill a numbered copy of it with the current character's confirmed information, and return it as an editable Character Abilities `.docx`. Keep the example's formatting, section order, tables, terminology, and purpose-specific fields; don't replace them with generic inputs.

### Custom appendix

When the player supplies a separate PDF appendix design, preserve its dimensions, style and editable fields. For a static design, render fresh pages from the Word source. Keep the supplied file intact. This option does not add an appendix to a custom whole sheet or Christmas sheet.

## Spells

Respect the supplied spell fields. For Word follow the [spell tables](word.md#spells).

## Trackers

Use the [custom tracker plan](../export/trackers.md#editable-trackers).

## Checks

Preserve [template styling](../export/trackers.md#preserve-the-supplied-template) and check all pages. For Christmas run `python3 scripts/check_pdf_fonts.py Christmas SHEET.pdf`.
