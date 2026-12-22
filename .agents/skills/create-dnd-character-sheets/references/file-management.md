# File Management

Read character files from `input/character_notes/` and campaign rules from `input/rules/` in the working project. The project root is the folder the session runs in; in chat it is the session’s writable output root. Create `input/` and `output/` there if they are missing.

Use the bundled templates below. Their paths resolve from the skill directory containing `SKILL.md`.

- [2014 fillable character sheet](../assets/templates/dnd-5e-2014-character-sheet-fillable.pdf)
- [2024 fillable character sheet](../assets/templates/dnd-5e-2024-character-sheet-fillable.pdf)
- [Word character notes template](../assets/templates/Character%20Notes%20Template%20v3.docx)
- [Word appendix template](../assets/templates/Appendix%20Template%20Extended%20v2.docx)
- Extended PDF appendix layout reference at `assets/templates/Appendix Template Extended.pdf`
- Previous fillable Fancy v2 appendix at `assets/templates/Character Template Fancy.v2.pdf`
- Default fillable Fancy v4 appendix at `assets/templates/Character Template Fancy.v4.pdf`
- Dynamic abilities and backstory reference at `assets/templates/Appendix Template Dynamic v1.pdf`

Save final character sheets of every format in `output/character_sheets/`. Save notes, abilities sources, questions, and feedback in `output/character_notes/`. Create the appropriate output and draft directories as needed.

When generating files, use docx as your output format unless working from a PDF template. 

Resolve game rules using campaign homebrew, then approved rulebooks, then default rules for the campaign’s edition. Use the workflow below to resolve differences between character files.

## Versioning workflow

1. Before each edit, reread the relevant inputs in `input/character_notes/`, current files in `output/character_notes/` and `output/character_sheets/`, and matching numbered drafts in each folder’s `drafts/` directory. For missing current files, also check `output/` and, for older sheets, `output/character_notes/`. Include matching drafts from `output/draft/character_notes/`, `output/draft/character_sheets/` and older sheets in `output/character_notes/drafts/` when continuing numbering. Leave prior files in place. Use the current copy as the baseline for that file. The player may edit it directly, so carry forward its contents, including direct player edits. An unpublished draft may differ because it contains proposed changes. Use those proposed changes only when the player asks to resume that draft. Use the latest draft as a fallback when the current copy is missing and use inputs for facts the saved files do not provide. Apply explicit user changes and verify rules and derived values. Ask about conflicting player choices across files when the correct choice cannot be determined.
2. Prepare and verify each revision before replacing its current copy. Preserve the character’s name and spaces in the documented filename. In the matching output directory’s `drafts/` folder, insert `_N` before the extension, where `N` is one greater than the highest matching draft number for that exact file stem and extension. Start at 1 if there is no numbered draft. For extended PDFs, use the [Character Abilities version](extended-character-sheet.md#version-export). Create the snapshot without overwriting an existing version. Before replacing the current copy, confirm it still matches the copy read before editing. If the player edited it in the meantime, reload and reconcile those edits before publishing. Publish the verified snapshot by copying it to a temporary file in the current directory and atomically replacing the unnumbered path. If publishing is interrupted, check the saved snapshot and the current copy before retrying. Reuse the snapshot if it matches the intended revision and the current copy has received no intervening edits.
3. Before publishing, check that each existing current copy still matches the baseline used to prepare the draft. If it changed, reload it and reconcile the intervening edits. Present any revised draft for approval before replacing the current copy. If a current copy appeared after drafting began, treat publication as a replacement that requires approval. Publish the verified snapshot by copying it to a temporary file in the current directory and atomically replacing the unnumbered path. If publishing is interrupted, check the saved snapshot and the current copy before retrying. Reuse the snapshot if it matches the intended revision and the current copy has received no intervening edits.
4. After publishing, reopen the numbered snapshots and verify that each matches its new current copy. Reopen every existing current file for that character, including those that were outside the initial edit. Compare overlapping facts wherever they appear, such as level, ability scores, armor and AC, equipment and currency, features, and spells. For PDFs, verify the rendered values as well as the stored form values where applicable. Update affected companion files through the same versioning workflow when the correction follows from confirmed information. Repeat the check after corrections and report any unresolved discrepancy before claiming consistency.

For example, if the current sheet is `Mira Testwood Character Sheet.pdf` and the highest matching draft is `Mira Testwood Character Sheet_7.pdf`, save the next revision as `drafts/Mira Testwood Character Sheet_8.pdf` and ask the player before copying it over the current sheet. The notes and appendix each have their own numbering.

## File organization

Resolve the input and output paths relative to the working project root.
In hosted chat sessions the session’s writable output root is the project root: create `input/` and `output/` inside it and use the same paths and the same versioning workflow. Store standalone JSON and log files only in dot-prefixed directories such as `.fields/` and `.logs/`, including in hosted sessions.

| Project-relative path                                                     | Contents                                                         |
|---------------------------------------------------------------------------|------------------------------------------------------------------|
| `output/character_notes/drafts/$FILE_STEM_$VERSION_NUMBER.$EXTENSION`                | Numbered character note and abilities drafts.          |
| `output/character_notes/$CHARACTER_NAME Character Notes.docx`             | Latest editable character notes in `.docx` format                |
| `output/character_notes/$CHARACTER_NAME Character Abilities.docx`         | Editable source for the extended sheet appendix in `docx` format |
| `output/character_notes/$CHARACTER_NAME Character Notes.md` | Running Character Notes, updated in place during creation, with a short questions and answers summary for every stage. |
| `output/character_sheets/$CHARACTER_NAME Character Sheet - $LAYOUT.pdf` | Fillable PDF for a named layout. |
| `output/character_sheets/*.docx` | Final Word character sheet exports, including a notes or abilities document when it is the requested sheet. |
| `output/character_sheets/drafts/*_N.docx` | Numbered Word sheet drafts. |
| `output/.logs/*.log` | Character creation and export logs. |
| `output/character_sheets/drafts/$CHARACTER_NAME Character Sheet - $LAYOUT_$VERSION_NUMBER.pdf` | Numbered character sheet PDF drafts. |
| `output/character_sheets/drafts/.fields/$CHARACTER_NAME Character Sheet - $LAYOUT Fields_$VERSION_NUMBER.json` | Template-specific PDF field data paired with its numbered draft. |


Use the [generated file names](sheet-export.md#generated-files) for new exports and `Custom` for a custom PDF. The unqualified base sheet uses `$CHARACTER_NAME Character Sheet.pdf`. Keep recognizing existing exports under their saved names when revising a character. Insert the draft version before the extension, for example `Mira Testwood Character Sheet - Default Classic_1.pdf`.

Before creating or revising a character sheet, read README.md in the template folder and follow the instructions for the selected template.

For both bundled and user-supplied templates, place consecutive sections on the same page when they fit. 
If a section splits across pages but fits intact on the next page, move it there. 
Honor page breaks explicitly required by the selected template.

## Character Abilities appendix source

When creating or updating character notes, save the full notes as an editable Word document. Also prepare a separate Word document through the versioning workflow, with its current copy at `output/character_notes/$CHARACTER_NAME Character Abilities.docx`. In chat, save it in the same place and provide the exact editable copy on request. Include the abilities and related rules details intended to accompany the sheet. When the player provides confirmed backstory, include it in the final Full Backstory section. Otherwise, omit the section from the Character Abilities document. Build this document from the same confirmed character information used for the sheet and notes.

When revising a character, carry forward player edits to the appendix and update the entries affected by confirmed changes. For older notes without a separate appendix, draft one from the verified character information and ask the player to confirm any entries whose inclusion is unclear.

## Character feedback

Give the player actionable feedback directly in chat as it arises. Group open questions by who can answer them. Clearly identify what needs a DM ruling and which character choices or calculations it affects.

Use the running Character Notes file during character creation. For consolidated review feedback, keep one Markdown record per character. Use `output/character_notes/$CHARACTER_NAME Character Feedback.md` in every environment. Update the record as questions are answered so it reflects what is still open.

When the player asks for a Word copy, convert the current record to `$CHARACTER_NAME Character Feedback.docx` and provide a download link. Keep the Markdown file as the source.

## Word templates

Treat bundled sample text as formatting examples. Replace it with confirmed character information, adapt labels to the character and omit unused examples. Preserve the paragraph and run styles, heading levels, table layout and breaks on the working copy. Fill body paragraphs below headings, including Equipment. When a section needs more entries, duplicate a matching formatted paragraph, row or spell block. If a heading has no body placeholder, insert a body paragraph beneath it. Never append the details to the heading itself.

## Existing Word documents

For maintenance, start from a copy of the player's own DOCX for each supplied document. Keep its headings, paragraph styles, run formatting, tables, headers, footers, page breaks and section order. Edit only affected runs and cells. Never rebuild the document from extracted plain text. A formatting-only example supplies no character facts. Remove its sample data on the copy. Use the bundled template for a missing document or at the player's request. Ask before any substitution if preservation fails.

For Extended, preserve the existing notes as the appendix source when selected. Restructure them for Dynamic only by request. Reopen and render the result, compare unchanged sections and check that updated text fits and remains editable. Keep the original and follow the normal draft approval workflow.
