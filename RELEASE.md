# Releases

| Version | Changes                                                                         | Templates Added       | 
|---------|---------------------------------------------------------------------------------|-----------------------|
| v0.1.0  | Initial Commit containing fancy and word template                               | Fancy & Word Template |
| v0.2.0  | Updated distribution to include 5 custom templates and revamp D&D rules engine  | Dynamic, Extended     | 
| v0.3.0  | Test fixture overhaul                                                           | Christmas             |
| v0.3.1  | Character directory compatibility, spell export fixes, and improved reliability |                       |
| v0.3.2  | New Year character sheets and updated Word templates                            | New Year Templates    |

## Downloads

The skill ZIP and blank templates are under `dist/`. 
[Download the skill](dist/create-dnd-character-sheets.zip) · [Browse the blank templates](dist/templates/README.md)

# v0.3.2 New Year Templates

### New Year Character Sheets

- Added three fillable holiday sheets: **Midnight Chimes**, **New Year Festivals** and **New Year New Life**.
- Each sheet has three pages: character, story and gear, and spells.
- Download the blank sheets or ask the skill to fill one for your character.

### Improved Word Character Templates

- Updated latest version of Word Character Sheet
- Added a Range column to the weapons table.
- Widened the Duration column so "Instantaneous" stays on one line.

### Testing and Reliability

- Added checks for the New Year sheets and for the layout of every updated Word template.
- Completed release testing with 109 passing unit tests and no fixture failures.

# v0.3.1 Character Distribution Patch

### Character File Management

- Restored established character output directories to maintain compatibility with previous releases.
- Improved preservation of character sheet drafts and version numbering.
- Corrected file management instructions to ensure consistent character artifact locations.

### Character Sheet Improvements

- Fixed missing spell entries when a spellcasting ability is not specified.
- Improved preservation of confirmed spell selections during export.
- Corrected spell-description clipping in Extended character sheets.
- Improved spell formatting and spacing.
- Corrected formatting on Modern character sheets.

### Testing and Reliability

- Expanded automated regression coverage for character generation and export.
- Improved fixture validation and release verification.
- Added regression checks for character output directory consistency.
- Completed release testing with 102 passing unit tests and no fixture failures.

# v0.3.0 Test fixture overhaul
### Improved Word Character Templates
- Introduced **Character Notes v3** and **Character Abilities v2**.
- Added separate downloadable Word documents for character notes and abilities.
- Improved spell tables, equipment formatting, and column spacing.
- Added support for omitting unused Unprepared Spells tables.
- Improved formatting consistency across generated Word documents.

### Christmas Character Sheet
- Added the **Holiday Christmas Character Sheet** as a downloadable PDF template.
- Added support for generating character sheets using the Christmas layout.
- Updated the holiday character preview featuring Saint Nicholas.

### Editable Character Tracking
- Improved support for custom character sheet layouts.
- Added independently editable HP and currency tracking fields.
- Improved preservation of character information when updating existing sheets.

# v0.2.0 Template Revamp
Added a question set for a model to ensure consistent behavior between runs.
Added D&D rule validation between each question to catch character inconsistencies.
Added Dynamic Character Layout and updated dialog for template selection.
Created a distributable empty version of a dynamic character template. 
Provided a new version of the word character template with a section for ability score calculations. 

# v0.1.0 Initial Commit

Initial D&D Character Builder Commit

## Creating a character

The skill guides players from concept and campaign rules through spells, equipment, and first-draft review. Once a character has a name, the skill keeps running Markdown notes for player choices and a JSON companion for sheet fields and calculations.

Players can assign several base ability scores in one answer. The calculator records them together, preserves the source of each confirmed increase, and updates dependent values. Players can also assign scores over several turns. Unresolved increases stay pending. The skill now loads detailed export instructions when the character reaches the first draft.

## Spells and character sheets

- Spell lookup uses the D&D 5e API for the character’s rule edition. When an entry is missing, the skill asks for or checks the original source. Spell entries retain their casting details, reaction triggers where applicable, and source.
- Classic and Modern sheets use scripted field population. This release corrects Classic field mappings and updates checkbox appearances and spell-name formatting.
- Dynamic appendices group spells by level, include editable slot trackers where applicable, and keep a spell together when it fits on the next page or column.

