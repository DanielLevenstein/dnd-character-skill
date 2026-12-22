# File Directory Management 
## Structure Model Artifacts
```
dist/
    └── templates/
input/
└── uploads/
output/
├── test/
│   ├── character_notes/
│   └── character_sheets/
├── character_notes/
│   ├── .json/
│   └── drafts/
├── character_sheets/
    └── drafts/
        └── .fields/  
```
See [Working requirements, R15–R19](working_requirements.md#3-architectural-and-behavioral-constraints)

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

# Spell Loss Bug

Daniel identified this link. An offline test confirms it. The export takes spell text from the notes and the prepared list from the JSON. If the model updates only the notes, the two files disagree. The test used copies of Wired Wizard on a Default Modern sheet.

| Saved files                                       | `2ceb2fd`                                               | Local code                                  |
|---------------------------------------------------|---------------------------------------------------------|---------------------------------------------|
| Magic Missile in the notes, missing from the JSON | Exported without it, no warning                         | Stops and names Magic Missile               |
| JSON spell lists never filled in                  | Exported without the prepared spell checked, no warning | Stops and names the missing spells          |
| Old JSON beside the notes instead of in `.json/`  | Exported without Magic Missile, no warning              | Stops and names Magic Missile               |
| No JSON saved                                     | Stops                                                   | Stops                                       |
| JSON has no spell lists at all                    | Exports prepared and unprepared spells together         | Stops, after a follow-up fix on December 21 |

The live tests show the model making this kind of mistake with a weapon: in all 3 retest runs it wrote the longbow to the notes and not to the JSON. No live run has chosen spells, so the same mistake with spells has not been observed live.

New Light's three missing descriptions had a different cause. The saved notes hold all 13 spells, and the [renderer left the second spell page empty](../bugs/new-light-empty-spell-page.md). The replay of that case now passes. The model also broke a file rule there, by [overwriting the failed draft](../bugs/new-light-draft-overwrite.md), but that did not remove the spells.

## Recommended order

1. **Make both files change together, and fix 4 and 5 with it.** Extend the save rule at the top of `SKILL.md`: write every choice, including spells and weapons, to both files, run the calculation, and check that the files agree before replying.
2. **Correct the live tests.** Compare the right character, allow the harmless commands, check unnamed characters and add a turn that sets ability scores.
3. **Run one live round** for 1 to 5, including a restart and an export. Compare it with the saved v0.2.2 baseline.
4. **Rebuild `dist/`** and check the packaged copy before release.
5. **Then reduce creation time** and fix the two outdated references.
