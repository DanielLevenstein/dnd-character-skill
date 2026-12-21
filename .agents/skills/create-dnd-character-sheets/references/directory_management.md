# How to save and share a sheet

Use the player’s project folder or the available chat workspace. Follow this workflow for PDF and Word exports.

## Where each file goes

Bob is the player’s character. This example shows draft 3.

| File | Path |
| --- | --- |
| Upload | `input/uploads/img.jpg` |
| Same upload with Bob’s name | `input/uploads/Bob.jpg` |
| Working notes | `output/character_notes/Bob.md` |
| Working companion | `output/character_notes/.json/Bob.json` |
| Permanent render field map | `output/character_sheets/drafts/.fields/Bob_3.json` |
| Draft to link in chat | `output/character_sheets/drafts/Bob_3.pdf` |
| Latest sheet | `output/character_sheets/Bob.pdf` |
| Notes for published draft 3 | `output/character_notes/drafts/Bob_3.md` |
| Report if draft 3 fails review | `output/character_notes/drafts/failed/Bob_3.md` |

For Word, use `.docx` in place of `.pdf`. Keep the notes in Markdown. Name sheets after the character. For [multiple layouts](file-management.md#multiple-layouts), label each sheet and share one set of working notes.

## 1. Save the upload

Use the [upload tool](file-management.md#preserve-uploads) for incoming files only. For rules or a blank layout, stop after the first verified copy.

1. Save the file with its own name first. Check that every byte matches.
2. If the purpose is unclear, ask before importing data or making another copy. Stop here for rules and layout examples. For character content, read the name on the sheet. If it is missing or hard to read, ask the player.
3. Save a second copy with that name. Keep the same file type. Check that both copies match the upload.
4. Leave both copies alone from now on. Only new uploads may add files to `input/`.

If a name is taken, add a number. Never write over an upload. If a copy fails, stop and tell the player. Do not use a sample name or sample stats as facts about the player.

## 2. Start or update the notes

[Inspect the workspace](file-management.md#inspect) before editing. For a new character, save the Markdown and hidden JSON templates once. Reopen and update both files in place each turn. Never number the working JSON or include it in downloads.

For an existing character, compare file hashes with the last inspection. Check all of `output/`, including older folders and names. Ask the player to resend unavailable files.

- Reread preserved inputs, the latest sheet and both working files. Compare them with the last **shared** draft and matching notes. If current is missing, use the last shared draft. Ask if its identity is unclear. Resume an unshared proposal only on request.
- Give player edits priority over drafts and memory. Merge them into both working files, including blank fields, cleared boxes and zeros. Ask about conflicting edits.

Inspect again after saving the notes. Account for every change and keep the new baseline for rendering.

### Rename a character

For Rowan → Robin, reopen Rowan’s working pair and check that neither Robin file exists. If either exists, ask how to resolve the collision. Copy the confirmed data into independent `Robin.md` and `.json/Robin.json` files and update Robin’s title and JSON name. Add `**Recorded** Rowan was renamed to Robin.` once under Questions and Answers in **both** working Markdown files. Substitute the actual names. Keep Rowan’s JSON and all other original content intact. Verify both pairs, continue with Robin and keep later edits independent. Never delete, move or replace an existing character or change prior drafts.

## 3. Make and check a draft

Use [render_draft](file-management.md#render-a-draft) for every attempt. Save the completed sheet under a fresh number before validation or preview. Start at 1 and advance past the highest number for that stem and extension, including reserved numbers. For an Extended PDF and its linked abilities document, inspect both names and pass the same fresh `number` to both renders. Reinspect between saves.

Before review, freeze the exact layout-specific field map beside every numbered render in `drafts/.fields/`, including Word, failed and unshared attempts. Keep maps private and immutable. Skip numbers taken by maps or failure reports. Review the numbered file read-only. Compare expected content, stored fields, visible values, editable controls and layout on every page before sharing. Treat missing confirmed content as a failed review. Never ask the player to supply it again. Name previews by draft and page. For Word, inspect a PDF preview and keep the Word document as the download.

### Failed drafts

If validation or visual review fails, leave the numbered draft and current copy untouched. Verify the failure report contains the render and field map references, working notes and error. For visual rejection after validation, write the report with the findings yourself. Return to step 2 and retry with a new number.

If rendering failed before saving a draft, report the error and check what was saved before retrying. Keep drafts and failure reports outside [temporary storage](file-management.md#temporary-files).

## 4. Share the draft

[Publish](file-management.md#publish) only after review. If files changed during review, return to step 2. If saving fails, inspect the files before retrying.

Verify that the matching notes snapshot and independent latest copy were saved. Reopen both sheets and confirm they match. Link to the **numbered draft** in chat, deliver it in the same turn when ready and ask about remaining choices. Refresh current only when sharing, without a separate approval. Ask before sending files to an external service.

## Example

Bob has 17 HP in draft 3. The player changes `Bob.pdf` to 9 HP and asks for a rope. Keep 9 HP and add the rope to `Bob.md`. Check draft 4. Save `Bob_4.md`, update `Bob.pdf` and link to `Bob_4.pdf`. The old link still opens draft 3.
