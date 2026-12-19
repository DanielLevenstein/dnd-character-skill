# Character data

Use this reference to check the information relevant to the player’s request. Gather choices through the guided conversation, using the player’s existing answers and files. Leave unconfirmed selections open and calculate values the rules determine from confirmed inputs.

## Input datasets

| Dataset | Collect |
| --- | --- |
| Campaign | Edition, campaign name if relevant, approved books and homebrew revisions, starting level or target level, advancement method and XP when tracked, ability generation method, HP method, starting gear or wealth rules, optional rules. |
| Character and progression | Name, race or species, background, class and ordered class levels for a multiclass build, subclasses when available, ability assignment or recorded rolls, advancement choices, feats, languages, skill and tool choices, expertise and other class options. |
| Loadout | Starting package or purchases, equipped armor and shield, weapons, inventory, currency, magic items and attunement when applicable. |
| Spellcasting | Cantrips, spells known and prepared or spellbook entries as applicable, spell choices and their granting sources, and any selections needed for special casting features. |
| Existing state and presentation | Existing sheet and live trackers for updates, optional alignment and character notes, desired format and template if supplied. |

Use the recorded rolls or actual authorized generation method. Record which scores are base scores and which already include adjustments. Distinguish player selections, granted features, computed values, and current play state.

## Output checklist

| Section | Record or calculate |
| --- | --- |
| Identity | Name, edition, race or species, background, class levels and subclasses, total level, XP if tracked, and alignment if chosen. |
| Abilities | Strength, Dexterity, Constitution, Intelligence, Wisdom, and Charisma scores and modifiers. Include all six saving throw bonuses and all 18 standard skill bonuses with proficiency and expertise where applicable. Include passive Perception and any additional passive scores used by the campaign. |
| Combat and movement | Proficiency bonus, initiative modifier, size, speeds by movement type, armor class with current loadout and source, max HP, total Hit Dice by die type, and relevant senses, resistances, immunities, or vulnerabilities. |
| Attacks | For each included weapon or damage cantrip, record attack bonus or save DC, damage dice and modifiers, damage type, range or reach, and relevant properties or effects. Include weapon mastery where the rules grant it. |
| Features and inventory | Class and subclass features, ancestry traits, background benefits, feats, languages, armor, weapon and tool proficiencies or training, gear, currency, attunement, and limited-use features with their limits and recharge. |
| Spellcasting, when applicable | Casting ability, spell attack bonus, and save DC per granting source as applicable. List cantrips and spells with level and casting status, slots by level, Pact Magic where applicable, and other casting or recharge limits. |
| Trackers | Current and temporary HP, available or spent Hit Dice, death saves, inspiration, and used slots and feature uses as applicable. Keep tracker state separate from capacity. |
| Provenance | Record edition, book and section or URL, and homebrew filename and revision for consequential mechanics. In a requested draft, mark unresolved required fields and dependent values as pending. Leave skipped optional fields blank. |

For multiclass builds, verify prerequisites and order-dependent starting proficiencies, calculate proficiency from total level, and check how each spellcasting feature contributes to slots and spell selection.

## Calculate after each answer

Keep the confirmed choices and rule inputs in model context. Use a [private temp copy](file-management.md#sheet-tools) for this step. Read the result into memory and remove the temp copy before the next question.

```sh
python3 scripts/calculate_character_data.py "TEMP/Character Notes.json"
```

The script updates only that JSON file. It refreshes calculated values from their inputs and leaves dependent values pending while inputs are missing. Use the computed values in the PDF field draft. Record current HP, temporary HP, spent Hit Dice, and expended spell slots as play state. Apply the full-HP starting rule only when creating a new character.

Use the template's `calculation_inputs` object for new characters. For older sheets, retain the recorded values until their underlying inputs have been verified and added. For each group below, leave the group `null` until the relevant rule and choices are confirmed. Use `{}` when the confirmed standard formula needs no extra inputs. Bonuses in these entries are effects from confirmed sources, not final totals.

| Input | Confirmed values to record |
| --- | --- |
| Level and scores | Use `level` for a single class or `class_levels` for a list of confirmed class levels. Use `null` inside a partial list. Use the [ability score history](#trace-ability-score-increases) to calculate final scores and modifiers. The script computes proficiency bonus from total level. |
| `saving_throws` | Record the proficient save indices in `saves`. An optional `bonuses` object uses full lowercase ability names. |
| `skill_checks` | Record proficient skill names in `skills`. Use `expertise` for the subset with doubled proficiency and `half_proficiency` when the confirmed feature applies to untrained checks. Optional `bonuses` use lowercase skill names with underscores. |
| `initiative`, `passive_perception` | Initiative accepts `proficiency` (`none`, `half`, `full`, or `double`), `extra_abilities`, and a flat `bonus`. Passive Perception uses the Perception check modifier and accepts its own `bonus` for verified effects on the passive score. |
| `armor_class` | Supply the chosen formula's `base` and whether it includes `dexterity`. Supply `dexterity_cap` for capped armor, `extra_abilities` for additional ability modifiers, and `bonus` for confirmed feature bonuses. If the formula can use a shield, supply `shield_bonus` and set `shield` to the confirmed equipped state. |
| `hit_points` | Supply `die_values`, one confirmed die result or fixed value per level, including the first-level die maximum. Optional `per_level_bonus` and `bonus` capture verified additional effects. A partial list leaves maximum HP pending. Set `hd` to the single Hit Die type when applicable. |
| `spellcasting` | Record the full ability name in `casting`. Optional `attack_bonus` and `dc_bonus` capture verified bonuses for the source that fills the base PDF's spellcasting fields. Keep any other sources with their associated spells. |
| `spell_slots` | Supply the approved slot table's `rows` as an object keyed by level, with integer counts ordered from first level upward. Supply `level` when the rule uses a different confirmed level, such as an effective multiclass caster level. Keep Pact Magic distinct when the character has both tracks. |
| `attack_profiles` | Supply a row per attack with `name`, `ability`, `proficiency` (`none`, `half`, `full`, or `double`), `dice`, and `damage_type`. Apply confirmed `attack_bonus`, `damage_bonus`, and `add_ability_to_damage` when applicable. Set `save_dc` for an entry using the standard save DC formula. Put conditional mechanics in `notes`. Set `grip` to `one_handed` or `two_handed` when recording a grip-specific attack. |
| `walking_speed` | Supply `base` in feet and any confirmed flat `bonus` in feet. Record other movement modes with their rules in the notes. |

Check standard inputs and formulas against the approved edition. [2024 character creation](https://www.dndbeyond.com/sources/dnd/br-2024/creating-a-character) · [2024 ability checks and proficiency](https://www.dndbeyond.com/sources/dnd/br-2024/playing-the-game) · [2014 ability checks](https://www.dndbeyond.com/sources/dnd/basic-rules-2014/using-ability-scores)

### Record attacks with more than one damage value

Record each confirmed attack mode separately, with its own damage and any mode-specific bonuses. For example, a versatile longsword can have one profile with `grip: "one_handed"` and another with `grip: "two_handed"`. The PDF labels the rows `Longsword (1H)` and `Longsword (2H)`. Keep one longsword in inventory. If the player wants just one grip or the available rows are limited, confirm which grip to display before finalizing. Keep extra Classic entries in **Attacks & Spellcasting** and confirm which attacks should occupy the main rows if needed. [2024 equipment](https://www.dndbeyond.com/sources/dnd/br-2024/equipment) · [2014 equipment](https://www.dndbeyond.com/sources/dnd/basic-rules-2014/equipment)

## Trace ability score increases

In the JSON companion, record `ability_score_history.base_scores` in Strength, Dexterity, Constitution, Intelligence, Wisdom, Charisma order before applying increases. Add one `increases` entry per affected ability and grant. Use the full lowercase `ability` name, positive integer `amount`, named `source`, and precise `reference`. A reference can be a book and section, an approved rules URL, or the saved note or ruling that confirms the change. Use `level` when the character level at which the change applies is known.

For a worked example, see [Barbra’s two background increases](record/ability-score-example.json). Use the player’s own scores and sources.

Use `null` for unassigned base scores or an unconfirmed list of increases. Use an empty list when the player has confirmed there are no increases. Record the actual amount applied under each grant's rules. Add new entries as the player advances and retain earlier entries. The calculator writes the final `scores` and recomputes dependent totals.

### Imported final ability scores

When an imported sheet shows only final ability scores, record them in `scores` as the confirmed baseline and cite the sheet in the notes. A campaign-wide ability generation method can be recorded even if the character’s original allocation is unknown. Apply the point-buy budget when assigning base scores or auditing a verified breakdown.

For this import, omit `ability_score_history` from the JSON companion until the inputs needed to reproduce the scores are verified. A template history with null inputs makes the calculator treat the final scores as pending. Record any individually confirmed grants in the notes, and do not apply them again if the sheet already includes them. If a new grant is confirmed, apply it to the imported score and log the adjustment and its source in the notes.

Ask for the original allocation only when the player requests a rebuild, an audit needs it, or the requested change depends on it. If a purported breakdown conflicts with the imported final scores or the campaign method, keep the final scores for the current revision and flag the discrepancy when relevant.

When a score needs clarification, start with the value shown and ask whether it already includes the named increase. During a point-buy review, ask which score the player wants to prioritize. If the confirmed allocation goes over budget, explain how many points need to move and let the player choose where they come from.

> I see Dexterity is 15 on your sheet. Does that include your Charlatan bonus, or was 15 the score you bought? If you want Dexterity to start at 15 before the bonus and the allocation exceeds your budget, which other scores would you like to take points from?

## Record confirmed base ability scores

During creation, once the character has a name, start the notes and load the blank companion into memory as described under [Running character notes](record/character-notes.md#running-character-notes). Record base scores directly in that working companion, including a partial set if the player is still assigning them. For an existing published character, use the working copy selected by the [versioning workflow](file-versioning.md). From the skill directory run `python3 scripts/calculate_character_data.py "PATH/TO/COMPANION.json" --base-score dexterity 14`, substituting the player's ability and value. Repeat the flag in the same command for a batch. The command performs the edit and calculation together and prints the base scores and changed totals. Use those values to update the affected notes and log, then continue with the next relevant question. Leave unresolved increases and dependent totals pending. Skip creation questions, rule lookups and export steps unrelated to the correction. For a changed grant or an imported final score, follow the [ability history instructions](character-data.md#trace-ability-score-increases).
