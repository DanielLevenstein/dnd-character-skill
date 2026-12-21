# File tools and templates

Follow the [file workflow](directory_management.md) for order, destinations and recovery. Run shell examples from the skill directory. Replace `PROJECT_ROOT` with the player’s workspace and Bob with the character’s name.

## Preserve uploads

```bash
python3 scripts/store_upload.py --root PROJECT_ROOT -- FILE
python3 scripts/store_upload.py --root PROJECT_ROOT --character "Bob" -- SAVED_PATH
```

Use the first command’s printed path for `SAVED_PATH` when the [upload workflow](directory_management.md#1-save-the-upload) calls for a named copy.

## Sheet tools

### Inspect

```bash
python3 scripts/sheet_versions.py --root PROJECT_ROOT inspect "Bob.pdf"
```

Returns file hashes, the notes path, the next filename and a `baseline` identifying the inspected state.

### Render a draft

Python example with the skill’s `scripts/` on the import path. Supply the project root, the latest inspection baseline and these inputs.

| Argument | Contract |
|---|---|
| `render` | Callback that writes one completed sheet to the supplied path |
| `review` | Read-only callback that receives the numbered path and raises or returns `False` on failure |
| `field_map` | Dictionary with `layout` and `fields` containing the exact values supplied to the renderer, including appendix or Word values where applicable |
| `render_inputs` | Markdown with layout, template version, extra field values and render settings |

```python
import sheet_versions

result = sheet_versions.render_draft(
    root, "Bob.pdf", baseline, render, review, inputs=render_inputs, field_map=field_map
)
```

The helper saves the map in `drafts/.fields/` before review. The CLI `draft` command requires `--fields FIELDS.json`. Callback rejection saves a [failure report](directory_management.md#failed-drafts) and raises. Success returns the numbered path in `result["draft"]` and a new baseline in `result["baseline"]`.

### Publish

```bash
python3 scripts/sheet_versions.py --root PROJECT_ROOT show "Bob.pdf" "Bob_3.pdf" --baseline DRAFT_BASELINE
```

Use the filename from `result["draft"]` and the returned draft baseline. The command prints the download path. A stale baseline signals [intervening edits](directory_management.md#2-start-or-update-the-notes).

### Multiple layouts

For `Bob - Fancy.pdf` or a separate Word file, pass `--character "Bob"` before the subcommand and `character="Bob"` to `render_draft`. Both resolve to Bob’s working notes.

### Temporary files

Use private temporary storage for intermediate files only. If a tool needs scratch copies, copy the saved working pair together, retaining `.json/NOTES.json` beside `NOTES.md`. Merge confirmed changes back into both working files. Keep permanent field maps and working companions outside temporary storage.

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

Keep other sources and feedback under `output/character_notes/`.

When generating files, use docx as your output format unless working from a PDF template. 

Resolve game rules using campaign homebrew, then approved rulebooks, then default rules for the campaign’s edition. Use the [file rules](directory_management.md) when files disagree.

Before creating or revising a character sheet, read README.md in the template folder and follow the instructions for the selected template.

For both bundled and user-supplied templates, place consecutive sections on the same page when they fit. 
If a section splits across pages but fits intact on the next page, move it there. 
Honor page breaks explicitly required by the selected template.

## Character Abilities appendix source

Prepare a separate Character Abilities document only for a detailed export requiring it or an explicit request. Ordinary notes edits create no Word documents. Keep internal sources under `output/character_notes/`. Publish requested Word files through the sheet workflow under `output/character_sheets/`. Include the abilities and related rules details intended to accompany the sheet. When the player provides confirmed backstory, include it in the final Full Backstory section. Otherwise, omit the section from the Character Abilities document. Build this document from the same confirmed character information used for the sheet and notes.

When revising a character, carry forward player edits to the appendix and update the entries affected by confirmed changes. If the export requires an appendix and older notes lack one, draft it from the verified character information and ask the player to confirm any entries whose inclusion is unclear.

## Character feedback

Give the player actionable feedback directly in chat as it arises. Group open questions by who can answer them. Clearly identify what needs a DM ruling and which character choices or calculations it affects.

Use the running Character Notes file during character creation. For consolidated review feedback, keep one Markdown record per character. Use `output/character_notes/$CHARACTER_NAME Character Feedback.md` in every environment. Update the record as questions are answered so it reflects what is still open.

When the player asks for a Word copy, convert the current record to `$CHARACTER_NAME Character Feedback.docx` and provide a download link. Keep the Markdown file as the source.

## Word templates

Treat bundled sample text as formatting examples. Replace it with confirmed character information, adapt labels to the character, and omit unused examples. Preserve the paragraph and run styles, heading levels, table layout, and breaks on the working copy. Fill body paragraphs below headings, including Equipment. When a section needs more entries, duplicate a matching formatted paragraph, row or spell block. If a heading has no body placeholder, insert a body paragraph beneath it. Never append the details to the heading itself.

## Existing Word documents

For maintenance, start from a copy of the player's own DOCX for each supplied document. Keep its headings, paragraph styles, run formatting, tables, headers, footers, page breaks, and section order. Edit only affected runs and cells. Never rebuild the document from extracted plain text. A formatting-only example supplies no character facts. Remove its sample data on the copy. Use the bundled template for a missing document or at the player's request. Ask before any substitution if preservation fails.

For Extended, preserve the existing notes as the appendix source when selected. Restructure them for Dynamic only by request. Reopen and render the result, compare unchanged sections and check that updated text fits and remains editable. Keep the original and follow the [file rules](directory_management.md).
