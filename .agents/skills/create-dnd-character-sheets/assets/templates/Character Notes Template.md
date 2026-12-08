# Character Name

Rules edition: 2024 fifth edition

## Character Sheet Format

- Layout: Default (chosen at the end of Stage 4)
- Output: PDF
- Base: Modern

## Character data

Keep the JSON block synchronized with the confirmed notes. Use numbers for numeric statistics. Replace `null` with a confirmed value when available. Omit fields that do not apply. The order for scores and saves is Strength, Dexterity, Constitution, Intelligence, Wisdom, Charisma. The order for skill modifiers is the order printed on the Classic sheet, from Acrobatics through Survival.

```json
{
  "name": "Character Name",
  "layout": "Default Modern",
  "species": null,
  "cls": null,
  "sub": null,
  "level": null,
  "bg": null,
  "scores": null,
  "save_mods": null,
  "skill_mods": null,
  "saves": null,
  "skills": null,
  "pb": null,
  "ac": null,
  "hp": null,
  "current_hp": null,
  "speed": null,
  "size": null,
  "init": null,
  "passive": null,
  "xp": null,
  "hd": null,
  "langs": null,
  "arms": null,
  "tools": null,
  "gear": null,
  "gp": null,
  "summary": null
}
```

`saves` records zero-based indices of proficient saving throws as a string (for example, `"02"` for Strength and Constitution). `skills` is a list of proficient skill names. `attacks` is an array of rows with name, attack bonus or DC, damage, and notes. For spellcasters, add `casting` (ability name), `dc`, `attack`, and `slots` (totals from first level upward).

## Questions and answers

Add each stage's questions and the player's answers here as they arrive, including explicit skips and open questions. Keep this one running log for the whole creation.

### Stage 1 Concept and campaign rules

## Features

Record the applicable species, class, subclass, background, and feat features and their mechanics.

## Spellcasting

For each spell, add an explicit `Spell level: Cantrip` or `Spell level: <1-9>` line immediately under its heading. Do not rely on group headings or spell text to infer a spell's level. Then record its casting time, range, components, duration, and full description. Add a separate `Source: <book or approved reference, page or URL if available>` line under that spell heading. Repeat the source under each spell it supports. The PDF collects these citations in its Sources section. Group spell headings under **Cantrips** and **Level 1 spells**, and continue by level. For a noncaster, record “No spellcasting, spells, or spell slots.”

## Full Backstory

Record the approved full backstory here. Keep a shorter table-ready version in JSON `summary` when available.

## Sources

Record the approved source references.
