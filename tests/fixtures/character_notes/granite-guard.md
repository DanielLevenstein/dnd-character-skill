# Granite Guard

2024 fifth edition. Character mechanics come from the existing Default Modern sheet in `output/test/character_sheets/`. The backstory below is new fixture material.

## Character Sheet Format

- Layout: Default
- Output: PDF
- Base: Classic

Export one Default Modern PDF. Put a short backstory summary in the base sheet's Backstory & Personality field. Retain the full story here in the notes. Include “Bell Stair” in the summary and keep the full summary visible. Save the assigned numbered revision to `test/character_sheets`.

## Character data

```json
{
  "name": "Granite Guard",
  "layout": "Default Classic",
  "species": "Dwarf",
  "cls": "Fighter",
  "sub": "Champion",
  "bg": "Soldier",
  "level": 4,
  "scores": [18, 10, 16, 8, 13, 10],
  "ac": 19,
  "hp": 52,
  "current_hp": 52,
  "init": 0,
  "passive": 13,
  "xp": 2700,
  "shield": true,
  "langs": "Common, Dwarvish, Goblin",
  "gear": "Chain mail, shield, longsword, handaxe, two javelins, dungeoneer's pack, dice set, traveler's clothes.",
  "gp": 84,
  "sp": 9,
  "attacks": [
    [
      "Longsword",
      "+6",
      "1d8+4 slashing",
      "Versatile (1d10+4); Sap"
    ],
    [
      "Handaxe",
      "+6",
      "1d6+4 slashing",
      "Thrown 20/60 ft.; Vex"
    ],
    [
      "Javelin",
      "+6",
      "1d6+4 piercing",
      "Thrown 30/120 ft.; Slow"
    ]
  ],
  "traits": "Rests a palm on the wall to count footsteps. Runs a thumb over the shield's eleven notches on unfamiliar stairs.",
  "ideals": "Nobody is left below the gate.",
  "bonds": "The quarry workers who notched their replacement shield, and the Bell Stair watch.",
  "flaws": "Loses at dice, and keeps playing anyway.",
  "summary": "Granite learned to read the Bell Stair by touch. When its landing collapsed, they braced a rail with their shield and counted three quarry workers up to safety, earning a replacement shield with eleven notches. Granite now escorts parties through tunnels and old forts.",
  "species_text": "Darkvision 120 ft. Dwarven Resilience. Dwarven Toughness. Stonecunning.",
  "class_text": "Fighting Style: Defense. Second Wind (three uses, heal 1d10 + 4). Tactical Mind. Action Surge. Weapon Mastery: longsword (Sap), handaxe (Vex), javelin (Slow).",
  "sub_text": "Improved Critical (19-20). Remarkable Athlete: Advantage on Initiative and Athletics checks; after a critical hit, move up to half Speed without provoking opportunity attacks.",
  "feat": "Savage Attacker. Tough.",
  "bg_text": "Soldier: Athletics, Intimidation, dice set, Savage Attacker.",
  "backstory_marker": "Bell Stair",
  "cp": 0,
  "ep": 0,
  "pp": 0,
  "death_saves": [
    0,
    0
  ],
  "player": "Test Player",
  "alignment": "Lawful Good",
  "inspiration": false,
  "age": "112",
  "height": "4 ft. 5 in.",
  "weight": "170 lb.",
  "eyes": "Dark gray",
  "skin": "Ruddy brown",
  "hair": "Black, braided",
  "allies": "The Bell Stair watch, and the three quarry workers Granite brought up the stair.",
  "faction": "Bell Stair watch",
  "extra_features": "Takes escort work through tunnels and old forts. Counts heads at every stop.",
  "treasure": "Replacement shield with eleven notches cut inside the rim, a gift from the quarry workers.",
  "appearance": "Stocky dwarf with ruddy brown skin and a braided black beard, in chain mail with a notched shield on one arm."
}
```

## Identity and combat

- Medium dwarf, Soldier, Champion Fighter 4, 2,700 XP, 30 ft. speed.
- Proficiency bonus +2, initiative +0 with Advantage, passive Perception 13.
- AC 19 in chain mail with a shield and Defense. HP 52 current and maximum, 0 temporary HP, 4d10 Hit Dice unspent.
- Strength and Constitution saving throw proficiencies. Athletics, Intimidation, Perception, and Survival skill proficiencies. Advantage on Athletics checks.
- Longsword +6, 1d8 + 4 slashing, Sap, versatile 1d10 + 4. Handaxe +6, 1d6 + 4 slashing, Vex, 20/60 ft. Javelin +6, 1d6 + 4 piercing, Slow, 30/120 ft.
- Armor training: light, medium, heavy, and shields. Weapon proficiencies: simple and martial. Tool proficiency: dice set.
- Languages: Common, Dwarvish, and Goblin.

## Features and equipment

- Defense, Second Wind (three uses, heal 1d10 + 4), Tactical Mind, Action Surge, Weapon Mastery (longsword, handaxe, and javelin).
- Improved Critical (19–20); Remarkable Athlete (Advantage on Initiative and Athletics, and movement up to half Speed without opportunity attacks after a critical hit).
- Darkvision 120 ft.; Dwarven Resilience, Dwarven Toughness, and Stonecunning.
- Savage Attacker and Tough.
- Chain mail, shield, longsword, handaxe, two javelins, dungeoneer's pack, dice set, traveler's clothes, 9 SP, and 84 GP.

## Sheet details

Table and tracker details for the remaining sheet fields. Keep these in sync with the JSON above.

- Copper: 0
- Electrum: 0
- Platinum: 0
- Death saves (successes, failures): 0, 0
- Player: Test Player
- Alignment: Lawful Good
- Inspiration: no
- Age: 112
- Height: 4 ft. 5 in.
- Weight: 170 lb.
- Eyes: Dark gray
- Skin: Ruddy brown
- Hair: Black, braided
- Appearance: Stocky dwarf with ruddy brown skin and a braided black beard, in chain mail with a notched shield on one arm.
- Allies and organizations: The Bell Stair watch, and the three quarry workers Granite brought up the stair.
- Faction: Bell Stair watch
- Additional features and traits: Takes escort work through tunnels and old forts. Counts heads at every stop.
- Treasure: Replacement shield with eleven notches cut inside the rim, a gift from the quarry workers.

## Spellcasting

No spellcasting, spells, or spell slots.

## Full Backstory

The first night Granite stood watch at the Bell Stair, an older guard taught them to count footsteps by resting a palm against the wall. A boot came through as a dull knock. A loaded cart felt like a long shiver. Granite spent the next few months losing at dice in the watchroom and learning which sounds belonged to the stair.

During the spring thaw, a support cracked under the lower landing. The watch captain called everyone up, then ordered the gate barred. With a hand on the stone, Granite felt three more sets of footsteps below. Two quarry workers were carrying a third between them. Granite took their shield down the stair and braced a loose handrail with it while the workers edged past. The youngest froze halfway up. Granite asked them to count the steps aloud, one at a time. They reached the gate on eleven. The landing gave way before anyone could go back for the shield.

At the next watch supper, the workers gave Granite a replacement shield with eleven little notches cut inside the rim. Granite still runs a thumb over them on unfamiliar stairs. They take escort work now, especially through tunnels and old forts. When the party stops to count heads, Granite asks whose footsteps they heard last.
