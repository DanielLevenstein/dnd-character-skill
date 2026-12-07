# Wired Wizard

2024 fifth edition

## Character data

```json
{
  "name": "Wired Wizard",
  "layout": "Extended",
  "species": "Rock Gnome",
  "cls": "Wizard",
  "sub": "Evoker",
  "level": 5,
  "scores": [
    8,
    14,
    14,
    18,
    12,
    10
  ],
  "pb": 3,
  "hp": 32,
  "ac": 12,
  "speed": "30 ft.",
  "size": "Small",
  "bg": "Sage",
  "xp": 6500,
  "saves": "34",
  "skills": [
    "Arcana",
    "History",
    "Investigation",
    "Insight"
  ],
  "tools": "Calligrapher’s supplies",
  "langs": "Common, Gnomish, Dwarvish",
  "arms": "Simple weapons",
  "armor": [],
  "gp": 13,
  "gear": "2 daggers, arcane focus (quarterstaff), 2 robes, spellbook (maintenance ledger), scholar’s pack, quarterstaff, history book, calligrapher’s supplies, 8 sheets of parchment.",
  "attacks": [
    [
      "Quarterstaff",
      "+2",
      "1d6-1 bludgeon",
      "Versatile 1d8-1"
    ],
    [
      "Fire Bolt",
      "+7",
      "2d10 fire",
      "120 ft."
    ],
    [
      "Ray of Frost",
      "+7",
      "2d8 cold",
      "60 ft.; slow 10 ft."
    ]
  ],
  "hd": "d6",
  "init": 5,
  "summary": "An observatory mechanic, Wired helped bypass an interlock under pressure. His mentor Sella died keeping the emergency shutters open while he evacuated the crowd. He kept the signed work order and seeks other installations before the same failure happens again.",
  "species_text": "Darkvision 60 ft. Gnomish Cunning: advantage on INT, WIS, CHA saves. Rock Gnome (INT): Mending and Prestidigitation. Spend 10 minutes casting Prestidigitation to make a Tiny clockwork device (AC 5, 1 HP) that performs one preset effect when touched and activated as a Bonus Action. Up to three; each lasts 8 hours or until dismantled with Utilize.",
  "class_text": "Ritual Adept: cast ritual spells from the spellbook without preparing them, adding 10 minutes. Arcane Recovery once per Long Rest after a Short Rest: restore slots totaling up to three levels. Scholar: Arcana Expertise. Memorize Spell: at the end of a Short Rest swap one prepared Wizard spell for another from the book.",
  "sub_text": "Evocation Savant: bonus book spells Burning Hands, Scorching Ray, and Lightning Bolt. Potent Cantrip: a creature that succeeds on a save against or is missed by your damaging cantrip takes half its damage and suffers no additional effect.",
  "feat": "Magic Initiate (Wizard, INT): Light, Mage Hand, Shield; one free Shield per Long Rest, also castable with slots. Alert (level 4): add proficiency to Initiative; may swap Initiative with a willing ally in the same combat immediately after rolling if neither is Incapacitated.",
  "bg_text": "Observatory apprentice. Arcana, History, calligrapher’s supplies and Magic Initiate (Wizard).",
  "casting": "Intelligence",
  "slots": [
    4,
    3,
    2
  ],
  "expertise": [
    "Arcana"
  ],
  "book": "Spellbook, in acquisition order: Mage Armor, Magic Missile, Thunderwave, Detect Magic, Feather Fall, Sleep; Alarm, Comprehend Languages; Misty Step, Invisibility; Shatter, Mirror Image; Fireball, Dispel Magic. Evocation Savant adds Burning Hands, Scorching Ray, and Lightning Bolt. Nine Wizard spells prepared plus Magic Initiate Shield.",
  "mods": [
    -1,
    2,
    2,
    4,
    1,
    0
  ],
  "save_mods": [
    -1,
    2,
    2,
    7,
    4,
    0
  ],
  "skill_mods": [
    2,
    1,
    10,
    -1,
    0,
    7,
    4,
    0,
    7,
    1,
    4,
    1,
    0,
    0,
    4,
    2,
    2,
    1
  ],
  "passive": 11,
  "attack": 7,
  "dc": 15
}
```

## Spellcasting

Intelligence | DC 15 | Attack +7 | Slots by level: 4/3/2

### Fire Bolt

Spell level: Cantrip

Source: System Reference Document 5.2.1 (2024 rules)

Evocation | Action | 120 feet | V, S | Instantaneous
You hurl a mote of fire at a creature or an object within range. Make a ranged spell attack against the target. On a hit, the target takes 1d10 Fire damage. A flammable object hit by this spell starts burning if it isn’t being worn or carried.
Cantrip Upgrade. The damage increases by 1d10 when you reach levels 5 (2d10), 11 (3d10), and 17 (4d10).

### Ray of Frost

Spell level: Cantrip

Source: System Reference Document 5.2.1 (2024 rules)

Evocation | Action | 60 feet | V, S | Instantaneous
A frigid beam of blue-white light streaks toward a creature within range. Make a ranged spell attack against the target. On a hit, it takes 1d8 Cold damage, and its Speed is reduced by 10 feet until the start of your next turn.
Cantrip Upgrade. The damage increases by 1d8 when you reach levels 5 (2d8), 11 (3d8), and 17 (4d8).

### Message

Spell level: Cantrip

Source: System Reference Document 5.2.1 (2024 rules)

Transmutation | Action | 120 feet | S, M (a copper wire) | 1 round
You point toward a creature within range and whisper a message. The target (and only the target) hears the message and can reply in a whisper that only you can hear.
You can cast this spell through solid objects if you are familiar with the target and know it is beyond the barrier. Magical silence; 1 foot of stone, metal, or wood; or a thin sheet of lead blocks the spell.

### Minor Illusion

Spell level: Cantrip

Source: System Reference Document 5.2.1 (2024 rules)

Illusion | Action | 30 feet | S, M (a bit of fleece) | 1 minute
You create a sound or an image of an object within range that lasts for the duration. See the descriptions below for the effects of each. The illusion ends if you cast this spell again.
If a creature takes a Study action to examine the sound or image, the creature can determine that it is an illusion with a successful Intelligence (Investigation) check against your spell save DC. If a creature discerns the illusion for what it is, the illusion becomes faint to the creature.
Sound. If you create a sound, its volume can range from a whisper to a scream. It can be your voice, someone else’s voice, a lion’s roar, a beating of drums, or any other sound you choose. The sound continues unabated throughout the duration, or you can make discrete sounds at different times before the spell ends.
Image. If you create an image of an object—such as a chair, muddy footprints, or a small chest—it must be no larger than a 5-foot Cube. The image can’t create sound, light, smell, or any other sensory effect. Physical interaction with the image reveals it to be an illusion, since things can pass through it.

### Light

Spell level: Cantrip

Source: System Reference Document 5.2.1 (2024 rules)

Evocation | Action | Touch | V, M (a firefly or phosphorescent moss) | 1 hour
You touch one Large or smaller object that isn’t being worn or carried by someone else. Until the spell ends, the object sheds Bright Light in a 20-foot radius and Dim Light for an additional 20 feet. The light can be colored as you like.
Covering the object with something opaque blocks the light. The spell ends if you cast it again.

### Mage Hand

Spell level: Cantrip

Source: System Reference Document 5.2.1 (2024 rules)

Conjuration | Action | 30 feet | V, S | 1 minute
A spectral, floating hand appears at a point you choose within range. The hand lasts for the duration. The hand vanishes if it is ever more than 30 feet away from you or if you cast this spell again.
When you cast the spell, you can use the hand to manipulate an object, open an unlocked door or container, stow or retrieve an item from an open container, or pour the contents out of a vial.
As a Magic action on your later turns, you can control the hand thus again. As part of that action, you can move the hand up to 30 feet.
The hand can’t attack, activate magic items, or carry more than 10 pounds.

### Mending

Spell level: Cantrip

Source: System Reference Document 5.2.1 (2024 rules)

Transmutation | 1 minute | Touch | V, S, M (two lodestones) | Instantaneous
This spell repairs a single break or tear in an object you touch, such as a broken chain link, two halves of a broken key, a torn cloak, or a leaking wineskin. As long as the break or tear is no larger than 1 foot in any dimension, you mend it, leaving no trace of the former damage.
This spell can physically repair a magic item, but it can’t restore magic to such an object.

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

### Mage Armor

Spell level: 1

Source: System Reference Document 5.2.1 (2024 rules)

Abjuration | Action | Touch | V, S, M (a piece of cured leather) | 8 hours
You touch a willing creature who isn’t wearing armor. Until the spell ends, the target’s base AC becomes 13 plus its Dexterity modifier. The spell ends early if the target dons armor.

### Magic Missile

Spell level: 1

Source: System Reference Document 5.2.1 (2024 rules)

Evocation | Action | 120 feet | V, S | Instantaneous
You create three glowing darts of magical force. Each dart strikes a creature of your choice that you can see within range. A dart deals 1d4 + 1 Force damage to its target. The darts all strike simultaneously, and you can direct them to hit one creature or several.
Using a Higher-Level Spell Slot. The spell creates one more dart for each spell slot level above 1.

### Thunderwave

Spell level: 1

Source: System Reference Document 5.2.1 (2024 rules)

Evocation | Action | Self | V, S | Instantaneous
You unleash a wave of thunderous energy. Each creature in a 15-foot Cube originating from you makes a Constitution saving throw. On a failed save, a creature takes 2d8 Thunder damage and is pushed 10 feet away from you. On a successful save, a creature takes half as much damage only.
In addition, unsecured objects that are entirely within the Cube are pushed 10 feet away from you, and a thunderous boom is audible within 300 feet.
Using a Higher-Level Spell Slot. The damage increases by 1d8 for each spell slot level above 1.

### Detect Magic

Spell level: 1

Source: System Reference Document 5.2.1 (2024 rules)

Divination | Action or Ritual | Self | V, S | Concentration, up to 10 minutes
For the duration, you sense the presence of magical effects within 30 feet of yourself. If you sense such effects, you can take the Magic action to see a faint aura around any visible creature or object in the area that bears the magic, and if an effect was created by a spell, you learn the spell’s school of magic.
The spell is blocked by 1 foot of stone, dirt, or wood; 1 inch of metal; or a thin sheet of lead.

### Shield

Spell level: 1

Source: System Reference Document 5.2.1 (2024 rules)

Abjuration | Reaction, which you take when you are  hit by an attack roll or targeted by the Magic Missile  spell | Self | V, S | 1 round
An imperceptible barrier of magical force protects you. Until the start of your next turn, you have a +5 bonus to AC, including against the triggering attack, and you take no damage from Magic Missile.
Magic Initiate: One casting without a slot per Long Rest, or cast with a spell slot.

### Misty Step

Spell level: 2

Source: System Reference Document 5.2.1 (2024 rules)

Conjuration | Bonus Action | Self | V | Instantaneous
Briefly surrounded by silvery mist, you teleport up to 30 feet to an unoccupied space you can see.

### Shatter

Spell level: 2

Source: System Reference Document 5.2.1 (2024 rules)

Evocation | Action | 60 feet | V, S, M (a chip of mica) | Instantaneous
A loud noise erupts from a point of your choice within range. Each creature in a 10-foot-radius Sphere centered there makes a Constitution saving throw, taking 3d8 Thunder damage on a failed save or half as much damage on a successful one. A Construct has Disadvantage on the save.
A nonmagical object that isn’t being worn or carried also takes the damage if it’s in the spell’s area.
Using a Higher-Level Spell Slot. The damage increases by 1d8 for each spell slot level above 2.

### Invisibility

Spell level: 2

Source: System Reference Document 5.2.1 (2024 rules)

Illusion | Action | Touch | V, S, M (an eyelash in gum arabic) | Concentration, up to 1 hour
A creature you touch has the Invisible condition until the spell ends. The spell ends early immediately after the target makes an attack roll, deals damage, or casts a spell.
Using a Higher-Level Spell Slot. You can target one additional creature for each spell slot level above 2.

### Fireball

Spell level: 3

Source: System Reference Document 5.2.1 (2024 rules)

Evocation | Action | 150 feet | V, S, M (a ball of bat guano and sulfur) | Instantaneous
A bright streak flashes from you to a point you choose within range and then blossoms with a low roar into a fiery explosion. Each creature in a 20-foot-radius Sphere centered on that point makes a Dexterity saving throw, taking 8d6 Fire damage on a failed save or half as much damage on a successful one.
Flammable objects in the area that aren’t being worn or carried start burning.
Using a Higher-Level Spell Slot. The damage increases by 1d6 for each spell slot level above 3.

### Dispel Magic

Spell level: 3

Source: System Reference Document 5.2.1 (2024 rules)

Abjuration | Action | 120 feet | V, S | Instantaneous
Choose one creature, object, or magical effect within range. Any ongoing spell of level 3 or lower on the target ends. For each ongoing spell of level 4 or higher on the target, make an ability check using your spellcasting ability (DC 10 plus that spell’s level). On a successful check, the spell ends.
Using a Higher-Level Spell Slot. You automatically end a spell on the target if the spell’s level is equal to or less than the level of the spell slot you use.

### Spellbook and Preparation

Spellbook, in acquisition order: Mage Armor, Magic Missile, Thunderwave, Detect Magic, Feather Fall, Sleep; Alarm, Comprehend Languages; Misty Step, Invisibility; Shatter, Mirror Image; Fireball, Dispel Magic. Evocation Savant adds Burning Hands, Scorching Ray, and Lightning Bolt. Nine Wizard spells prepared plus Magic Initiate Shield.

### Feather Fall

Spell level: 1

Source: System Reference Document 5.2.1 (2024 rules)

Transmutation | Reaction, which you take when you or a  creature you can see within 60 feet of you falls | 60 feet | V, M (a small feather or piece of down) | 1 minute
Choose up to five falling creatures within range. A falling creature’s rate of descent slows to 60 feet per round until the spell ends. If a creature lands before the spell ends, the creature takes no damage from the fall, and the spell ends for that creature.

### Sleep

Spell level: 1

Source: System Reference Document 5.2.1 (2024 rules)

Enchantment | Action | 60 feet | V, S, M (a pinch of sand or rose petals) | Concentration, up to 1 minute
Each creature of your choice in a 5-foot-radius Sphere centered on a point within range must succeed on a Wisdom saving throw or have the Incapacitated condition until the end of its next turn, at which point it must repeat the save. If the target fails the second save, the target has the Unconscious condition for the duration. The spell ends on a target if it takes damage or someone within 5 feet of it takes an action to shake it out of the spell’s effect.
Creatures that don’t sleep, such as elves, or that have Immunity to the Exhaustion condition automatically succeed on saves against this spell.

### Alarm

Spell level: 1

Source: System Reference Document 5.2.1 (2024 rules)

Abjuration | 1 minute or Ritual | 30 feet | V, S, M (a bell and silver wire) | 8 hours
You set an alarm against intrusion. Choose a door, a window, or an area within range that is no larger than a 20-foot Cube. Until the spell ends, an alarm alerts you whenever a creature touches or enters the warded area. When you cast the spell, you can designate creatures that won’t set off the alarm. You also choose whether the alarm is audible or mental: Audible Alarm. The alarm produces the sound of a handbell for 10 seconds within 60 feet of the warded area. Mental Alarm. You are alerted by a mental ping if you are within 1 mile of the warded area. This ping awakens you if you’re asleep.

### Comprehend Languages

Spell level: 1

Source: System Reference Document 5.2.1 (2024 rules)

Divination | Action or Ritual | Self | V, S, M (a pinch of soot and salt) | 1 hour
For the duration, you understand the literal meaning of any language that you hear or see signed. You also understand any written language that you see, but you must be touching the surface on which the words are written. It takes about 1 minute to read one page of text. This spell doesn’t decode symbols or secret messages.

### Mirror Image

Spell level: 2

Source: System Reference Document 5.2.1 (2024 rules)

Illusion | Action | Self | V, S | 1 minute
Three illusory duplicates of yourself appear in your space. Until the spell ends, the duplicates move with you and mimic your actions, shifting position so it’s impossible to track which image is real.
Each time a creature hits you with an attack roll during the spell’s duration, roll a d6 for each of your remaining duplicates. If any of the d6s rolls a 3 or higher, one of the duplicates is hit instead of you, and the duplicate is destroyed. The duplicates otherwise ignore all other damage and effects. The spell ends when all three duplicates are destroyed.
A creature is unaffected by this spell if it has the Blinded condition, Blindsight, or Truesight.

### Burning Hands

Spell level: 1

Source: System Reference Document 5.2.1 (2024 rules)

Evocation | Action | Self | V, S | Instantaneous
A thin sheet of flames shoots forth from you. Each creature in a 15-foot Cone makes a Dexterity saving throw, taking 3d6 Fire damage on a failed save or half as much damage on a successful one.
Flammable objects in the Cone that aren’t being worn or carried start burning.
Using a Higher-Level Spell Slot. The damage increases by 1d6 for each spell slot level above 1.

### Scorching Ray

Spell level: 2

Source: System Reference Document 5.2.1 (2024 rules)

Evocation | Action | 120 feet | V, S | Instantaneous
You hurl three fiery rays. You can hurl them at one target within range or at several. Make a ranged spell attack for each ray. On a hit, the target takes 2d6 Fire damage.
Using a Higher-Level Spell Slot. You create one additional ray for each spell slot level above 2.

### Lightning Bolt

Spell level: 3

Source: System Reference Document 5.2.1 (2024 rules)

Evocation | Action | Self | V, S, M (a bit of fur and a crystal rod) | Instantaneous
A stroke of lightning forming a 100-foot-long, 5-foot-wide Line blasts out from you in a direction you choose. Each creature in the Line makes a Dexterity saving throw, taking 8d6 Lightning damage on a failed save or half as much damage on a successful one.
Using a Higher-Level Spell Slot. The damage increases by 1d6 for each spell slot level above 3.

## Full Backstory

Wired spent his apprenticeship in the maintenance tunnels beneath a hilltop observatory. The astronomers sent their requests upstairs by brass speaking tube. Downstairs, Wired and his mentor Sella repaired the mechanisms that turned the dome, heated the lenses, and moved the shutters. He learned magic by tracing faults from one end of a circuit to the other. His first spellbook was a maintenance ledger with sketches in the margins.

During a public demonstration, an observatory patron ordered Sella to bypass a safety interlock so the dome would turn faster. Wired objected, then helped anyway when the patron threatened to dismiss her. The dome jammed during a storm. Sella kept the emergency shutters moving by hand while Wired ran through the crowd, telling people which stairs were still safe. Everyone got out, but the falling drive shaft killed Sella before he could get back to her.

The official report blamed a defective part. Wired kept the work order with the patron’s signature and his own initials beside the bypass. He left with the maintenance ledger and began taking jobs that gave him access to workshops and archives. He wants to find out who else bought the same mechanism and warn them before another demonstration. In every new room he looks for two exits. Whenever a companion hands him something to fix, he explains what went wrong and shows them how to shut it off.

## Spell text attribution

This work includes material from the System Reference Document 5.2.1 (SRD 5.2.1) by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2.1 is licensed under Creative Commons Attribution 4.0 International, available at https://creativecommons.org/licenses/by/4.0/legalcode.
