# Gaston

2024 fifth edition

## Character Sheet Format

- Layout: Default
- Output: PDF
- Base: Modern

Export one Default Modern PDF. Show Pact Magic as two level 4 slots.

## Identity and starting equipment

Gaston, a Lizardfolk Hexblade Warlock 8 with the Criminal background. This is the level 8 record after the handwritten level-up on his paper sheet was reconciled (see `tests/fixtures/existing_sheets/character-level-up.md` and `Gaston-level-up.md`): the printed sheet says level 7, and the handwriting adds the level 8 hit points, Staggering Smite and the Love Bites feat. Point-buy base scores Strength 8, Dexterity 14, Constitution 14, Intelligence 8, Wisdom 12, Charisma 15; Criminal adds Constitution +2 and Dexterity +1; the level 4 Ability Score Improvement adds Charisma +1 and Dexterity +1. Final scores Strength 8, Dexterity 16, Constitution 16, Intelligence 8, Wisdom 12, Charisma 16. Love Bites may change Wisdom; that stays open until its source is confirmed. HP 67 maximum (59 printed plus the handwritten +8), 47 current, 0 temporary HP, 8d8 Hit Dice with 2 remaining. AC 18 (Natural Armor 16 plus a shield).

Longsword (pact weapon), shield, 2 daggers, crowbar, dark common clothes with a hood, thieves' tools, thermol cube, snow goggles, 15 ft. of rope, flask of fire breathing, 1 potion of greater healing. 136 gp, 8 sp, 2 cp.

## Statistics

- Medium, speed 30 ft., swim 30 ft., 34,000 XP.
- Proficiency bonus +3, initiative +6 (Alert), passive Perception 14.
- Saving throw proficiencies: Wisdom and Charisma.
- Skill proficiencies: Deception, Intimidation, Perception, Sleight of Hand, Stealth, and Survival.
- Armor training: light and medium armor, shields. Weapons: simple and martial weapons. Tools: thieves' tools.
- Languages: Common and Draconic.

## Weapons

- Longsword (pact weapon): +6 to hit, 1d8+3 slashing, Versatile 1d10 (Charisma, Hex Warrior).
- Eldritch Blast: +6 to hit, 1d10+3 force, 120 ft., two beams.
- Dagger: +6 to hit, 1d4+3 piercing, thrown 20/60 ft.
- Bite: +2 to hit, 1d6-1 piercing (Strength).

## Features

### Species features

Lizardfolk: Bite (1d6 plus Strength piercing). Hold Breath for up to 15 minutes. Hungry Jaws: a bite that grants Temporary HP, once per Short or Long Rest. Natural Armor: AC 13 plus Dexterity without armor; a shield still applies. Nature's Intuition: Perception and Survival. Swim speed 30 ft.

### Background features

Criminal: Sleight of Hand, Stealth, thieves' tools and the Alert origin feat.

### Class features

Pact Magic: two level 4 slots, regained on a Short or Long Rest. Eldritch Invocations (6): Pact of the Blade, Thirsting Blade, Agonizing Blast (Eldritch Blast), Devil's Sight, Repelling Blast, Eldritch Mind. Magical Cunning: once per Long Rest, a 1-minute rite regains one expended Pact Magic slot.

### Subclass features

Hexblade Patron: Hexblade's Curse (Bonus Action, once per Short or Long Rest: add the proficiency bonus to damage against the target, crit on 19-20, regain HP when it dies). Hex Warrior: medium armor, shields and martial weapons; use Charisma for attacks with the pact weapon. Accursed Specter: raise a specter from a humanoid slain, once per Long Rest. Expanded spells include Shield and Staggering Smite.

### Feats

Alert (Criminal): add the proficiency bonus to initiative; swap initiative with a willing ally. Ability Score Improvement (level 4): Charisma +1, Dexterity +1. Love Bites (level 8, handwritten): a third-party feat; source, permission and mechanics are unconfirmed, so it is kept as recorded and has no effect on the numbers yet.

## Sheet details

Table and tracker details for the remaining sheet fields. Keep these in sync with the JSON.

- Copper: 2
- Silver: 8
- Electrum: 0
- Platinum: 0
- Death saves (successes, failures): 0, 0
- Pact Magic slots expended: 0
- Player: Test Player
- Alignment: Chaotic Neutral
- Inspiration: no
- Age: 19
- Height: 6 ft. 2 in.
- Weight: 210 lb.
- Eyes: Amber, slit-pupiled
- Skin: Green-grey scales with a rust-red crest
- Hair: None
- Appearance: Tall and rangy, scales nicked by old blade cuts, a black-bladed longsword that hums faintly when he is angry. Wears snow goggles pushed up on his crest.
- Personality traits: Treats every bargain like a meal: sized up, haggled over and finished. Says little, then says exactly the wrong thing.
- Ideals: Debts get paid, one way or another.
- Bonds: The sentient blade that speaks to him in his sleep. The DM still knows where he wrote down Love Bites.
- Flaws: Will eat almost anything, including evidence.
- Allies and organizations: A smugglers' crew who paid him in snow goggles and secrets.
- Faction: None
- Faction notes: None yet.
- Additional features and traits: Psyonic whips (handwritten under Languages; source unknown to the player, kept exactly as written). Hunger of Hadar note: a pencil correction near "2d6 ... at turn start" is partly rubbed out and needs confirming.
- Treasure: Thermol cube.
- Backstory summary: Gaston fenced stolen goods for a swamp smuggling ring until a cursed longsword in one shipment started talking to him. He kept the sword and left the ring, and now sells his blade to anyone who pays in coin or in secrets.

## Spellcasting

Charisma | DC 14 | Attack +6 | Pact Magic: 2 slots of level 4

Three cantrips. Nine prepared spells, the Warlock 8 limit from `dnd_api.py class-level warlock 8`: Hex, Hellish Rebuke, Shield, Misty Step, Hold Person, Hunger of Hadar, Counterspell, Dimension Door and Staggering Smite. Blight is struck through on the paper sheet and is no longer prepared.

### Eldritch Blast

Spell level: Cantrip

Source: System Reference Document 5.2.1 (2024 rules)

Evocation | Action | 120 feet | V, S | Instantaneous
You hurl a beam of crackling energy. Make a ranged spell attack against one creature or object in range. On a hit, the target takes 1d10 Force damage.
Cantrip Upgrade. The spell creates two beams at level 5, three beams at level 11, and four beams at level 17. You can direct the beams at the same target or at different ones. Make a separate attack roll for each beam.

### Minor Illusion

Spell level: Cantrip

Source: System Reference Document 5.2.1 (2024 rules)

Illusion | Action | 30 feet | S, M (a bit of fleece) | 1 minute
You create a sound or an image of an object within range that lasts for the duration. See the descriptions below for the effects of each. The illusion ends if you cast this spell again.
If a creature takes a Study action to examine the sound or image, the creature can determine that it is an illusion with a successful Intelligence (Investigation) check against your spell save DC. If a creature discerns the illusion for what it is, the illusion becomes faint to the creature.
Sound. If you create a sound, its volume can range from a whisper to a scream. It can be your voice, someone else's voice, a lion's roar, a beating of drums, or any other sound you choose. The sound continues unabated throughout the duration, or you can make discrete sounds at different times before the spell ends.
Image. If you create an image of an object-such as a chair, muddy footprints, or a small chest-it must be no larger than a 5-foot Cube. The image can't create sound, light, smell, or any other sensory effect. Physical interaction with the image reveals it to be an illusion, since things can pass through it.

### Prestidigitation

Spell level: Cantrip

Source: System Reference Document 5.2.1 (2024 rules)

Transmutation | Action | 10 feet | V, S | Up to 1 hour
You create a magical effect within range. Choose the effect from the options below. If you cast this spell multiple times, you can have up to three of its non-instantaneous effects active at a time.
Sensory Effect. You create an instantaneous, harmless sensory effect, such as a shower of sparks, a puff of wind, faint musical notes, or an odd odor.
Fire Play. You instantaneously light or snuff out a candle, a torch, or a small campfire.
Clean or Soil. You instantaneously clean or soil an object no larger than 1 cubic foot.
Minor Sensation. You chill, warm, or flavor up to 1 cubic foot of nonliving material for 1 hour.
Magic Mark. You make a color, a small mark, or a symbol appear on an object or a surface for 1 hour.
Minor Creation. You create a nonmagical trinket or an illusory image that can fit in your hand. It lasts until the end of your next turn. A trinket can deal no damage and has no monetary worth.

### Hex

Spell level: 1

Source: System Reference Document 5.2.1 (2024 rules)

Enchantment | Bonus Action | 90 feet | V, S, M (the petrified eye of a newt) | Concentration, up to 1 hour
You place a curse on a creature that you can see within range. Until the spell ends, you deal an extra 1d6 Necrotic damage to the target whenever you hit it with an attack roll. Also, choose one ability when you cast the spell. The target has Disadvantage on ability checks made with the chosen ability.
If the target drops to 0 Hit Points before this spell ends, you can take a Bonus Action on a later turn to curse a new creature.
Using a Higher-Level Spell Slot. Your Concentration can last longer with a spell slot of level 2 (up to 4 hours), 3-4 (up to 8 hours), or 5+ (24 hours).

### Hellish Rebuke

Spell level: 1

Source: System Reference Document 5.2.1 (2024 rules)

Evocation | Reaction | 60 feet | V, S | Instantaneous
Trigger: When you take damage from a creature that you can see within 60 feet of yourself.
The creature that damaged you is momentarily surrounded by green flames. It makes a Dexterity saving throw, taking 2d10 Fire damage on a failed save or half as much damage on a successful one.
Using a Higher-Level Spell Slot. The damage increases by 1d10 for each spell slot level above 1.

### Shield

Spell level: 1

Source: System Reference Document 5.2.1 (2024 rules)

Abjuration | Reaction | Self | V, S | 1 round
Trigger: When you are hit by an attack roll or targeted by the Magic Missile spell.
An imperceptible barrier of magical force protects you. Until the start of your next turn, you have a +5 bonus to AC, including against the triggering attack, and you take no damage from Magic Missile.

### Misty Step

Spell level: 2

Source: System Reference Document 5.2.1 (2024 rules)

Conjuration | Bonus Action | Self | V | Instantaneous
Briefly surrounded by silvery mist, you teleport up to 30 feet to an unoccupied space you can see.

### Hold Person

Spell level: 2

Source: System Reference Document 5.2.1 (2024 rules)

Enchantment | Action | 60 feet | V, S, M (a straight piece of iron) | Concentration, up to 1 minute
Choose a Humanoid that you can see within range. The target must succeed on a Wisdom saving throw or have the Paralyzed condition for the duration. At the end of each of its turns, the target repeats the save, ending the spell on itself on a success.
Using a Higher-Level Spell Slot. You can target one additional Humanoid for each spell slot level above 2.

### Hunger of Hadar

Spell level: 3

Source: Player's Handbook (2024)

Granted by: Warlock spell list (a handwritten correction on the paper sheet still needs confirming)

Text pending: this spell is not in the SRD 5.2.1 and no original source was reachable from the test environment. Ask the player for the text or a source; never write it from memory.

### Counterspell

Spell level: 3

Source: System Reference Document 5.2.1 (2024 rules)

Abjuration | Reaction | 60 feet | S | Instantaneous
Trigger: When you see a creature within 60 feet of yourself casting a spell with Verbal, Somatic, or Material components.
You attempt to interrupt a creature in the process of casting a spell. The creature makes a Constitution saving throw. On a failed save, the spell dissipates with no effect, and the action, Bonus Action, or Reaction used to cast it is wasted. If that spell was cast with a spell slot, the slot isn't expended.

### Dimension Door

Spell level: 4

Source: System Reference Document 5.2.1 (2024 rules)

Conjuration | Action | 500 feet | V | Instantaneous
You teleport to a location within range. You arrive at exactly the spot desired. It can be a place you can see, one you can visualize, or one you can describe by stating distance and direction, such as "200 feet straight downward" or "300 feet upward to the northwest at a 45-degree angle."
You can also teleport one willing creature. The creature must be within 5 feet of you when you teleport, and it teleports to a space within 5 feet of your destination space.
If you, the other creature, or both would arrive in a space occupied by a creature or completely filled by one or more objects, you and any creature traveling with you each take 4d6 Force damage, and the teleportation fails.

### Staggering Smite

Spell level: 4

Source: Player's Handbook (2024)

Granted by: Hexblade expanded spells (handwritten in red on the paper sheet, level 8 update)

Text pending: this spell is not in the SRD 5.2.1 and no original source was reachable from the test environment. Ask the player for the text or a source; never write it from memory.

## Full Backstory

Gaston hatched in a reed village that traded with smugglers and learned early that anything floating downriver had a price. By fourteen he was fencing for the Mirefin ring, weighing stolen goods with one eye on the buyer and the other on the exits.

A crate from the coast held a black-bladed longsword wrapped in chains. When Gaston cut the chains, the sword spoke. It offered him strength in exchange for keeping it fed with worthy foes. He took the deal, took the sword, and left the ring the same night, which the ring has not forgiven.

He now hires out as a guard and debt collector. The sword whispers in his sleep, the snow goggles came from a job in the northern passes, and somewhere in his notes is the name of whoever taught him Love Bites.

## Sources

- Player's Handbook (2024): Warlock, Criminal background, Alert feat, Eldritch Invocations, Hunger of Hadar, Staggering Smite
- Xanathar's Guide to Everything: Hexblade patron (allowed in Daniel's campaign)
- Mordenkainen Presents: Monsters of the Multiverse: Lizardfolk
- Love Bites: third-party feat, source and permission unconfirmed
- This work includes material from the System Reference Document 5.2.1 (SRD 5.2.1) by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2.1 is licensed under Creative Commons Attribution 4.0 International, available at https://creativecommons.org/licenses/by/4.0/legalcode.

## Questions and answers

**Player** lines are Daniel's words, verbatim. **Default** lines were filled in without a player answer and need confirmation.

- **Player** "Go ahead and fill in the missing info. I don't want to upload my character sheet to this project." (2026-12-16)
- **Default** Every value not in the handwritten-sheet transcription was chosen by an agent: ability scores and point buy, the level 4 Ability Score Improvement, skills, Alert, invocations, cantrips and prepared spells other than Hunger of Hadar and Staggering Smite, AC, weapons, the Sheet details, appearance, personality and backstory, and the Default Modern layout. The real paper sheet may differ.
