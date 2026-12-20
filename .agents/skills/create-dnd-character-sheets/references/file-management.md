# File tools and templates

Follow [How to save and share a sheet](directory_management.md) for all file rules.

## Preserve uploads

Save each new upload in `input/uploads/` with `python3 scripts/store_upload.py --root PROJECT_ROOT -- FILE`. Read the character’s name from the saved sheet. Use its printed path for the second copy, for example `python3 scripts/store_upload.py --root PROJECT_ROOT --character "Bob" -- PROJECT_ROOT/input/uploads/img.jpg`. Never pass generated files to this tool.

## Sheet tools

Run `python3 scripts/sheet_versions.py --root PROJECT_ROOT` with these commands. Use the character’s name in place of Bob.

1. Run `inspect "Bob.pdf"` before editing. Compare the file hashes with the last check. Read the files and merge edits into `output/character_notes/Bob.md`. Check again after saving the notes. Account for every change. Keep the new baseline in memory.
2. Import `sheet_versions` from the skill scripts directory. Run the following for each PDF or Word export, including retries. Supply the baseline from step 1. The render function writes one completed sheet to the supplied path. The review function opens the numbered file read-only, validates it and raises on failure. Include the layout, template version, additional field values and render settings in the Markdown input record.

   ```python
   result = sheet_versions.render_draft(
       root, "Bob.pdf", baseline, render, review, inputs=render_inputs
   )
   ```

   On failure, stop before publishing. Keep the numbered sheet in place and its report under `output/character_notes/drafts/failed/`. Inspect again and use a new number. On success, visually check the numbered file in `result["draft"]` and use `result["baseline"]` for publication. For a visual failure, save the same report with the findings and retry. Never review a temporary sheet or call the low-level draft command after review.
3. Run `show "Bob.pdf" "Bob_3.pdf" --baseline DRAFT_BASELINE` with the filename and baseline from step 2. Link to the path it prints. If a check fails, reload the player’s files and reconcile the changes.

For a second layout or a separate Word file, use a label like `Bob - Fancy.pdf` and pass `--character "Bob"` before each command and `character="Bob"` to `render_draft`. This keeps one working file, `Bob.md`, for all of Bob’s sheets.

For scripts that take JSON paths, work inside a private `TemporaryDirectory` outside the project. Copy only the needed notes into it. Put their in-memory data in `.json/NOTES.json` beside the temp notes. Keep all tool inputs and reports there until you read them back. Only save player documents to the project. Close the temp folder in the same tool call.

## Bundled templates

Use the bundled templates below. Their paths resolve from the skill directory containing `SKILL.md`.

- [2014 fillable character sheet](../assets/templates/dnd-5e-2014-character-sheet-fillable.pdf)
- [2024 fillable character sheet](../assets/templates/dnd-5e-2024-character-sheet-fillable.pdf)
- [Word character notes template](../assets/templates/Character%20Notes%20Template%20v3.docx)
- [Word appendix template](../assets/templates/Appendix%20Template%20Extended%20v2.docx)
- Extended PDF appendix layout reference at `assets/templates/Appendix Template Extended.pdf`
- Previous fillable Fancy v2 appendix at `assets/templates/Character Template Fancy.v2.pdf`
- Default fillable Fancy v4 appendix at `assets/templates/Character Template Fancy.v4.pdf`
- Dynamic abilities and backstory reference at `assets/templates/Appendix Template Dynamic v1.pdf`

Follow the [file rules](directory_management.md) for sheets and notes. Keep other sources and feedback under `output/character_notes/`.

When generating files, use docx as your output format unless working from a PDF template. 

Resolve game rules using campaign homebrew, then approved rulebooks, then default rules for the campaign’s edition. Use the [file rules](directory_management.md) when files disagree.

Use the player’s character name for new files. Check old names and paths for edits before saving in the new layout.

Before creating or revising a character sheet, read README.md in the template folder and follow the instructions for the selected template.

For both bundled and user-supplied templates, place consecutive sections on the same page when they fit. 
If a section splits across pages but fits intact on the next page, move it there. 
Honor page breaks explicitly required by the selected template.

## Character Abilities appendix source

When creating or updating character notes, save the full notes as an editable Word document. Also prepare a separate Word document through the versioning workflow, with its current copy at `output/character_notes/$CHARACTER_NAME Character Abilities.docx`. When requested as a download, use that document to make a numbered Word draft with the same content. Include the abilities and related rules details intended to accompany the sheet. When the player provides confirmed backstory, include it in the final Full Backstory section. Otherwise, omit the section from the Character Abilities document. Build this document from the same confirmed character information used for the sheet and notes.

When revising a character, carry forward player edits to the appendix and update the entries affected by confirmed changes. For older notes without a separate appendix, draft one from the verified character information and ask the player to confirm any entries whose inclusion is unclear.

## Character feedback

Give the player actionable feedback directly in chat as it arises. Group open questions by who can answer them. Clearly identify what needs a DM ruling and which character choices or calculations it affects.

Use the running Character Notes file during character creation. For consolidated review feedback, keep one Markdown record per character. Use `output/character_notes/$CHARACTER_NAME Character Feedback.md` in every environment. Update the record as questions are answered so it reflects what is still open.

When the player asks for a Word copy, convert the current record to `$CHARACTER_NAME Character Feedback.docx` and provide a download link. Keep the Markdown file as the source.

## Word templates

Treat bundled sample text as formatting examples. Replace it with confirmed character information, adapt labels to the character, and omit unused examples. Preserve the paragraph and run styles, heading levels, table layout, and breaks on the working copy. Fill body paragraphs below headings, including Equipment. When a section needs more entries, duplicate a matching formatted paragraph, row or spell block. If a heading has no body placeholder, insert a body paragraph beneath it. Never append the details to the heading itself.

## Existing Word documents

For maintenance, start from a copy of the player's own DOCX for each supplied document. Keep its headings, paragraph styles, run formatting, tables, headers, footers, page breaks, and section order. Edit only affected runs and cells. Never rebuild the document from extracted plain text. A formatting-only example supplies no character facts. Remove its sample data on the copy. Use the bundled template for a missing document or at the player's request. Ask before any substitution if preservation fails.

For Extended, preserve the existing notes as the appendix source when selected. Restructure them for Dynamic only by request. Reopen and render the result, compare unchanged sections and check that updated text fits and remains editable. Keep the original and follow the [file rules](directory_management.md).
