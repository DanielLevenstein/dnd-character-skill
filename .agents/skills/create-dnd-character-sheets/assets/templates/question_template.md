# Character follow-up questions

The stage names below organize your work. Never show them to the player: don't write "Stage 1", "Stage 5" or similar in chat, especially when editing an existing character.

## Stage 1 Concept and campaign rules

Start with the player's request, existing sheet, and campaign notes. Ask only the next applicable questions that those sources leave open.

- What would you like this character to do in play?
- What is the character's name? If the player has none, offer a few that fit the concept or record a placeholder they can change later.
- What class, or starting or target level, do you already have in mind?
- If multiclassing, which class did you start in and in what order did you take later levels?
- Which campaign ruling applies to [specific choice]? Ask about conflicting editions, allowed sources or homebrew, score generation, HP, or starting gear rules when they affect the next choice. Use the skill's edition default when no edition is specified.
- Which species and background fit the concept?
- For a new character or a requested ability-score rebuild, how do you want to assign the agreed rolls, array, or point-buy scores? For an imported character, carry forward confirmed final scores and ask for their breakdown only when the requested change or audit depends on it.

Apply the skill’s [default sources](../../SKILL.md#references). Ask about additional source permissions only when they affect a choice and the campaign’s approval is unclear. Resolve campaign prerequisites and the class and level before asking about dependent choices.

## Stage 2 Spells and character abilities

Start with any subclass choice the character qualifies for under the campaign rules and their level in each class. Carry forward a subclass the player already chose. If the choice is open, offer a couple of eligible options that fit the concept and ask which appeals to them. If they’re unsure, use another prompt to compare how those options play. Resolve the choice before offering features or spells that depend on it.

Continue with applicable character abilities, including for noncasters. Skip spell questions when there are no spell choices.

- Which eligible bonuses, feats, or advancement options do you want?
- Which open proficiencies, expertise choices, tools, languages, weapon masteries, or other selectable features do you want?
- Which eligible spells do you want for [source and spell level]? Start with the highest available spell level, then work down through cantrips. Distinguish prepared spells, known spells, always-granted spells, and spellbook entries as applicable. For a prepared caster, a Wizard included, get the number of prepared spells from `python3 scripts/dnd_api.py class-level CLASS LEVEL` and ask which spells to prepare, up to that number. Always-prepared spells from features don't count. A Wizard also picks spellbook spells, which can outnumber the prepared ones.
- For a character already in play, what is the recorded value of [missing current tracker]? Ask only about relevant state that cannot be recovered, such as current HP, spent Hit Dice, or expended slots. Keep current state separate from calculated maximums.

## Stage 3 Backstory

If the player wants to develop a backstory, build on their confirmed background.

- How did that background lead you to adventuring?
- What appearance, personality traits, or allies would you like included?

## Stage 4 Starting equipment and sheet format

- Which starting equipment or purchases do you want, and what will you equip? Ask about magic items and attunement when applicable.
- For weapons with different one- and two-handed damage, list both confirmed modes as separate attacks when useful. If space or the equipped grip is unclear, ask: “Do you use the [weapon] one-handed, two-handed, or should I list both?”
- Check that every weapon with a chosen Weapon Mastery is owned or affordable. If not, say so and offer to adjust the gear or the mastery.

- Which format do you want for the sheet? Show every row of the skill's [template selection table](../../references/sheet-export.md#template-selection), including Christmas and New Year, and explain briefly what each layout adds. Use Default Modern if the player has no preference. For a custom PDF, ask the player to upload the template.

Record confirmed answers in the running notes: update every section the answers affect, not only Questions and Answers. Then render the first draft in the chosen format and show it to the player.

## Stage 5 Review the first draft

Use this stage only after the player has seen the first draft. Reopen the actual export and compare visible values, its stored form values, and its blank-field report with the running Character Notes.

Review every large empty text field on every retained page first. Use the saved layout field JSON to identify values that failed to render. Group short-lived play trackers separately. Ask a specific question for each unresolved narrative box or group of related boxes. Record explicit skips.

1. Repair missing mappings, invisible or clipped values, and derivable values from the approved notes and rules. Render and check again before asking the player.
2. Ignore unused rows, unchecked controls with the correct state, and inapplicable or intentionally skipped fields.
3. Group remaining applicable gaps by decision and list them to the player in order of importance:
   1. Required choices and DM rulings that change rules values, such as a subclass approval, an open proficiency, or a spell choice.
   2. Values the sheet needs for play that are still missing, such as an attack row, spellcasting entries, or a language.
   3. Character details shown on the sheet: personality traits, ideals, bonds, flaws, appearance, backstory, alignment, and player name.
   4. Play trackers with a proposed starting value, such as current HP equal to the maximum, Hit Dice spent 0, and coins.
   Include the affected field or section and why the answer matters.

Not every blank matters to the player. Ask individually only about groups 1 and 2. Mention groups 3 and 4 together in one short line the player can answer or ignore, and treat no answer as a skip. Don't ask again about an optional detail the player passed over.

Adapt these prompts to what remains:

- **Required choice** — “The [section] still needs [choice] because it determines [dependent value]. Which eligible option should I use?”
- **Conflicting sources** — “The notes say [value], and [other source] says [value]. Which should this sheet use?”
- **DM ruling** — “What did your DM rule about [specific mechanic]? This affects [field or value].”
- **Current play state** — “What is your current [tracker]? Your recorded maximum is [value].”
- **Optional detail** — “Would you like to add [detail] to [section], or leave it blank?”

Offer specific values for applicable blank fields and ask which the player approves. Record the proposed values with the questions so a later “yes” refers to the same proposal. When the player approves a value or delegates that choice, populate its actual PDF field in the next revision. Reopen the PDF and verify the approved values even if other decisions remain pending.

Record the review questions in the running notes, present the draft, and ask only the questions that remain. Apply confirmed answers to every affected notes section first (not only Questions and Answers), then create a revised draft, and recheck it. Before final PDF delivery, apply the skill's whole-page review to any empty or redundant pages.
