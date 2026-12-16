# File Management

These rules apply in every environment: Claude Code, Codex, Claude chat, ChatGPT, an empty folder, or this repository. They expand the [file handling rules](../SKILL.md#file-handling-every-environment) in SKILL.md, which come first.

## Working folder

The working folder is the folder the session runs in. In a hosted chat it is the session's writable output root (on claude.ai, `/mnt/user-data/outputs`). It holds `input/` and `output/`, whatever else is or isn't there. Before inspecting the first attachments, run this from the skill directory with all supplied paths. Omit the example paths if there are no uploads.

```sh
python3 scripts/file_safety.py --root WORKING_FOLDER init "PATH/Sheet photo.jpg" "PATH/Player notes.docx"
```

It creates the folders below and prints one verified stored path per attachment in order. Use those paths throughout the session. For subsequent uploads, use `store-upload` with the same working folder. If Python is unavailable, create the folders, copy each original without replacing existing files, and verify identical bytes before proceeding. If storage or verification fails, stop and tell the player. Never fall back to saving next to the originals or to an unnamed scratch location.

| Path | Contents |
|------|----------|
| `input/uploads/` | Byte-for-byte copies of every file the player supplied in this or earlier sessions. Read-only. |
| `input/character_notes/`, `input/rules/` | Character files and campaign rules the player placed in the folder themselves. Read-only. |
| `output/character_sheets/<player filename>`, `output/character_notes/<player filename>` | Approved copies only, using the player’s naming convention, next to the `drafts/` folder they came from. |
| `output/character_notes/drafts/$CHARACTER_NAME Character Notes_N.md` | Character Notes, one numbered file per saved revision. |
| `output/character_notes/drafts/.json/$CHARACTER_NAME Character Notes_N.json` | The JSON companion saved with notes revision N. |
| `output/character_notes/drafts/$CHARACTER_NAME Character Abilities_N.docx` | Character Abilities Word source, filled from a template copy. |
| `output/character_notes/drafts/$CHARACTER_NAME Character Feedback_N.md` | Open player and DM questions. |
| `output/character_sheets/drafts/$CHARACTER_NAME Character Sheet - $LAYOUT_N.pdf` | Character sheet PDFs. |
| `output/character_sheets/drafts/*_N.docx` | Word character sheet exports, filled from a template copy. |
| `output/character_sheets/drafts/.fields/$CHARACTER_NAME Character Sheet - $LAYOUT Fields_N.json` | PDF field data for sheet N. |
| `output/templates/*_N.docx`, `output/templates/*_N.pdf` | Blank templates built from the player's own files. |
| `output/.rules/rules-text_N.md`, `output/.cache/dnd5eapi/` | Rules text and API lookups the skill saves. |
| `output/.logs/*_N.log` | Creation and export logs. |

Use the [generated file names](sheet-export.md#generated-files) for the layout part of a sheet's name. These are the same folders earlier versions of the skill used. Keep recognizing older files (unnumbered current copies, earlier `drafts/` numbers, or `output/character_notes/sources/`) as earlier versions when revising a character, and never rename or move them.

## Originals

1. Before reading or using any file the player supplies, store it with `python3 scripts/file_safety.py --root WORKING_FOLDER store-upload FILE`. It copies the file exactly as received into `input/uploads/`, keeps any identical copy already there, gives a different file with the same name the next free `_N` name, and checks the copy against the original. If it prints `STOP`, or the copy can't be made, stop and tell the player. Don't process that file.
2. Treat everything in `input/`, the session's upload folder, and any document the player links (a Google Doc, a Drive file, a shared folder) as an original. Never edit, rename, move, migrate, convert in place, or overwrite an original, even when the new file has the same format, the player asks you to "update" it, you are moving it to a different template, or the new version looks better. An update request authorizes a new version, never the destruction of the original.
3. When a player supplies a Google Doc or other online document, download or export a copy and store it as above. Work from the stored copy.
4. Record the original filename, the actual stored path and the file’s role in the running notes. On later turns, consult that record before asking for another upload. A collision suffix distinguishes different originals and does not establish which is authoritative.

## Versioning workflow

Every generated file is a new numbered draft in `output/character_sheets/drafts/` or `output/character_notes/drafts/`. The highest number for each name is the current draft. Approval determines which version becomes the player's copy in `output/character_sheets/` or `output/character_notes/`, next to its `drafts/` folder. Check for player edits to that copy before starting a revision. Earlier numbers are the history and are never changed.

1. **Choose the baseline.** Run `python3 scripts/file_safety.py resume PATH` for each deliverable. It selects the accepted snapshot and its matching companion, or the newest unrejected working draft if no accepted copy exists. A fallback has no approval. Check originals and legacy history separately. Ask about competing records. A newer player record can supersede the snapshot. Never import facts from a formatting example. On rejection run `reject DRAFT` for every affected draft including notes and abilities. Retain rejected work for inspection only. Resume it only by explicit request in a fresh revision. Use `latest PATH` for numbering, never as evidence of consent.
2. **Make the next version.** Copy the current file to the next free number with `python3 scripts/file_safety.py new-version CURRENT "output/character_sheets/drafts/NAME.EXT"` (or `output/character_notes/drafts/`) and edit only the copy. For a file that doesn't exist yet, copy its template the same way. During character creation, start a new notes version (and JSON companion with the same number) for each player turn that changes the character, then record every answer from that turn in the copies. The notes and their companion always share a number. For a calculated companion, stage changes in a temporary working copy and use [the calculator](character-data.md#calculate-after-each-answer) to create the final numbered JSON directly. Do not pre-create that destination. Sheets, Character Abilities, and feedback each keep their own numbering.
3. **Verify.** Reopen the new files. Check every changed value against the confirmed choices and every other current file for the character: level, ability scores, armor and AC, equipment and currency, features, and spells. For PDFs, check the visible values as well as the form values. Fix problems in another new version, never in place.
4. **Review the exact copy.** Run `python3 scripts/file_safety.py --root WORKING_FOLDER review DRAFT PLAYER_FILENAME` before showing the numbered file and change summary. Retain the returned token with this review. Ask for explicit approval of that file and name. A token identifies the review and cannot substitute for the player's answer. Log the answer separately without modifying any reviewed bytes.
5. **Accept.** After approval run the same command with `accept DRAFT PLAYER_FILENAME --approved TOKEN`. Keep the player’s naming convention. Never replace an unmanaged file. On a conflict stop, archive the edited copy with `store-upload`, compare it with the accepted snapshot and the proposal, and ask which differences to keep. Merge only confirmed changes into a fresh higher number. Repeat review and acceptance with `--reconciled` on both commands, a fresh token and fresh approval. If anything changes again, repeat. If verification is unavailable keep the draft pending.
6. **Publish.** Obtain explicit permission for this exact version and destination. Run `publish-check DRAFT PLAYER_FILENAME --approved TOKEN` with the same root immediately before upload. Send only the checked bytes as a new file. The Python helper `publication(..., upload=create_only_callback)` supplies the filename and verified bytes. Never replace a remote file. Report any failure with the retained local path. A successful local check does not prove delivery.

For example, if the latest sheet is `Mira Testwood Character Sheet - Default Classic_7.pdf`, save the next revision as `drafts/Mira Testwood Character Sheet - Default Classic_8.pdf` and show it to the player. If the player calls their sheet `Mira - Classic.pdf`, approval of `_8` saves `output/character_sheets/Mira - Classic.pdf`. Drafts `_7` and `_8` stay intact.

## Word templates

Every Word file the skill produces is a filled copy of a template.

1. **Player template.** When the player supplies a Word document (or a Google Doc exported to `.docx`) and wants its look kept, store the original in `input/uploads/`, then copy it to `output/templates/$CHARACTER_NAME Word Template_N.docx` with `file_safety.py new-version`. In that copy, clear the character's details while keeping every heading and its style, the section order and grouping, tables and their columns, spacing, page layout, the player's own terminology, and purpose-specific fields such as a currency row with one value per coin and its icon. Check the blank template visually against the original. If the available tools can't clear the details without damaging the layout, fill a copy of the original document's structure instead and tell the player what couldn't be kept.
2. **Default template.** Without a player template, use the bundled `assets/templates/Character Notes Template v2.docx` for Character Notes and `assets/templates/Appendix Template Extended.docx` for Character Abilities. The same notes layout is published as `dist/templates/Extended-Character-Notes.docx`.
3. **Fill a copy.** Copy the template to the next numbered output file and fill the copy. Never build a Word file from scratch, from extracted text alone, or by rewriting the template file itself. If a section has no matching place in the template, add it in the template's own styles and say so.
4. **Keep the line breaks.** Each paragraph or entry of the Character Notes becomes its own Word paragraph, in the order written. The blank lines that space the Markdown (rule 8 in [character notes](character-notes.md)) are not copied as empty paragraphs, and a paragraph is never merged into the one before it.

## Preserve the player's document

When updating a character whose documents the player made or chose, keep their formatting and organization unless they ask for a redesign. That covers heading styles and hierarchy, section order and grouping, tables, spacing and page layout, custom terminology and conventions, and anything else that makes their document different from the skill's defaults. Never silently switch the player's chosen character sheet template, layout, or file type.

## Templates for PDFs

Use the bundled templates below. Their paths resolve from the skill directory containing `SKILL.md`.

- [2014 fillable character sheet](../assets/templates/dnd-5e-2014-character-sheet-fillable.pdf)
- [2024 fillable character sheet](../assets/templates/dnd-5e-2024-character-sheet-fillable.pdf)
- [Word character notes template](../assets/templates/Character%20Notes%20Template%20v2.docx)
- [Word appendix template](../assets/templates/Appendix%20Template%20Extended.docx)
- Extended PDF appendix layout reference at `assets/templates/Appendix Template Extended.pdf`
- Default fillable Fancy v4 appendix at `assets/templates/Character Template Fancy.v4.pdf`
- Dynamic appendix at `assets/templates/Appendix Template Dynamic v2.pdf`

Before creating or revising a character sheet, read README.md in the template folder and follow the instructions for the selected template.

For both bundled and user-supplied templates, place consecutive sections on the same page when they fit.
If a section splits across pages but fits intact on the next page, move it there.
Honor page breaks explicitly required by the selected template.

Resolve game rules using campaign homebrew, then approved rulebooks, then default rules for the campaign's edition.

## Character Abilities appendix source

When a format needs it, prepare a separate Word document, `output/character_notes/drafts/$CHARACTER_NAME Character Abilities_N.docx`, filled from a [Word template](#word-templates) copy. Include the abilities and related rules details intended to accompany the sheet. When the player provides confirmed backstory, include it in the final Full Backstory section. Otherwise, omit the section. Build it from the same confirmed character information used for the sheet and notes.

When revising a character, resume the accepted Character Abilities version or the unrejected creation draft, carry forward the player's edits, and update only the entries affected by confirmed changes. For older notes without a separate appendix, draft one from the verified character information and ask the player to confirm any entries whose inclusion is unclear.

## Character feedback

Give the player actionable feedback directly in chat as it arises. Group open questions by who can answer them. Clearly identify what needs a DM ruling and which character choices or calculations it affects.

Use the running Character Notes during character creation. For consolidated review feedback, keep one numbered Markdown record per character, `output/character_notes/drafts/$CHARACTER_NAME Character Feedback_N.md`, and save a new number when questions are answered so the latest reflects what is still open.

When the player asks for a Word copy, fill a copy of the Character Notes Word template with the current record as `$CHARACTER_NAME Character Feedback_N.docx` and provide it. Keep the Markdown file as the source.

## Existing Word documents

For maintenance, start from a copy of the player's own DOCX for each supplied document. Keep its headings, paragraph styles, run formatting, tables, headers, footers, page breaks and section order. Edit only affected runs and cells. Never rebuild the document from extracted plain text. A formatting-only example supplies no character facts. Remove its sample data on the copy. Use the bundled template for a missing document or at the player's request. Ask before any substitution if preservation fails.

For Extended, preserve the existing notes as the appendix source when selected. Restructure them for Dynamic only by request. Reopen and render the result, compare unchanged sections and check that updated text fits and remains editable. Keep the original and follow the normal draft approval workflow.

For reviewed edits within existing Word runs, use `python3 scripts/word_runs.py STORED.docx PLAN.json WORKING_FOLDER/output/character_notes/drafts/NAME_N.docx`. Supply a JSON list of edits with `part` (defaults to `word/document.xml`), zero-based `index` among that part's Word text nodes in document order, expected `old` text and replacement `new` text. Set `citation` to true for source runs. Check split citations across adjacent runs manually. Reinspect the stored document if an expected run differs. Use a layout-aware editor for structural changes. Reopen and compare the result before showing it.
