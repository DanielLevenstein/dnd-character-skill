During a live UAT test, a player was attempting to use our tool to update an existing character sheet.

This character sheet existed in several forms.

1) A cellphone photo of a physical character sheet. 
2) An out-of-date PDF file of the last character.
3) A character notes and character backstory doc uploaded to google drive.

The physical character sheet was labeled as level 7 but had been manually upgraded to level 8 in the last session.
The PDF versions were level 7 characters and had used a non-editable PDF template.
The word character notes and backstory docs contained detailed spell lists and character abilities using a word template the user had designed themselves.


Timeline of events. 

Player: Asked the model to update their character from level 7 to level 8 using a cellphone photo as input data.
Model: Asked the player about what spells and abilities they wanted in the upgrade.
Model: Populated a classic PDF template with the updated character sheet.
Player: Asked if the model could use the original PDF template.
Model: Asked the player to upload the original PDF template.
Player: Uploaded an old version of the character sheet from Google Drive.
Model: Replaced the downloaded copy of the character sheet with its version.
Player: Asked the model to create an extended version with their character notes files.
Model: Generated a combined notes file which lost all formatting from the original file.
Player: Asked model to check for information about two added character sheet notes.
Model: Didn't find any because the added feat was not in the player handbook. 

What went wrong:
1) The input character sheet had handwritten info regarding the level upgrade, which was ignored by the model. 
2) The model overwrote the downloaded PDF file the user had supplied with its own version.
3) The model made different ability score upgrades than the player on leveling up which had different stat bonuses.
4) When using the user's character notes files as input, the resulting model-generated notes file lost all user formatting.
5) Inquiries about D&D rules need to include pull up information if it comes from a 3-rd party source which shows up in Google results. 


Additional Concerns.
- Word documents produced by the model should either use its build in word templates or it should generate a template file from the users' uploaded files.

