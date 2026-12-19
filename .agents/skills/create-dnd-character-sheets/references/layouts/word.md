# Word

## Template

Use `Character Notes Template v3.docx` for notes and `Appendix Template Extended v2.docx` for abilities.

## Fields and pages

Deliver notes for Extended Word. Prepare the companion abilities source. When delivering **Character Abilities.docx**, including for Custom Word, explain that the player can use it on its own in Microsoft Word or customize it, export it as a PDF and append it to a base character sheet.

## Spells

Apply the [shared appendix and detailed spell instructions](../export/appendix.md) before formatting.

For new Character Abilities documents, fill a copy of v2. Follow the [Word template guidance](../file-management.md#word-templates) to replace the example text while keeping its formatting. Repeat the spell name heading, six-column table and Granted By line for each spell. Keep the column labels and fill the data row with level, spell name, casting time, distance, duration and notes (components and ritual availability). Replace the source placeholder with the granting class or feature. Include the full spell description below the table.

Use the cantrip block for cantrips. Repeat the level heading for each prepared spell level, then reuse the leveled block under Unprepared Spells when needed. Omit empty groups and unused examples. Keep each spell heading with its table. Omit the unprepared heading and table when unused. Keep the Markdown group and JSON list.

## Trackers

Preserve live values in [existing documents](../file-management.md#existing-word-documents).

## Checks

For the bundled Word layouts, run `python3 scripts/check_word_fonts.py --notes "NOTES.docx" --abilities "ABILITIES.docx"`. Omit the flag for a document you did not create. Preserve the source paragraph and run fonts, including the point size on the blank row when adding spell entries.
