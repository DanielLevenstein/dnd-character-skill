# JSON companion

Start with [the blank object](../../assets/templates/Character%20Notes%20Template.json) in memory. Preserve keys, use null for unknown scalar values and empty lists for empty spell groups. Keep zero distinct from unknown. Add only supported fields. Refresh player edits before [calculating](../character-data.md#calculate-after-each-answer). Use numbers for numeric fields.

| Keys | Meaning and format |
| --- | --- |
| `name`, `layout`, `edition` | Match the notes title. Use the [chosen layout](../export/core.md#first-draft) and edition string 2014 or 2024. |
| `species`, `cls`, `sub`, `level`, `bg`, `size`, `speed`, `xp` | Species, class, subclass, level, background, size, walking speed with units and XP |
| `scores`, `mods`, `save_mods`, `saves` | STR DEX CON INT WIS CHA order. Proficient saves use a zero-based digit string such as `34`. |
| `skills`, `expertise`, `skill_mods` | Two lists of names and 18 modifiers in Classic order from Acrobatics through Survival |
| `pb`, `ac`, `init`, `passive` | Proficiency bonus, armor class, initiative, passive Perception |
| `hp`, `current_hp`, `temp_hp`, `hd`, `hd_spent`, `inspiration`, `death_saves` | Maximum, current and temporary HP, die size such as d8, dice spent, boolean inspiration, [successes, failures] |
| `armor`, `shield`, `arms`, `tools`, `langs` | Training codes 12 shields, 13 light, 14 medium, 15 heavy. Equipped shield boolean, weapon and tool proficiencies, languages |
| `attacks`, `gear`, `attuned` | Rows [name, bonus or DC, damage, notes], equipment text, pairs [item, active] |
| `cp`, `sp`, `ep`, `gp`, `pp` | Separate integer balances |
| `species_text`, `class_text`, `sub_text`, `bg_text`, `feat` | Base feature summaries |
| `casting`, `dc`, `attack`, `slots`, `slots_used` | Ability, save DC, attack bonus, total and spent slot lists starting at level 1 |
| `cantrips`, `prepared`, `always_prepared`, `unprepared`, `prepared_limit` | Match [notes groups](character-notes.md#spells). Exclude always-prepared spells from the counted limit. |
| `summary`, `alignment`, `player`, `traits`, `ideals`, `bonds`, `flaws` | Backstory summary and personal fields |
| `appearance`, `age`, `height`, `weight`, `eyes`, `skin`, `hair` | Appearance and physical details |
| `allies`, `faction`, `faction_notes`, `treasure`, `extra_features` | Background page text |
| `ability_score_history`, `calculation_inputs` | Optional cited grants and confirmed inputs. Calculator owns resulting scores and totals including `spellcasting_modifier`, `hit_dice_total` and `hit_dice_remaining`. |
| `pending`, `reviewed_pdf_fields`, `declined_pdf_fields` | Optional blockers, approved widgets by layout and declined widgets by layout with player quotes |
