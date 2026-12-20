# How to save and share a sheet

**Read the player’s edits first. Link to the draft. Update the latest copy at the same time.**

Use these rules for PDF and Word sheets. Start in the player’s project folder. In chat, use the folder where you can save files. See [file tools](file-management.md) for the commands.

## Where each file goes

Bob is the player’s character. This example shows draft 3.

| File | Path |
| --- | --- |
| Upload | `input/uploads/img.jpg` |
| Same upload with Bob’s name | `input/uploads/Bob.jpg` |
| Working notes | `output/character_notes/Bob.md` |
| Draft to link in chat | `output/character_sheets/drafts/Bob_3.pdf` |
| Latest sheet | `output/character_sheets/drafts/Bob.pdf` |
| Notes used for draft 3 | `output/character_notes/drafts/Bob_3.md` |

For Word, use `.docx` in place of `.pdf`. Keep the notes in Markdown. If the player wants two layouts, add a short label to each sheet name. Use the same working notes for both.

## 1. Save the upload

1. Save the file with its own name first. Check that every byte matches.
2. Read the name on the sheet. If it is missing or hard to read, ask the player.
3. Save a second copy with that name. Keep the same file type. Check that both copies match the upload.
4. Leave both copies alone from now on. Only new uploads may add files to `input/`.

If a name is taken, add a number. Never write over an upload. If a copy fails, stop and tell the player. For rules or a blank layout, keep the first copy. Do not use a sample name or sample stats as facts about the player.

## 2. Start or update the notes

For a new character, start one notes file. Update it as the player answers. Keep one set of notes for the whole build.

Before you change an existing character, follow these steps.

1. Check all of `output/` for edits. Read the latest sheet and working notes again. Check older folders too. If a file is on the player’s device, ask them to send it back.
2. Compare the sheet and notes with the last draft you **showed** and its matching notes. A newer draft may still need work. If you cannot tell which draft the player saw, ask.
3. Keep the player’s edits ahead of old drafts and model memory. Keep blank fields, cleared boxes and zero values too. If two edits clash, ask which one to use.
4. Put the changes in the working notes. Use those notes to build the next sheet.

## 3. Make and check a draft

Use [render_draft](file-management.md#sheet-tools) before validation, preview or review. Never render twice into a shared temporary file. For each attempt, save a numbered draft in the sheet’s `drafts/` folder. Start at `_1`. Add one to the highest number used for that name across sheets and notes. Keep old drafts and skip used numbers.

Open only the numbered draft for review. Name previews after that draft and page. If review fails, keep the failed sheet, its inputs and error in the attempt history. Inspect again before retrying. Check each page. Check the values, layout and fields. For Word, check a PDF preview too. Keep the Word file as the download. If the draft needs work, fix it in a new draft. Leave the latest sheet alone until you show a draft.

## 4. Share the draft

1. Check for new edits once more. If the sheet or notes changed while you worked, read the changes and start again from step 2.
2. Save a copy of the notes used to make this draft. Give it the same number and name as the draft, with `.md` at the end. Copy the draft to the latest sheet in the **same folder**. Leave the number off the latest sheet.
3. Open both sheets and check that they match. Keep them separate so the player can edit one without changing the other.
4. Link to the **numbered draft** in chat. Keep the latest sheet in memory too. Ask what the player wants to change.

If a save fails, check what was saved before you retry. Keep earlier files safe. Ask before sending a sheet to Drive or another service.

## Example

Bob has 17 HP in draft 3. The player changes `Bob.pdf` to 9 HP and asks for a rope. Keep 9 HP and add the rope to `Bob.md`. Check draft 4. Save `Bob_4.md`, update `Bob.pdf` and link to `Bob_4.pdf`. The old link still opens draft 3.
