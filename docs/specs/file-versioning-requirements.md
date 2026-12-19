How to save and share a sheet
Read the player’s edits first. Link to the draft. Update the latest copy at the same time.

Use these rules for PDF and Word sheets, both in chat and on a computer. Start in the player’s project folder. In chat, use the folder where you can save files.
# Where each file goes

## File Upload
1) File uploads img.jpg
2) Save img.jpg to `input/uploads/img.jpg`
3) Extract the name of the character from img.jpg
4) Save a second copy under `input/uploads/name.jpg`
5) Do not touch the input directory going forward.

## Character Notes Creation

1) Create a character notes file under `output/character_notes/name.md`
2) Keep one set of notes as you build the character sheet.
3) Create a draft sheet under `output/character_sheets/drafts/name_version.pdf`
4) Review a PDF version to identify if it's ready to be shown to the user

## Player Interaction 
1) Give the player a link to the latest draft `output/character_sheets/drafts/name_3.pdf`
2) Save copy of the latest draft to the character_sheet directory `output/character_sheets/drafts/name.pdf`
3) Save a copy of the player notes from the moment the player facing draft was generated. `output/character_notes/drafts/name_3.md`
4) Store JSON model context in chat's working memory

## Updating an Existing Character
1. Reload the latest character sheet and character notes from the output directory.
2. Compare them with the last draft shown to the player.
3. Give player edits priority over previous drafts and model memory.
4. Update the character notes with the player's changes.
5. Follow the Character Notes Creation and Player Interaction steps to generate a new version.
