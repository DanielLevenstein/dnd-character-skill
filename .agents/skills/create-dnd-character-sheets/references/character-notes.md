# Character notes

The blank notes file is [Character Notes Template.md](../assets/templates/Character%20Notes%20Template.md): only the headings and summary lines, with no instructions. This file holds the rules for filling it and the JSON companion's keys.

Use the [file rules](directory_management.md) for the notes and working data.

- The JSON companion in `output/character_notes/.json/NAME.json` holds the base sheet values. See [JSON companion](#json-companion) for its keys.
- `$CHARACTER_NAME.md`, the notes, follows the field order of the Word Extended template, with Traits & Other Fields in place of the base document's Traits: a readable summary of the base-sheet fields, then the appendix content (the Fancy and Dynamic Character Abilities pages and the Extended appendix), Sources and the questions and answers log.

## Save the notes

`save_character.py` copies the choices in the notes to the hidden JSON, calculates the totals and checks the result.

- **Names.** `--new` starts the character as `Unnamed Character`. When the player gives a name, run `save_character.py "NOTES.md" --rename "Rowan"` and continue with the file it prints. Use the same command to rename Rowan to Robin. The original files are kept, and both notes log the change.
- **What the JSON alone holds.** Edit it directly for [calculation inputs](character-data.md#calculation-inputs), current HP and other live trackers, languages and proficiencies. Saving keeps these values.
- **Manual edits.** Edits made by hand to the notes are picked up by the next save. If someone changed a value in the JSON that the notes also hold, saving keeps it and reports the difference. Copy player edits from a sheet into the notes, or into the JSON for a value the notes do not hold. Ask the player when two of their edits conflict.
- **Weapons.** Under Weapons, give each weapon a `##### Name` heading and a line such as `Ranged | +5 to hit | 1d8+3 Piercing | 150/600 ft. | Heavy`. Use `Pending` for the attack bonus until it is calculated. A new weapon uses Strength or Dexterity by its type, with proficiency. For any exception, correct its `attack_profiles` entry in the JSON and record why as a private note.
- **Private notes.** Use `--private-note "TEXT"`, at least four words, for working information that must never appear on a sheet, such as why a weapon uses another ability. It is stored in the JSON `private_notes`. Rendering and publishing stop if that wording is on the sheet. A reworded copy is not caught, so never retell one there.

## Rules for the notes file

1. Use the headings of [the template](../assets/templates/Character%20Notes%20Template.md) with the same wording, the same `#` level and in the same order: `# CHARACTER SUMMARY` and `# CHARACTER ABILITIES` are level 1, `### Attacks & Equipment` is level 3. Do not add, rename, merge or drop a heading. Headings are matched without regard to case.
2. Under `## Spells` use exactly the template's groups: `#### Cantrips`, `### Prepared Spells` and `### Unprepared Spells`. Under Prepared Spells and Unprepared Spells, group spells under `#### Level N` headings. Every spell is a `#####` heading.
3. The `Label:` lines under Character Summary are required, once each. Values that are not decided yet are `Pending`; values that do not apply are `None`. A heading with nothing under it holds the single line `None.`.
4. The title is `# ` followed by the character's name.
5. After each answer, update every notes section it affects, then record it under Questions and Answers and [save](#save-the-notes).
6. Questions and Answers is a short log, not a transcript. Each item is a bullet starting with `**Question**`, `**Player**`, `**Recorded**` or `**Default**`. A `**Player**` line quotes only words the player actually wrote. Anything chosen without an answer is a `**Default**` awaiting confirmation. Plain bullets are allowed for carry-forward notes, and `###` subheadings may group the log.

### Sections

- **Traits & Other Fields**: the personal details, one `Label: value` line each: Alignment, Personality Traits, Ideals, Bonds, Flaws, Appearance, Age, Height, Weight, Eyes, Skin, Hair, Allies & Organizations, Faction, Treasure, Additional Features & Traits. Leave out unused lines.
- **Character Summary** (`# CHARACTER SUMMARY`): `Current layout`; `Class` as class, level and subclass (`Ranger 3 (Hunter)` or `Fighter 5 (Champion) / Wizard 3`); `Race`; `Background`; `Hit Die` and `Final Ability Scores` (`Str 17, Dex 13, Con 15, Int 8, Wis 12, Cha 10`). Its `## Ability Score Calculation` subsection shows the arithmetic: `Base Ability Scores` gives the scores before any bonus and how they were set (`Str 15, Dex 13, Con 14, Int 8, Wis 12, Cha 10 (27-point buy)`). `Class Bonuses` (Ability Score Improvements and other class-level increases), `Ancestry Bonuses` (species) and `Background Bonuses` list each bonus with where it comes from (`Str +2 (Soldier background); Con +1 (Soldier background)`), or `None`. Short notes, such as which level 4 feat gave no increase, may follow the lines. Copy the final scores from the saved JSON. Never drop this provenance once recorded, since most score mistakes are found here.
- **Attacks & Equipment**: the [weapons](#save-the-notes), armor, equipment and coins.
- **Character Abilities** (`# CHARACTER ABILITIES`) groups the appendix sections that follow.
- **Racial Features**: species traits.
- **Background Features**: background features.
- **Class Features**: class and subclass features. Start subclass features with a `**Subclass name**` paragraph.
- **Spells**: the three spell groups described below.
- **Feats & Magic Items**: feats, including origin feats, and magic items with their properties.
- **Full Backstory**: the confirmed backstory in full, or `None.`.
- **Sources**: one citation per line: books for the species, class, subclass, background and feats, DM approvals, and the SRD notice when SRD text is used.
- **Questions and Answers**: the short log described in rule 6.

The sheets print the Character Abilities sections, Full Backstory and Sources in the appendices. From the summary they print only a closing `Ability score increases: ...` line (the class and background bonuses with their sources) at the end of the appendix Background box; base scores are never printed.

While creating a character, keep feature entries to a line each. Full rules text is added once the chosen layout has an appendix.

### Spells

- `#### Cantrips` lists every cantrip.
- `### Prepared Spells` lists every leveled spell the character has prepared, including spells a feature keeps always prepared (Magic Initiate, a subclass list, Paladin's Smite and similar). The prepared spells, minus the always-prepared ones, count against the class limit.
- `### Unprepared Spells` lists spells the character knows or owns but has not prepared, such as the rest of a Wizard's spellbook. Classes without a spellbook usually have `None.` here.
- Take the prepared-spell limit from `python3 scripts/dnd_api.py class-level CLASS LEVEL`, never from memory, and record it as the JSON `prepared_limit`. The JSON check fails when the counted prepared spells exceed it.
- Every spell entry has `Spell level:`, `Source:` and `Granted by:` lines (the template's spell example is only a placeholder), then the header line `School | Casting time | Range | Components | Duration`, any `Trigger:` line, then the rules text copied from `scripts/dnd_api.py` or the original source. Cantrips have `Spell level: Cantrip`; other spells have a level from 1 to 9, matching their `#### Level N` heading.
- `Source:` names where the rules text came from. `Granted by:` names what gives the character the spell: the class (`Wizard`, `Wizard spellbook`), subclass (`Evocation Savant (Evoker)`), species or lineage (`Rock Gnome`), background or feat (`Magic Initiate (Wizard), Sage background`). Appendices print it at the end of the entry.
- Other notes about a spell (free castings, swaps) go on lines after the spell text.

How the sheets use the groups:

| Layout | Spells printed |
|---|---|
| Default Modern, and the Modern base page of every layout | Cantrips and prepared spells only |
| Default Classic, and the Classic base page of every layout | Cantrips, prepared spells with the prepared circle filled, then unprepared spells with it empty |
| Fancy appendix | Cantrips and prepared spells only |
| Extended appendix | Cantrips, prepared spells, then unprepared spells in their own sections |
| Dynamic appendix | Every spell by level, prepared before unprepared within each level |


A filled spell group looks like this:

```markdown
### Prepared Spells

#### Level 1

##### Shield

Spell level: 1
Source: System Reference Document 5.2.1 (2024 rules)
Granted by: Magic Initiate (Wizard), Sage background

Abjuration | Reaction | Self | V, S | 1 round
Trigger: When you are hit by an attack roll or targeted by the Magic Missile spell.
An imperceptible barrier of magical force protects you. ...
```

## JSON companion

The companion is one JSON object. Every key marked required must be present, using `null` while it is pending or does not apply. Keys marked optional may be left out. Any key not listed here is rejected. The starting file is [Character Notes Template.json](../assets/templates/Character%20Notes%20Template.json).

Ability lists are in the order Strength, Dexterity, Constitution, Intelligence, Wisdom, Charisma. Skill lists use the Classic sheet order, Acrobatics through Survival.

| Key | Type | Required | Meaning |
|---|---|---|---|
| `name` | string or null | yes | Character name. Null until the player gives one. |
| `layout` | string | yes | Export layout: Default Classic, Default Modern, Extended, Extended Classic, Extended Modern, Fancy Classic, Fancy Modern, Dynamic Classic, Dynamic Modern, Christmas, Midnight Chimes, New Year Festivals, New Year New Life or Custom. The base-first order (for example Classic Fancy) is also accepted and stored style-first. |
| `edition` | string or null | yes | Rules edition, `2024` or `2014`. |
| `species` | string or null | yes | Species and lineage. |
| `cls` | string or null | yes | Class. |
| `sub` | string or null | yes | Subclass. |
| `level` | integer or null | yes | Class level. |
| `bg` | string or null | yes | Background. |
| `size` | string or null | yes | Size. |
| `speed` | string or null | yes | Walking speed, such as `30 ft.`. |
| `xp` | integer or null | yes | Experience points. |
| `scores` | list or null | yes | Six final ability scores. |
| `mods` | list or null | yes | Six ability modifiers. |
| `save_mods` | list or null | yes | Six saving throw modifiers. |
| `saves` | string or null | yes | Proficient saves as zero-based ability digits, such as `34` for Intelligence and Wisdom. |
| `skills` | list or null | yes | Proficient skill names. |
| `skill_mods` | list or null | yes | Eighteen skill modifiers. |
| `expertise` | list or null | yes | Skills with Expertise. |
| `pb` | integer or null | yes | Proficiency bonus. |
| `ac` | integer or null | yes | Armor Class. |
| `hp` | integer or null | yes | Hit point maximum. |
| `current_hp` | integer or null | yes | Current hit points. |
| `temp_hp` | integer or null | yes | Temporary hit points. |
| `hd` | string or null | yes | Hit Die size, such as `d6`. |
| `hd_spent` | integer or null | yes | Hit Dice spent. |
| `init` | integer or null | yes | Initiative modifier. |
| `passive` | integer or null | yes | Passive Perception. |
| `armor` | list or null | yes | Armor training codes: 12 shields, 13 light, 14 medium, 15 heavy. |
| `shield` | boolean or null | yes | Whether a shield is equipped. |
| `arms` | string or null | yes | Weapon proficiencies. |
| `tools` | string or null | yes | Tool proficiencies. |
| `langs` | string or null | yes | Languages. |
| `attacks` | list or null | yes | Attack rows as `[name, bonus, damage, notes]`. |
| `gear` | string or null | yes | Equipment. |
| `cp` | integer or null | yes | Copper pieces. |
| `sp` | integer or null | yes | Silver pieces. |
| `ep` | integer or null | yes | Electrum pieces. |
| `gp` | integer or null | yes | Gold pieces. |
| `pp` | integer or null | yes | Platinum pieces. |
| `attuned` | list or null | yes | Attuned items as `[name, active]` pairs. |
| `species_text` | string or null | yes | Species features summary. |
| `class_text` | string or null | yes | Class features summary. |
| `sub_text` | string or null | yes | Subclass features summary. |
| `bg_text` | string or null | yes | Background features summary. |
| `feat` | string or null | yes | Feats summary. |
| `casting` | string or null | yes | Spellcasting ability, or null for a character without spells. |
| `dc` | integer or null | yes | Spell save DC. |
| `attack` | integer or null | yes | Spell attack bonus. |
| `slots` | list or null | yes | Spell slot totals by level, starting at level 1. |
| `slots_used` | list or null | yes | Spell slots expended by level. |
| `cantrips` | list | yes | Cantrip names, the same as the notes' Cantrips group. |
| `prepared` | list | yes | Prepared leveled spell names, the same as the notes' Prepared Spells group. |
| `always_prepared` | list | yes | The prepared spells a feature keeps prepared; they do not count against `prepared_limit`. |
| `unprepared` | list | yes | Unprepared spell names, the same as the notes' Unprepared Spells group. |
| `prepared_limit` | integer or null | yes | Prepared spells (or spells known, 2014) from `dnd_api.py class-level`; null when the class prepares none. |
| `inspiration` | boolean or null | yes | Heroic Inspiration. |
| `death_saves` | list or null | yes | `[successes, failures]`. |
| `summary` | string or null | yes | Backstory summary for the base sheet. |
| `alignment` | string or null | yes | Alignment. |
| `player` | string or null | yes | Player name. |
| `traits` | string or null | yes | Personality traits. |
| `ideals` | string or null | yes | Ideals. |
| `bonds` | string or null | yes | Bonds. |
| `flaws` | string or null | yes | Flaws. |
| `appearance` | string or null | yes | Appearance. |
| `age` | string or null | yes | Age. |
| `height` | string or null | yes | Height. |
| `weight` | string or null | yes | Weight. |
| `eyes` | string or null | yes | Eyes. |
| `skin` | string or null | yes | Skin. |
| `hair` | string or null | yes | Hair. |
| `allies` | string or null | yes | Allies and organizations. |
| `faction` | string or null | yes | Faction name. |
| `faction_notes` | string or null | yes | Faction notes. |
| `treasure` | string or null | yes | Treasure. |
| `extra_features` | string or null | yes | Additional features and traits. |
| `ability_score_history` | object | no | Base scores and cited increases; when present the calculator owns `scores`. |
| `calculation_inputs` | object | no | Confirmed rule inputs; when present the calculator owns the derived totals. |
| `spellcasting_modifier` | integer or null | no | Spellcasting ability modifier, written by the calculator. |
| `hit_dice_total` | string or null | no | Hit Dice total, written by the calculator. |
| `hit_dice_remaining` | string or null | no | Hit Dice remaining, written by the calculator. |
| `pending` | list | no | Open decisions that block a final sheet. |
| `reviewed_pdf_fields` | object | no | Approved widget values by layout, kept for re-rendering. |
| `declined_pdf_fields` | object | no | Optional PDF fields the player declined, by layout, with the player's quoted answer. |
| `private_notes` | list | no | Working notes that must never appear on a sheet. Written by `--private-note`. |
| `saved_from_notes` | object | no | What the last save read from the notes, used to recognize manual edits. Never edit it. |
