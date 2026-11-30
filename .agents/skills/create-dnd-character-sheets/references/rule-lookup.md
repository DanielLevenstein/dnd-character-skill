# Rule lookup

Use the campaign’s chosen ruleset. If the campaign has no specified ruleset, the D&D character creation app defaults to 2024 rules. Use the D&D API for mechanical lookups in the app when it covers the chosen ruleset.

Only enable the rules in the homebrew or rulebook  directory if using the rule directly through a chatbot.

## Application Mode

## Chatbot Response

- Freeform chatbot response to player question

## Player Information

- Player information sections should include only information the player has confirmed directly. Character suggestsion should show up here.

## D&D Rule information

- Information here should be character features which are based on the information the player supplied and the 5e rule book. If lists of possible attributes are placed in this section they must be full lists not just the best option given.

## Chatbot Suggestions

- These are the suggestions the chatbot has based on the previously discussed features of the player. They could include suggestions about race or subclass what ability scores to emphasize, what weapons to use or any other attriburs.

## Rule Lookup

Consult the Basic Rules for the campaign’s ruleset. If an option is missing from the Basic Rules and matching SRD, check the campaign-approved book or homebrew and record the source on the character sheet.

### 2024 rules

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

In chat, use DM rulings the player supplies in the conversation or attaches as files. In a standalone project, look in `input/rules/homebrew/`. Apply confirmed campaign overrides within their stated scope. If approval, edition, or precedence is unclear, ask before using the disputed mechanic.

### Expansions

For a named rulebook or supplement, check the file or excerpt the player provides in chat, or look in `input/rules/rulebooks/` in a standalone project. Match the source to the campaign edition. If the relevant text is unavailable, search for the exact option and book on the publisher's official site or use an excerpt the user provides. Verify edition, book, and section or page. Apply official errata where relevant to the selected version. For legacy options used with the revised rules, verify the applicable compatibility guidance and campaign approval. If a book's relevant passage is inaccessible, ask for the section or excerpt, and mark affected fields pending.

Keep enough provenance to check each choice and derived value. Summarize rules in your own words and cite the relevant location.
