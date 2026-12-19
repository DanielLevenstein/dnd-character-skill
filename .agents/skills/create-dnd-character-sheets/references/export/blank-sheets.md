# Blank character sheets

## Template versions for blank character sheets

If Python can import `pymupdf`, run the [blank sheet generator](../../scripts/generate_blank_sheets.py) from the skill folder containing `SKILL.md`. Replace `WORKING_FOLDER/output/templates/STAGING` with the writable folder for the downloads.

```sh
python3 scripts/generate_blank_sheets.py --output-dir "WORKING_FOLDER/output/templates/STAGING"
```

Deliver the requested files from that folder. For Christmas, copy the standalone source manually. If Python or PyMuPDF is unavailable, use the [manual assembly steps](#assemble-a-blank-sheet-without-the-script) below.

The version constants at the top of [generate_blank_sheets.py](../../scripts/generate_blank_sheets.py) select the blank templates.
The `--template` option overrides Fancy for one run. These settings apply only to blank downloads.

Dynamic v1 reserves a full page for each included spell level so players have room to write.
The Word downloads use Character Notes v3 and Extended appendix v2.

| Blank download                  | Start with                                 | Append after the base              |
|---------------------------------|--------------------------------------------|------------------------------------|
| `Classic-Default-Sheet.pdf`     | `dnd-5e-2014-character-sheet-fillable.pdf` | None                               |
| `Modern-Default-Sheet.pdf`      | `dnd-5e-2024-character-sheet-fillable.pdf` | None                               |
| `Holiday-Christmas-Sheet.pdf` | `Character Template Christmas v1.pdf` | None |
| `Classic-Fancy-Sheet.pdf`       | `dnd-5e-2014-character-sheet-fillable.pdf` | `Character Template Fancy.v4.pdf`  |
| `Modern-Fancy-Sheet.pdf`        | `dnd-5e-2024-character-sheet-fillable.pdf` | `Character Template Fancy.v4.pdf`  |
| `Classic-Dynamic-Sheet.pdf`     | `dnd-5e-2014-character-sheet-fillable.pdf` | `Appendix Template Dynamic v1.pdf` |
| `Modern-Dynamic-Sheet.pdf`      | `dnd-5e-2024-character-sheet-fillable.pdf` | `Appendix Template Dynamic v1.pdf` |
| `Extended-Character-Notes.docx` | `Character Notes Template v3.docx`         | None                               |
| `Extended-Character-Abilities.docx` | `Appendix Template Extended v2.docx` | None |

### Assemble a blank sheet without the script

1. Copy the source in the middle column to your output folder using the download filename. For Default PDFs, Christmas and both Word documents, that copy is the finished file.
2. For Fancy and Dynamic, open the copied base in a PDF editor that preserves interactive form fields when inserting pages. Append every page of the listed appendix in order. Keep the background, abilities, spell and Full Backstory pages even when empty.
3. For Dynamic, set each appendix field whose name ends in `_Base` to `Classic base layout` or `Modern base layout` to match the selected base. Center the subtitle and leave its field editable.
4. Continue the appendix’s printed footer numbers from the last base page. Preserve the template’s artwork, labels and field defaults, and leave character entries blank.
5. Save and reopen the PDF. Check that the page count equals the base and appendix counts combined and that the final page has the full-width Full Backstory field. In a disposable copy, type in a base field and an appendix field, then save and reopen it to verify that both entries remain visible and editable. Deliver the blank copy.
