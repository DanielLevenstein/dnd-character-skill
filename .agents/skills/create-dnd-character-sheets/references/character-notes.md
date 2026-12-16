# Character notes

The blank notes file is [Character Notes Template.md](../assets/templates/Character%20Notes%20Template.md): only the headings and summary lines, with no instructions. This file holds the rules for filling it and the JSON companion's keys.

Every character has two internal files, written and read by the model. Players see the sheets made from them, never these files.

- `.json/$CHARACTER_NAME Character Notes_N.json`, the JSON companion, holds every value printed on the base Classic or Modern sheet: identity, scores, combat, proficiencies, attacks, equipment, spell slots, play-state trackers and personal details. The fill script reads base-sheet fields only from here. Its keys are listed under [JSON companion](#json-companion).
- `$CHARACTER_NAME Character Notes_N.md`, the notes, follows the field order of the Word Extended template, with Traits & Other Fields in place of the base document's Traits: a readable summary of the base-sheet fields, then the appendix content (the Fancy and Dynamic Character Abilities pages and the Extended appendix), Sources and the questions and answers log.

**The JSON is always the source of truth.** Where the notes repeat a JSON value (Traits & Other Fields, the Character Summary, Attacks & Equipment), they are a copy for reading and a cross-check. When the two disagree, the notes are stale: fix the notes, or fix the JSON from the player's confirmed answers, but never copy a value from the notes into the JSON.

No code checks the notes: they are written by a model or come from another source, so the template is a layout to follow, not a format the scripts enforce.

## Rules for the notes file

1. Use the headings of [the template](../assets/templates/Character%20Notes%20Template.md) with the same wording, the same `#` level and in the same order: `# CHARACTER SUMMARY` and `# CHARACTER ABILITIES` are level 1, `### Attacks & Equipment` is level 3. Do not add, rename, merge or drop a heading. Headings are matched without regard to case.
2. Under `## Spells` use exactly the template's groups: `#### Cantrips`, `### Prepared Spells` and `### Unprepared Spells`. Under Prepared Spells and Unprepared Spells, group spells under `#### Level N` headings. Every spell is a `#####` heading.
3. The `Label:` lines under Character Summary are required, once each. Values that are not decided yet are `Pending`; values that do not apply are `None`. A heading with nothing under it holds the single line `None.`.
4. The title is `# ` followed by the character's name, the same as the JSON `name`.
5. After each answer, update the JSON first, then every notes section the answer affects, before recording it under Questions and Answers. Run the check before rendering any sheet.
6. Questions and Answers is a short log, not a transcript. Each item is a bullet starting with `**Question**`, `**Player**`, `**Recorded**` or `**Default**`. A `**Player**` line quotes only words the player actually wrote. Anything chosen without an answer is a `**Default**` awaiting confirmation. Plain bullets are allowed for carry-forward notes, and `###` subheadings may group the log.
7. Model Notes holds every note that is for you, not for the sheet: where a value came from (a photo, handwriting, a struck-through line), what is unconfirmed or still to look up, and what to ask the player or DM. One line per note, `- Entry: note`, where `Entry` is the entry's name as the sheet prints it (`- Love Bites: added by hand at level 8; source unconfirmed.`). Keep the same notes in the JSON `model_notes` list. Write the entry itself everywhere else (feature text, spell lists, Feats & Magic Items) without the note: `Love Bites: a third-party feat.`, not `Love Bites (handwritten): ...`. No script prints this section or key on a sheet. Remove a note once it is settled, and record the answer under Questions and Answers.
8. Keep every line break visible in Markdown: Markdown viewers join two lines that have no blank line between them. Put a blank line between paragraphs, between `Label: value` lines and between feature entries; headings, list items (`- `), tables and fenced blocks need none. `scripts/sheet_text.py` `spaced_markdown()` does this, and `revise_character_notes.py` applies it when it saves notes. Exports drop the blank lines again (Daniel): PDF text boxes get one line per entry or paragraph (`break_text()`), and Word gets one paragraph per entry (see [file management](file-management.md)). In a sheet text box, start each named entry (`Hex Warrior: ...`) on its own line and keep paragraphs to a few sentences.

### Sections

- **Traits & Other Fields**: a copy of the JSON's personal fields, one `Label: value` line each: Alignment, Personality Traits, Ideals, Bonds, Flaws, Appearance, Age, Height, Weight, Eyes, Skin, Hair, Allies & Organizations, Faction, Treasure, Additional Features & Traits. Leave out a line the JSON doesn't have.
- **Character Summary** (`# CHARACTER SUMMARY`): `Class` (class, level and subclass), `Race` and `Background`, which must name the JSON `species` and `bg`; `Hit Die` and `Final Ability Scores` (`Str 17, Dex 13, Con 15, Int 8, Wis 12, Cha 10`). Its `## Ability Score Calculation` subsection shows the arithmetic: `Base Ability Scores` gives the scores before any bonus and how they were set (`Str 15, Dex 13, Con 14, Int 8, Wis 12, Cha 10 (27-point buy)`). `Class Bonuses` (Ability Score Improvements and other class-level increases), `Ancestry Bonuses` (species) and `Background Bonuses` list each bonus with where it comes from (`Str +2 (Soldier background); Con +1 (Soldier background)`), or `None`. Short notes, such as which level 4 feat gave no increase, may follow the lines. Check by hand that the final scores match the JSON `scores` and that the base scores plus every bonus add up to them; if not, the notes are stale. Never drop this provenance once recorded, since most score mistakes are found here.
- **Attacks & Equipment**: one `- Name: +N to hit, damage; notes` line per JSON attack, then `Equipment:` and `Coins:` lines, all copied from the JSON.
- **Character Abilities** (`# CHARACTER ABILITIES`) groups the appendix sections that follow.
- **Racial Features**: species traits.
- **Background Features**: background features.
- **Class Features**: class and subclass features. Start subclass features with a `**Subclass name**` paragraph.
- **Spells**: the three spell groups described below.
- **Feats & Magic Items**: feats, including origin feats, and magic items with their properties.
- **Full Backstory**: the confirmed backstory in full, or `None.`.
- **Sources**: one citation per line: books for the species, class, subclass, background and feats, DM approvals, and the SRD notice when SRD text is used.
- **Model Notes**: the notes described in rule 7, or `None.`.
- **Questions and Answers**: the short log described in rule 6.

The sheets print the Character Abilities sections, Full Backstory and Sources in the appendices. From the summary they print only a closing `Ability score increases: ...` line (the class and background bonuses with their sources) at the end of the appendix Background box; base scores are never printed.

While creating a character, keep feature entries to a line each. Full rules text is added once the chosen layout has an appendix.

### Spells

- `#### Cantrips` lists every cantrip.
- `### Prepared Spells` lists every leveled spell the character has prepared, including spells a feature keeps always prepared (Magic Initiate, a subclass list, Paladin's Smite and similar). The prepared spells, minus the always-prepared ones, count against the class limit.
- `### Unprepared Spells` lists spells the character knows or owns but has not prepared, such as the rest of a Wizard's spellbook. Classes without a spellbook usually have `None.` here.
- Take the prepared-spell limit from `python3 scripts/dnd_api.py class-level CLASS LEVEL`, never from memory, and record it as the JSON `prepared_limit`. The JSON check fails when the counted prepared spells exceed it. Keep the groups the same as the JSON `cantrips`, `prepared` and `unprepared` lists.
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
| `name` | string | yes | Character name, the same as the notes title. |
| `layout` | string | yes | Export layout: Default Classic, Default Modern, Extended, Extended Classic, Extended Modern, Fancy Classic, Fancy Modern, Dynamic Classic, Dynamic Modern, Default Christmas or Custom. The base-first order (for example Classic Fancy) is also accepted and stored style-first. |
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
| `model_notes` | list | no | Notes for the model only, as `{"about": entry name, "note": text}` objects; the same notes as the Model Notes section. Never printed on a sheet. |
