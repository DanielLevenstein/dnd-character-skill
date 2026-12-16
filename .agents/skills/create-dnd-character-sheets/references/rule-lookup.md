# Rule lookup

Use the edition and source defaults in [References](../SKILL.md#references). Ask about the campaign’s edition or source restrictions when a conflict affects a choice. Check eligible options against the relevant rulebook or DM ruling and record selections once the player confirms or delegates them.

### D&D 5e API (2024 and 2014 SRD)

Look up spells and SRD catalog entries with `scripts/dnd_api.py`, which calls `https://www.dnd5eapi.co/api/2024`, or `https://www.dnd5eapi.co/api/2014` with `--edition 2014`. See [Spell text comes from a source](../SKILL.md#spell-text-comes-from-a-source-never-from-memory) for the commands and for what to do when the API lacks an entry or is blocked. The API covers the 2024 SRD 5.2.1 only: 339 spells, 9 species, 4 backgrounds (Acolyte, Criminal, Sage, Soldier), 12 classes with one subclass each, and the SRD feats, equipment and conditions. The 2014 API covers SRD 5.1 only: 319 spells, races and subraces (`list species` maps to them), one background (Acolyte) and one subclass per class, and it leaves out Reaction triggers. Check the Player's Handbook links below for everything else.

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

Use DM rulings supplied in chat. Read attached rulings from their [stored originals](file-management.md#originals) in `input/uploads/`. In a standalone project, read `input/rules/house-rules.md` and look in `input/rules/homebrew/`. Apply confirmed campaign overrides within their stated scope. If approval, edition, or precedence is unclear, ask before using the disputed mechanic.

### Expansions

When a player names an expansion book or option, use the name and edition to identify the specific rule you need. Check relevant materials already in the conversation or in `input/rules/rulebooks/`, then look for the exact option in accessible publisher sources, official previews, or errata. Verify the mechanics and source location where available. For legacy options used with revised rules, verify edition compatibility and campaign approval. Use the revised version of an option when one exists unless the campaign specifies otherwise.

Use remembered details as search leads. If the needed mechanic is still unverified, ask only for the relevant rule detail, a short excerpt, or a DM ruling. Keep only the affected choices or values pending and continue with the rest of the character. Offer a verified alternative if it helps the player move forward, and use it only if they accept or delegate that choice.

Keep enough provenance to check each choice and derived value. Summarize rules in your own words and cite the relevant location. While asking the creation questions, a well-known option from an approved book, such as a 2024 Player's Handbook background, can be cited by book and option name without a lookup; save lookups for mechanics that are unknown or in doubt. This doesn't apply to spell text, which always comes from a source.

### Third-party options

Preserve named choices even when an API lookup fails. Check existing approvals and obtain permission before consulting a third-party rulebook. Search by name, spelling variants, publisher and edition. Verify against the original publication, approved source text or a campaign ruling within its scope. Search snippets alone cannot establish mechanics. For third-party spells use the approved original text and the character's edition. Never import another edition's wording. If verification fails, retain the entry, request the missing detail and mark only dependent mechanics pending.

Before recalculating, distinguish a chosen improvement from a feat's own increase, equipment modifiers and temporary effects. Record each grant, source, duration or condition and whether the imported total already includes it. Do not apply an increase twice or treat a contemplated choice as confirmed. Recalculate from confirmed inputs and compare affected totals against the saved sheet.

### Review grants before calculation

Use `scripts/grants.py` and its `review_grants(edition, grants)` helper for disputed or overlapping modifiers. Keep this list in the review record, separate from the character schema. Record a stable `id`, affected field, amount, `edition`, `source`, `evidence` (original, approved text or DM ruling), `third_party`, `permission`, `confirmed`, `included` in the baseline, `active` under current conditions and `stacking_basis` naming the applicable rule or ruling. Use booleans for decisions and null for uncertainty. Ask for source permission before retrieval. An API miss calls for checking approved campaign material, spelling variants and publisher sources. A search result is a lead only.

Review every returned question before entering a modifier. Leave dependent calculation groups pending if any contributor is unresolved. Apply only confirmed active grants once, keeping permanent changes separate from conditional equipment and temporary effects. Verify the combination against the applicable edition or DM ruling each time. There is no default that all bonuses add or that the largest applies. Show the original total, each contribution, resulting total and affected downstream values.
