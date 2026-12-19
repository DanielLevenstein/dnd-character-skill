# Character notes

## Running character notes

Once named, keep one file at `output/character_notes/$CHARACTER_NAME.md`. Read it before each change. Load the [blank companion](../../assets/templates/Character%20Notes%20Template.json) into memory and refresh it from player edits. Record each answer or batch, [calculate once](../character-data.md#calculate-after-each-answer), then update every affected section before asking the next question. Verify [each grant](../character-data.md#trace-ability-score-increases) and explain base scores and increases with sources on request. [Preserve imported final scores](../character-data.md#imported-final-ability-scores) when the breakdown is unknown.

Log explicit skips and identify the source of any imported answer. Never invent player quotes. Before any export, reconcile the entire record. Read base values from JSON and appendix prose from the notes, never from the log. Keep spell metadata and one sourced sentence during creation. Expand to complete text before an appendix export.

Follow the [file rules](../file-versioning.md). Keep the [JSON companion](companion-json.md) in model context. Check imported notes manually against the Word field order.

## Rules for the notes file

1. Use the headings of [the template](../../assets/templates/Character%20Notes%20Template.md) with the same wording, the same `#` level and in the same order: `# CHARACTER SUMMARY` and `# CHARACTER ABILITIES` are level 1, `### Attacks & Equipment` is level 3. Do not add, rename, merge or drop a heading. Headings are matched without regard to case.
2. Under `## Spells` use exactly the template's groups: `#### Cantrips`, `### Prepared Spells` and `### Unprepared Spells`. Under Prepared Spells and Unprepared Spells, group spells under `#### Level N` headings. Every spell is a `#####` heading.
3. The `Label:` lines under Character Summary are required, once each. Values that are not decided yet are `Pending`; values that do not apply are `None`. A heading with nothing under it holds the single line `None.`.
4. The title is `# ` followed by the character's name, the same as the JSON `name`.
5. After each answer, update the JSON first, then every notes section the answer affects, before recording it under Questions and Answers. Run the check before rendering any sheet.
6. Questions and Answers is a short log, not a transcript. Each item is a bullet starting with `**Question**`, `**Player**`, `**Recorded**` or `**Default**`. A `**Player**` line quotes only words the player actually wrote. Anything chosen without an answer is a `**Default**` awaiting confirmation. Plain bullets are allowed for carry-forward notes, and `###` subheadings may group the log.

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

Use the class table for cantrip counts and 2014 spells known too. Ask which spells to prepare. Include feature-granted always-prepared spells in both `prepared` and `always_prepared`. Record free castings per rest and show each as a slot of the spell’s level, even when there are no class slots. Follow [spell sources](../rule-lookup.md#spell-text-comes-from-a-source-never-from-memory) for text and triggers.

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
