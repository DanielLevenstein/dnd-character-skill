"""Refresh derived values in a Character Notes JSON companion."""

import argparse
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile


ABILITIES = "strength dexterity constitution intelligence wisdom charisma".split()
SKILL_ABILITIES = {
    "acrobatics": "dexterity", "animal_handling": "wisdom", "arcana": "intelligence",
    "athletics": "strength", "deception": "charisma", "history": "intelligence",
    "insight": "wisdom", "intimidation": "charisma", "investigation": "intelligence",
    "medicine": "wisdom", "nature": "intelligence", "perception": "wisdom",
    "performance": "charisma", "persuasion": "charisma", "religion": "intelligence",
    "sleight_of_hand": "dexterity", "stealth": "dexterity", "survival": "wisdom",
}
CALCULATED_KEYS = {
    "mods", "pb", "save_mods", "skill_mods", "init", "passive", "ac", "hp",
    "attack", "dc", "attacks", "slots", "speed", "spellcasting_modifier",
    "hit_dice_total", "hit_dice_remaining",
}
PROFICIENCY = {"none": 0, "half": 1, "full": 2, "double": 4}
GRIP_LABELS = {"one_handed": "(1H)", "two_handed": "(2H)"}


def attack_name(name, grip):
    if grip is None:
        return name
    if grip not in GRIP_LABELS:
        raise ValueError(f"Choose one_handed or two_handed for {name}.")
    return f"{name} {GRIP_LABELS[grip]}"


def integer(value):
    if type(value) is not int:
        raise ValueError("Calculation inputs must use integer numbers.")
    return value


def skill_key(name):
    return re.sub(r"[^a-z]+", "_", name.strip().lower())


def bonus(proficiency, rank, flat=0):
    if rank == "none":
        return integer(flat)
    if proficiency is None:
        return None
    return proficiency * PROFICIENCY[rank] // 2 + integer(flat)


def add(*values):
    return sum(values) if all(value is not None for value in values) else None


def calculate_ability_scores(history):
    """Calculate scores from confirmed base scores and individually cited increases."""
    if not isinstance(history, dict):
        raise ValueError("Ability score history must be an object.")
    base = history.get("base_scores")
    if base is not None and (not isinstance(base, list) or len(base) != len(ABILITIES)):
        raise ValueError("Supply six base ability scores in sheet order, with nulls for pending scores.")
    scores = ([None] * len(ABILITIES) if base is None else
              [integer(value) if value is not None else None for value in base])
    increases = history.get("increases")
    if increases is None:
        return [None] * len(ABILITIES)
    if not isinstance(increases, list):
        raise ValueError("Ability score increases must be a list of cited entries.")
    seen = set()
    for number, entry in enumerate(increases, 1):
        if not isinstance(entry, dict) or entry.get("ability") not in ABILITIES:
            raise ValueError(f"Ability score increase {number} must name a full lowercase ability.")
        ability = entry["ability"]
        amount = integer(entry.get("amount"))
        if amount <= 0:
            raise ValueError(f"Ability score increase {number} must have a positive amount.")
        for key in ("source", "reference"):
            if not isinstance(entry.get(key), str) or not entry[key].strip():
                raise ValueError(f"Ability score increase {number} ({ability}) needs a {key}.")
        level = entry.get("level")
        if level is not None and integer(level) < 1:
            raise ValueError(f"Ability score increase {number} must have a positive character level.")
        identity = (ability, entry["source"].strip().casefold(), level)
        if identity in seen:
            raise ValueError(f"Duplicate ability score increase for {ability} from {entry['source']}.")
        seen.add(identity)
        index = ABILITIES.index(ability)
        scores[index] = add(scores[index], amount)
    return scores


def calculate(data):
    """Calculate confirmed inputs. A null calculation group clears its dependent totals."""
    inputs = data.get("calculation_inputs")
    if not isinstance(inputs, dict):
        raise ValueError("Provide a calculation_inputs object for the confirmed rule inputs.")
    calculated = dict(data)
    level = data.get("level")
    if (levels := inputs.get("class_levels")) is not None:
        if any(integer(value) < 1 for value in levels if value is not None):
            raise ValueError("Each confirmed class level must be at least 1.")
        level = sum(levels) if levels and None not in levels else None
        calculated["level"] = level
    if level is not None and not 1 <= integer(level) <= 20:
        raise ValueError("Total character level must be 1 through 20.")

    scores = data.get("scores")
    if "ability_score_history" in data:
        scores = calculate_ability_scores(data["ability_score_history"])
        calculated["scores"] = scores
    scores = [None] * len(ABILITIES) if scores is None else scores
    if len(scores) != len(ABILITIES):
        raise ValueError("Supply six ability scores in sheet order, with nulls for pending scores.")
    mods = [(integer(value) - 10) // 2 if value is not None else None for value in scores]
    modifiers = dict(zip(ABILITIES, mods, strict=True))
    pb = 2 + (level - 1) // 4 if level is not None else None
    calculated.update(mods=mods, pb=pb)
    hit_die = data.get("hd")
    spent = data.get("hd_spent")
    calculated["hit_dice_total"] = f"{level}{hit_die}" if level is not None and hit_die else None
    calculated["hit_dice_remaining"] = (
        f"{level - integer(spent)}{hit_die}" if calculated["hit_dice_total"] and spent is not None else None
    )

    def modifier(ability):
        return modifiers[ability.strip().lower()]

    saves = data.get("saves")
    if (rule := inputs.get("saving_throws")) is not None and saves is not None:
        if not isinstance(saves, str) or re.fullmatch(r"[0-5]*", saves) is None:
            raise ValueError("Use a string of ability indices from 0 through 5 for saves.")
        adjustments = rule.get("bonuses", {})
        calculated["save_mods"] = [
            add(modifier(ability), bonus(pb, "full" if str(index) in saves else "none", adjustments.get(ability, 0)))
            for index, ability in enumerate(ABILITIES)
        ]
    else:
        calculated["save_mods"] = None

    calculated["skill_mods"] = None
    if (rule := inputs.get("skill_checks")) is not None and data.get("skills") is not None:
        trained = set(map(skill_key, data["skills"]))
        expertise = set(map(skill_key, rule.get("expertise", [])))
        if not expertise <= trained <= SKILL_ABILITIES.keys():
            raise ValueError("Skill expertise must name confirmed proficient skills.")
        adjustments = rule.get("bonuses", {})
        ranks = dict.fromkeys(SKILL_ABILITIES, "half" if rule.get("half_proficiency") else "none")
        ranks.update(dict.fromkeys(trained, "full"))
        ranks.update(dict.fromkeys(expertise, "double"))
        calculated["skill_mods"] = [
            add(modifier(ability), bonus(pb, ranks[skill], adjustments.get(skill, 0)))
            for skill, ability in SKILL_ABILITIES.items()
        ]

    initiative = inputs.get("initiative")
    calculated["init"] = (
        add(modifier("dexterity"), bonus(pb, initiative.get("proficiency", "none"), initiative.get("bonus", 0)),
            *(modifier(ability) for ability in initiative.get("extra_abilities", [])))
        if initiative is not None else None
    )
    passive = inputs.get("passive_perception")
    skills = calculated["skill_mods"]
    calculated["passive"] = (
        add(10, skills[list(SKILL_ABILITIES).index("perception")], integer(passive.get("bonus", 0)))
        if passive is not None and skills is not None else None
    )

    armor = inputs.get("armor_class")
    calculated["ac"] = None
    if armor is not None:
        dexterity = modifier("dexterity") if armor.get("dexterity", False) else 0
        if dexterity is not None and (cap := armor.get("dexterity_cap")) is not None:
            dexterity = min(dexterity, integer(cap))
        shield_bonus = 0
        if (equipped_bonus := armor.get("shield_bonus")) is not None:
            shield = data.get("shield")
            if shield is not None and type(shield) is not bool:
                raise ValueError("Record shield as true, false, or null for pending.")
            shield_bonus = None if shield is None else integer(equipped_bonus) * shield
        calculated["ac"] = add(integer(armor["base"]), dexterity, integer(armor.get("bonus", 0)),
                               shield_bonus,
                               *(modifier(ability) for ability in armor.get("extra_abilities", [])))

    hp = inputs.get("hit_points")
    calculated["hp"] = None
    constitution = modifier("constitution")
    if hp is not None and level is not None and constitution is not None:
        rolls = hp["die_values"]
        if len(rolls) == level and None not in rolls:
            per_level = integer(hp.get("per_level_bonus", 0))
            calculated["hp"] = sum(max(1, integer(roll) + constitution) + per_level for roll in rolls) + integer(hp.get("bonus", 0))

    casting = inputs.get("spellcasting")
    calculated["spellcasting_modifier"] = calculated["attack"] = calculated["dc"] = None
    if casting is not None and data.get("casting"):
        calculated["spellcasting_modifier"] = modifier(data["casting"])
        spell_modifier = add(calculated["spellcasting_modifier"], pb)
        calculated["attack"] = add(spell_modifier, integer(casting.get("attack_bonus", 0)))
        calculated["dc"] = add(8, spell_modifier, integer(casting.get("dc_bonus", 0)))

    calculated["attacks"] = None
    if (profiles := inputs.get("attack_profiles")) is not None:
        rows = []
        for profile in profiles:
            name = attack_name(profile["name"], profile.get("grip"))
            if re.search(r"\bor\b", profile["dice"], re.IGNORECASE):
                raise ValueError(f"Record separate damage profiles or choose one damage mode for {name}.")
            ability = modifier(profile["ability"])
            roll = add(ability, bonus(pb, profile["proficiency"], profile.get("attack_bonus", 0)))
            label = None
            if roll is not None:
                label = f"DC {8 + roll}" if profile.get("save_dc") else f"{roll:+d}"
            damage = add(ability if profile.get("add_ability_to_damage", True) else 0,
                         integer(profile.get("damage_bonus", 0)))
            damage_text = None
            if damage is not None:
                adjustment = f"{damage:+d}" if damage else ""
                damage_text = f"{profile['dice']}{adjustment} {profile['damage_type']}".strip()
            rows.append([name, label, damage_text, profile.get("notes", "")])
        calculated["attacks"] = rows

    slots = inputs.get("spell_slots")
    calculated["slots"] = None
    if slots is not None and (slot_level := slots.get("level", level)) is not None:
        row = slots["rows"].get(str(integer(slot_level)))
        if row is not None:
            calculated["slots"] = list(map(integer, row))

    speed = inputs.get("walking_speed")
    calculated["speed"] = (
        f"{integer(speed['base']) + integer(speed.get('bonus', 0))} ft." if speed is not None else None
    )
    return calculated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("companion", type=Path, help="The companion JSON file to update.")
    parser.add_argument("--output", type=Path, help="Fresh destination for the calculated companion")
    parser.add_argument("--base-score", nargs=2, action="append", metavar=("ABILITY", "VALUE"),
                        help="Set a confirmed base score by name. Repeat to apply a batch.")
    args = parser.parse_args()
    path = args.companion
    from file_safety import UnsafeWrite, check_new_output
    try:
        if args.output:
            check_new_output(args.output)
        else:
            check_new_output(path, allow_existing=True)
            if "output" in path.resolve().parts or re.search(r"_\d+$", path.stem):
                parser.error("Use --output with a fresh path to preserve this version.")
    except UnsafeWrite as error:
        parser.error(f"{error} Copy the companion to a new version in output/ and calculate there.")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        inputs = data
        if args.base_score:
            history = data.get("ability_score_history")
            if not isinstance(history, dict):
                raise ValueError("Base score edits require a recorded ability score history.")
            base = history.get("base_scores")
            if base is None:
                base = [None] * len(ABILITIES)
            if not isinstance(base, list) or len(base) != len(ABILITIES):
                raise ValueError("Expected six recorded base scores.")
            base = base.copy()
            for name, value in args.base_score:
                if name.lower() not in ABILITIES:
                    raise ValueError(f"Unknown ability: {name}")
                base[ABILITIES.index(name.lower())] = int(value)
            inputs = {**data, "ability_score_history": {**history, "base_scores": base}}
        result = calculate(inputs)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8") as stream:
                json.dump(result, stream, indent=2, ensure_ascii=False)
                stream.write("\n")
        elif data != result:
            with NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
                candidate = Path(temporary.name)
            try:
                candidate.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                candidate.chmod(path.stat().st_mode & 0o777)
                candidate.replace(path)
            finally:
                candidate.unlink(missing_ok=True)
        if args.base_score:
            changes = {key: value for key, value in result.items()
                       if key != "ability_score_history" and value != data.get(key)}
            print(json.dumps({"base_scores": base, "changed": changes}, ensure_ascii=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        parser.exit(1, f"Could not calculate character data: {error}\n")


if __name__ == "__main__":
    main()
