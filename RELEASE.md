# Releases

| Version | Changes                                                                        | Templates Added       | 
|---------|--------------------------------------------------------------------------------|-----------------------|
| v0.1.0  | Initial Commit containing fancy and word template                              | Fancy & Word Template |
| v0.2.0  | Updated distribution to include 5 custom templates and revamp D&D rules engine | Dynamic, Extended     | 
| v0.3.0  | Test fixture overhaul                                                          | Christmas             |
## Downloads

The skill ZIP and blank templates are under `dist/`. 
[Download the skill](dist/create-dnd-character-sheets.zip) · [Browse the blank templates](dist/templates/README.md)

# v0.3.0 Test fixture overhaul

### Christmas Character Sheet
- Added the **Holiday Christmas Character Sheet** as a downloadable PDF template.
- Added support for generating character sheets using the Christmas layout.
- Updated the holiday character preview featuring Saint Nicholas.

### Improved Word Character Templates
- Introduced **Character Notes v3** and **Character Abilities v2**.
- Added separate downloadable Word documents for character notes and abilities.
- Improved spell tables, equipment formatting, and column spacing.
- Added support for omitting unused Unprepared Spells tables.
- Improved formatting consistency across generated Word documents.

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

