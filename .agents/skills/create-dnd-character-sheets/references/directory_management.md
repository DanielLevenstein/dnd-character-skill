# How to save and share a sheet

Use the player’s project folder or the available chat workspace. Follow this workflow for PDF and Word exports.

## Where each file goes

Bob is the player’s character. This example shows draft 3.

| File | Path |
| --- | --- |
| Upload | `input/uploads/img.jpg` |
| Same upload with Bob’s name | `input/uploads/Bob.jpg` |
| Working notes | `output/character_notes/Bob.md` |
| Draft to link in chat | `output/character_sheets/drafts/Bob_3.pdf` |
| Latest sheet | `output/character_sheets/drafts/Bob.pdf` |
| Notes for published draft 3 | `output/character_notes/drafts/Bob_3.md` |
| Report if draft 3 fails review | `output/character_notes/drafts/failed/Bob_3.md` |

For Word, use `.docx` in place of `.pdf`. Keep the notes in Markdown. Name sheets after the character. For [multiple layouts](file-management.md#multiple-layouts), label each sheet and share one set of working notes.

## 1. Save the upload

Use the [upload tool](file-management.md#preserve-uploads) for incoming files only. For rules or a blank layout, stop after the first verified copy.

1. Save the file with its own name first. Check that every byte matches.
2. Read the name on the sheet. If it is missing or hard to read, ask the player.
3. Save a second copy with that name. Keep the same file type. Check that both copies match the upload.
4. Leave both copies alone from now on. Only new uploads may add files to `input/`.

If a name is taken, add a number. Never write over an upload. If a copy fails, stop and tell the player. Do not use a sample name or sample stats as facts about the player.

## 2. Start or update the notes

[Inspect the workspace](file-management.md#inspect) before editing. For a new character, start one working notes file and update it as the player answers.

For an existing character, compare file hashes with the last inspection. Check all of `output/`, including older folders and names. Ask the player to resend unavailable files.

- Compare the latest sheet and working notes with the last **shared** draft and matching notes. Ask if the shared version is unclear.
- Give player edits priority over drafts and memory. Merge them into the working notes, including blank fields, cleared boxes and zeros. Ask about conflicting edits.

Inspect again after saving the notes. Account for every change and keep the new baseline for rendering.

## 3. Make and check a draft

Use [render_draft](file-management.md#render-a-draft) for every attempt. Save the completed sheet under a fresh number before validation or preview. Start at 1 and advance past the highest number for that name across sheets and notes.

Review the numbered file read-only. Check values, editable fields and layout on every page. Name previews by draft and page. For Word, inspect a PDF preview and keep the Word document as the download.

### Failed drafts

If validation or visual review fails, leave the numbered draft and current copy untouched. Verify the failure report contains the working notes, render inputs and error. For visual rejection after validation, write the report with the findings yourself. Return to step 2 and retry with a new number.

If rendering failed before saving a draft, report the error and check what was saved before retrying. Keep drafts and failure reports outside [temporary storage](file-management.md#temporary-files).

## 4. Share the draft

[Publish](file-management.md#publish) only after review. If files changed during review, return to step 2. If saving fails, inspect the files before retrying.

Verify that the matching notes snapshot and independent latest copy were saved. Reopen both sheets and confirm they match. Link to the **numbered draft** in chat, retain the latest copy in memory and ask what the player wants to change. Ask before sending files to an external service.

## Example

Bob has 17 HP in draft 3. The player changes `Bob.pdf` to 9 HP and asks for a rope. Keep 9 HP and add the rope to `Bob.md`. Check draft 4. Save `Bob_4.md`, update `Bob.pdf` and link to `Bob_4.pdf`. The old link still opens draft 3.
