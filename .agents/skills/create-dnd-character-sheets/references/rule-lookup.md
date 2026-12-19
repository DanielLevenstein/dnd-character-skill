# Rule lookup

Use the edition and source defaults in [References](../SKILL.md#references). Ask about the campaign’s edition or source restrictions when a conflict affects a choice. Check eligible options against the relevant rulebook or DM ruling and record selections once the player confirms or delegates them.

### D&D 5e API (2024 and 2014 SRD)

Look up spells and SRD catalog entries with `scripts/dnd_api.py`, which calls `https://www.dnd5eapi.co/api/2024`, or `https://www.dnd5eapi.co/api/2014` with `--edition 2014`. See [Spell text comes from a source](#spell-text-comes-from-a-source-never-from-memory) for the commands and for what to do when the API lacks an entry or is blocked. The API covers the 2024 SRD 5.2.1 only: 339 spells, 9 species, 4 backgrounds (Acolyte, Criminal, Sage, Soldier), 12 classes with one subclass each, and the SRD feats, equipment and conditions. The 2014 API covers SRD 5.1 only: 319 spells, races and subraces (`list species` maps to them), one background (Acolyte) and one subclass per class, and it leaves out Reaction triggers. Check the Player's Handbook links below for everything else.

### 2024 rules

- [2024 *Player’s Handbook*](https://www.dndbeyond.com/sources/dnd/phb-2024) for character creation, including options beyond the public Basic Rules.
- [2024 *Dungeon Master’s Guide*](https://www.dndbeyond.com/sources/dnd/dmg-2024) for magic item lookup when the campaign grants access.
- [2025 *Monster Manual*](https://www.dndbeyond.com/sources/dnd/mm-2024) for creature stat blocks when the character needs them.
- [2024 D&D Basic Rules — Creating a Character](https://www.dndbeyond.com/sources/dnd/br-2024/creating-a-character)
- [2024 D&D Basic Rules — Character Classes](https://www.dndbeyond.com/sources/dnd/br-2024/character-classes)
- [2024 D&D Basic Rules — Character Origins](https://www.dndbeyond.com/sources/dnd/br-2024/character-origins) for species traits, backgrounds, ability score increases, and proficiencies.
- [2024 D&D Basic Rules — Feats](https://www.dndbeyond.com/sources/dnd/br-2024/feats) for feat effects and prerequisites, including Origin Feats, Fighting Styles, and Epic Boons.
- [2024 D&D Basic Rules — Equipment](https://www.dndbeyond.com/sources/dnd/br-2024/equipment) for armor, weapons, weapon mastery, tools, and gear.
- [2024 D&D Basic Rules — Spells](https://www.dndbeyond.com/sources/dnd/br-2024/spells) for general casting rules. Check Character Classes for class-specific spell progression.
- [2024 D&D Basic Rules — Spell Descriptions](https://www.dndbeyond.com/sources/dnd/br-2024/spell-descriptions) for individual spell effects.
- [2024 D&D Basic Rules — Rules Glossary](https://www.dndbeyond.com/sources/dnd/br-2024/rules-glossary) for conditions, actions, and other defined mechanics.

### 2014 rules and SRD fallback

- [2014 D&D Basic Rules index](https://www.dndbeyond.com/sources/dnd/basic-rules-2014) for character creation and mechanics in the original fifth-edition ruleset.
- [Official SRD downloads](https://www.dndbeyond.com/srd) for an additional baseline reference. Use SRD 5.1 for 2014 or SRD 5.2.1 for 2024.

### Homebrew Rules

In chat, use DM rulings the player supplies in the conversation or attaches as files. Check `input/uploads/` for house rules and homebrew supplied by the player. Apply confirmed campaign overrides within their stated scope. If approval, edition, or precedence is unclear, ask before using the disputed mechanic.

### Expansions

When a player names an expansion book or option, use the name and edition to identify the specific rule you need. Check relevant materials already in the conversation or in `input/uploads/`, then look for the exact option in accessible publisher sources, official previews, or errata. Verify the mechanics and source location where available. For legacy options used with revised rules, verify edition compatibility and campaign approval. Use the revised version of an option when one exists unless the campaign specifies otherwise.

Use remembered details as search leads. If the needed mechanic is still unverified, ask only for the relevant rule detail, a short excerpt, or a DM ruling. Keep only the affected choices or values pending and continue with the rest of the character. Offer a verified alternative if it helps the player move forward, and use it only if they accept or delegate that choice.

Keep enough provenance to check each choice and derived value. Summarize rules in your own words and cite the relevant location.

### Third-party options

Preserve named choices even when an API lookup fails. Check existing approvals and obtain permission before consulting a third-party rulebook. Search by name, spelling variants, publisher and edition. Verify against the original publication, approved source text or a campaign ruling within its scope. Search snippets alone cannot establish mechanics. For third-party spells use the approved original text and the character's edition. Never import another edition's wording. If verification fails, retain the entry, request the missing detail and mark only dependent mechanics pending.

Before recalculating, distinguish a chosen improvement from a feat's own increase, equipment modifiers and temporary effects. Record each grant, source, duration or condition and whether the imported total already includes it. Do not apply an increase twice or treat a contemplated choice as confirmed. Recalculate from confirmed inputs and compare affected totals against the saved sheet.

## Spell text comes from a source, never from memory

Never write a spell's text, level, school, casting time, range, components or duration from memory, and never paraphrase it. Get every spell from the D&D 5e API with `python3 scripts/dnd_api.py spell "Name" "Other Name"` (add `--json` for structured fields). It uses the 2024 rules by default. For a 2014 character, put `--edition 2014` before the command; never mix editions on one character. It prints each entry in the Character Notes format, `Spell level:`, `Source:`, the header line with the casting time already mapped to the allowed list, any trigger on a `Trigger:` line, then the text. Copy that output unchanged. Put character-specific notes, such as an Eldritch Invocation's effect or free castings, on separate lines after the spell text. Use `python3 scripts/dnd_api.py class-spells CLASS --level N` to list the spells a class can choose, and `list` or `get` for species, classes, subclasses, backgrounds, feats, skills and alignments. Skip the disk cache.

The `Source:` line names the edition the text came from. There is no automatic fallback between editions, because the 2014 and 2024 texts differ. A spell missing from the character's edition is handled like any other missing spell below, never filled with the other edition's text. With `--edition 2014`, the API leaves out Reaction triggers. The script then prints `TRIGGER MISSING` and leaves out the `Trigger:` line, so the sheet scripts reject the spell until you copy the trigger from the original source (SRD 5.1 or the 2014 Player's Handbook).

The 2024 API serves only the 2024 System Reference Document (SRD 5.2.1), and the 2014 API only SRD 5.1. Options printed only in the Player's Handbook or a supplement, such as Toll the Dead, Xanathar's Guide spells, the Archfey patron or the Charlatan background, are not in it, and the script reports `NOT IN API`. If a spell is not in the API, or API calls are blocked (`API UNREACHABLE`), a web search is acceptable, but the spell text must be copied from the original source: the publisher's page for the book that prints it (for example the [2024 Basic Rules spell descriptions](https://www.dndbeyond.com/sources/dnd/br-2024/spell-descriptions) or the D&D Beyond page of the Player's Handbook or supplement), or the official SRD. Never use your memory, a paraphrase, a search-result summary or a fan wiki as the text. Map the source's casting time onto the allowed list yourself and put any trigger on a `Trigger:` line. If no original source is reachable, mark the spell's text as pending, tell the player which spells are missing and ask for the text or a source, and carry on with the rest of the character.

Before writing full feature text, check relevant uploaded rules and `output/.cache/rules-text.md`. Reuse saved text and store new approved entries in the cache. Keep entries from non-SRD books out of any public copy of the repository.
