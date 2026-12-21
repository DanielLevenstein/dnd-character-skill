"""Save the character notes: refresh the hidden JSON from them, then calculate.

The notes hold the player's choices. The JSON also holds values the notes have no line for, such as
calculation inputs, current HP and private notes. Those are kept as they are.
"""
from file_safety import check_output
import argparse
import json
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile
from types import ModuleType, SimpleNamespace

try:
    import pymupdf  # noqa: F401
except ImportError:
    # Only sheets need PyMuPDF. Saving must also work without it, so stand in for the one font loaded on import.
    sys.modules["pymupdf"] = ModuleType("pymupdf")
    sys.modules["pymupdf"].Font = lambda name: SimpleNamespace(buffer=b"")

from calculate_character_data import ABILITIES, CALCULATED_KEYS, calculate, calculate_ability_scores
from private_notes import plain
from fill_base_sheet import LAYOUTS, TEMPLATES, check_spells, normalize_layout, notes_companion, section, spell_entries

UNNAMED = "Unnamed Character"
SNAPSHOT = "saved_from_notes"
TRAITS = {"alignment": "alignment", "personality traits": "traits", "ideals": "ideals", "bonds": "bonds",
          "flaws": "flaws", "appearance": "appearance", "age": "age", "height": "height", "weight": "weight",
          "eyes": "eyes", "skin": "skin", "hair": "hair", "allies & organizations": "allies", "faction": "faction",
          "treasure": "treasure", "additional features & traits": "extra_features"}
COINS = ("cp", "sp", "ep", "gp", "pp")
CASTING = {"bard": "charisma", "paladin": "charisma", "sorcerer": "charisma", "warlock": "charisma",
           "cleric": "wisdom", "druid": "wisdom", "ranger": "wisdom", "artificer": "intelligence", "wizard": "intelligence"}
SCORE = r"\b(Str|Dex|Con|Int|Wis|Cha)[a-z]*"


def blank(text):
    return text is None or re.fullmatch(r"(?:none\.?|(?:pending|tbd)\b.*)?", text.strip(), re.I | re.S) is not None


def label(text, name):
    """The value of a `Label: value` line, or None when the notes have no such line."""
    match = re.search(rf"^(?:- )?(?:\*\*)?{re.escape(name)}:(?:\*\*)?[ \t]*(.*)$", text, re.MULTILINE | re.IGNORECASE)
    return match[1].strip() if match else None


def ability(short):
    return next(name for name in ABILITIES if name.startswith(short.casefold()))


def heading_block(note, title):
    match = re.search(rf"^(#+) {re.escape(title)}[ \t]*\n(.*?)(?=^#{{1,4}} |\Z)", note,
                      re.MULTILINE | re.DOTALL | re.IGNORECASE)
    return match[2] if match else None


def weapons(note):
    """Weapon rows as {name, kind, bonus, damage, notes}, or None without a Weapons heading."""
    block = heading_block(note, "Weapons")
    if block is None:
        return None
    entries = [(name.strip(), (text.strip().splitlines() or [""])[0].split("|"))
               for name, text in re.findall(r"^##### ([^\n]+)\n(.*?)(?=^##### |\Z)", block, re.MULTILINE | re.DOTALL)]
    if not entries:
        # Also read one weapon per line, such as "Sickle | +1 | 1d4-1 Slashing | 5 ft."
        lines = [line.lstrip("- ").split("|") for line in block.splitlines() if "|" in line]
        entries = [(cells[0].strip(), ["", *cells[1:]]) for cells in lines]
        # And older lists, such as "- Dagger: +4 to hit, 1d4+2 piercing, thrown 20/60 ft."
        entries += [(name.strip(), ["", *rest]) for name, *rest in re.findall(
            r"^- ([^:|\n]+): ([+\-−]\d+) to hit, ([^,.\n]+)[,.]? *([^\n]*)$", block, re.MULTILINE)]
    rows = []
    for name, cells in entries:
        cells = [cell.strip() for cell in cells]
        cells += [""] * (4 - len(cells))
        bonus = re.search(r"[+\-−]\s*\d+", cells[1])
        rows.append({"name": name, "kind": cells[0].casefold(),
                     "bonus": f"{int(bonus[0].replace('−', '-').replace(' ', '')):+d}" if bonus else None,
                     "damage": None if blank(cells[2]) else cells[2],
                     "notes": "; ".join(cell for cell in cells[3:] if not blank(cell))})
    return rows


def read_notes(note):
    """Read every choice the notes record. A key is absent when the notes have no line for it."""
    values, problems = {}, []
    summary = note.split("# CHARACTER ABILITIES")[0]
    text = label(summary, "Current layout")
    if not blank(text):
        layout = normalize_layout(text)
        if layout in LAYOUTS:
            values["layout"] = layout
        else:
            problems.append(f"Current layout {text!r} is not a known layout")
    text = label(summary, "Class")
    if text is not None:
        # One class, or several such as "Fighter 5 (Champion) / Wizard 3".
        parts = [re.fullmatch(r"([A-Za-z' -]+?),?(?: level)? (\d+|Pending)(?:,? *\(?([A-Za-z' -]+)\)?)?", part.strip(), re.I)
                 for part in re.split(r"[/+&;]|,(?!\s*level\b)(?=[^,]*\d)", text, flags=re.I)]
        if blank(text):
            values.update(cls=None, level=None, sub=None, class_levels=None)
        elif text.strip().casefold() in {*CASTING, "barbarian", "fighter", "monk", "rogue"}:
            # The class alone. Older notes keep the level and subclass on their own lines.
            level, subclass = label(summary, "Level"), label(summary, "Subclass")
            values.update(cls=text.strip(), level=int(level) if level and level.strip().isdigit() else None,
                          sub=None if blank(subclass) else subclass.strip(), class_levels=None)
        elif all(parts):
            levels = [int(part[2]) if part[2].isdigit() else None for part in parts]
            # "Ranger 5 (Subclass pending)" has no subclass yet.
            subs = [part[3].strip() for part in parts if not blank(part[3]) and not re.search(r"\b(?:pending|tbd)\b", part[3], re.I)]
            values.update(cls=" / ".join(part[1].strip() for part in parts), sub=" / ".join(subs) or None,
                          level=None if None in levels else sum(levels),
                          class_levels=levels if len(levels) > 1 else None)
        else:
            problems.append(f"Class {text!r} should look like 'Ranger 3 (Hunter)' or 'Fighter 5 (Champion) / Wizard 3'")
    for name, key in (("Race", "species"), ("Background", "bg")):
        if (text := label(summary, name)) is not None:
            values[key] = None if blank(text) else text
    if (text := label(summary, "Hit Die")) is not None:
        die = re.search(r"d(?:6|8|10|12)\b", text)
        values["hd"] = die[0] if die else None
        if not die and not blank(text):
            problems.append(f"Hit Die {text!r} should name a die such as d10")
    if (text := label(summary, "Base Ability Scores")) is not None:
        scores = {ability(name): int(value) for name, value in re.findall(SCORE + r" (\d+)", text)}
        values["base_scores"] = [scores.get(name) for name in ABILITIES] if scores else None
        if not scores and not blank(text):
            problems.append("Base Ability Scores should look like 'Str 15, Dex 13, ...'")
    lines = [label(summary, f"{kind} Bonuses") for kind in ("Class", "Ancestry", "Background")]
    if None not in lines:
        increases = []
        for text in lines:
            found = list(re.finditer(SCORE + r" \+(\d+)", text))
            for match in found:
                source = re.search(r"\(([^)]+)\)", text[match.end():])
                if not source:
                    problems.append(f"Ability bonus {match[0]!r} needs its source in brackets")
                    continue
                increases.append([ability(match[1]), int(match[2]), source[1].strip()])
            if not found and not blank(text) and not re.match(r"none\b", text, re.I):
                problems.append(f"Ability bonus {text!r} should look like 'Str +2 (Soldier background)'")
        # An empty or pending line leaves the increases open. `None` confirms there are none.
        values["increases"] = increases if all(
            text and "pending" not in text.casefold() for text in lines) else None
    for name, text in re.findall(r"^(?:- )?([^:\n]+):[ \t]*(.*)$", section(note, "Traits & Other Fields"), re.MULTILINE):
        if key := TRAITS.get(name.strip().casefold()):
            values[key] = None if blank(text) else text.strip()
    if (block := heading_block(note, "Equipment")) is not None:
        gear = []
        for line in block.splitlines():
            if re.match(r"\s*(?:Coins:\s*)?[CSEGP]P:", line, re.I):
                for coin in COINS:
                    amount = re.search(rf"\b{coin}:[ \t]*([\d,]+)", line, re.I)
                    values[coin] = int(amount[1].replace(",", "")) if amount else None
            elif not blank(line):
                gear.append(re.sub(r"^\s*(?:- )?(?:Equipment: )?", "", line).strip())
        values["gear"] = "\n".join(gear) or None
    if (rows := weapons(note)) is not None:
        values["weapons"] = rows
        if not rows and not blank(heading_block(note, "Weapons")):
            problems.append("Weapons need a '##### Name' heading each, then 'Ranged | +5 to hit | 1d8+3 Piercing | 150/600 ft. | Properties'")
    if re.search(r"^### Prepared Spells[ \t]*$", section(note, "Spells"), re.MULTILINE | re.IGNORECASE):
        usable = {name for name, *_ in spell_entries(note)}
        groups, group = {"cantrips": [], "prepared": [], "unprepared": []}, None
        always = []
        for title, text in re.findall(r"^#{3,5} ([^\n]+)\n(.*?)(?=^#{3,5} |\Z)", section(note, "Spells") + "\n",
                                      re.MULTILINE | re.DOTALL):
            title = title.strip()
            key = title.casefold().removesuffix(" spells")
            key = "unprepared" if key == "spellbook (not prepared)" else key  # Older heading.
            if key in groups:
                group = key
            elif group and not re.fullmatch(r"Level \d+(?: spells)?", title, re.I):
                groups[group].append(title)
                if re.search(r"^(?:\*\*)?Granted by:.*always prepared", text, re.MULTILINE | re.I):
                    always.append(title)
                if title not in usable:
                    problems.append(f"{title} has no usable spell text yet")
        values.update(groups, always_noted=always)
    return values, problems


def stored(data, key):
    """The JSON's current value for something the notes record."""
    history = data.get("ability_score_history")
    if key in ("base_scores", "increases"):
        value = history.get(key) if isinstance(history, dict) else None
        if key == "increases" and value is not None:
            value = [[entry["ability"], entry["amount"], entry["source"]] for entry in value]
        return value
    if key == "class_levels":
        levels = (data.get("calculation_inputs") or {}).get(key)
        return levels if levels and len(levels) > 1 else None
    return data.get(key)


def same(left, right):
    def plain(value):
        if isinstance(value, str):
            return " ".join(value.casefold().split())
        return [plain(item) for item in value] if isinstance(value, list) else value

    def increase(value):
        return isinstance(value, list) and value and all(isinstance(item, list) and len(item) == 3 for item in value)

    empty = (None, [], "")
    if left in empty or right in empty:
        return left in empty and right in empty
    left, right = plain(left), plain(right)
    if increase(left) and increase(right):
        # A source may be shortened in one file, such as "Acolyte" for "Acolyte background".
        return len(left) == len(right) and all(
            one[:2] == two[:2] and (one[2] in two[2] or two[2] in one[2])
            for one, two in zip(sorted(left), sorted(right), strict=True))
    return left == right


def unchanged(key, left, right):
    """Like same(), but an empty list of increases confirms there are none, while None is still open."""
    return same(left, right) and (key != "increases" or (left is None) == (right is None))


def merge(data, values, messages=None):
    """Copy the notes' choices into the JSON. Keep a value edited by hand in the JSON and report it."""
    data, problems = dict(data), []
    messages = [] if messages is None else messages
    before = data.get(SNAPSHOT) or {}
    wording = dict(before.get("kept_wording") or {})  # JSON text that already differed at the first save.
    names = {"cls": "class", "bg": "background", "sub": "subclass", "hd": "Hit Die", "base_scores": "base ability scores",
             "increases": "ability score increases", "gear": "equipment"}
    kept = dict(before)
    for key, value in values.items():
        if key in ("weapons", "always_noted"):
            continue
        old = stored(data, key)
        if key in ("base_scores", "increases") and not isinstance(data.get("ability_score_history"), dict):
            continue  # Imported final scores have no history to rebuild.
        if key == "class_levels" and not isinstance(data.get("calculation_inputs"), dict):
            continue
        if unchanged(key, old, value):
            kept[key] = value
            wording.pop(key, None)
            continue
        if key in wording and same(old, wording[key]) and same(value, before.get(key)):
            continue
        if not before and old and value and key in {"gear", *TRAITS.values()}:
            kept[key], wording[key] = value, old
            messages.append(f"The {names.get(key, key)} text differs between the two files. The JSON wording was kept: {old!r}")
            continue
        edited = not unchanged(key, old, wording.get(key, before[key])) if key in before else old not in (None, [], "") and not (
            key == "layout" and not before)
        if edited:
            problems.append(f"{names.get(key, key)} is {old!r} in the JSON but {value!r} in the notes. "
                            "The JSON value was kept. Make them match")
            continue
        kept[key] = value
        wording.pop(key, None)
        if key == "class_levels":
            data["calculation_inputs"] = {**data["calculation_inputs"], key: value}
            continue
        if key == "increases" and value is not None:
            cited = {(entry["ability"], entry["amount"], entry["source"]): entry
                     for entry in data["ability_score_history"].get("increases") or []}
            value = [cited.get(tuple(entry)) or dict(zip(("ability", "amount", "source"), entry),
                                                     reference="Character Notes, Ability Score Calculation")
                     for entry in value]
        if key in ("base_scores", "increases"):
            data["ability_score_history"] = {**data["ability_score_history"], key: value}
        else:
            data[key] = value
    if "prepared" in values:
        prepared = data.get("prepared") or []
        data["always_prepared"] = [name for name in dict.fromkeys(
            [*(data.get("always_prepared") or []), *values["always_noted"]]) if name in prepared]
    inputs = data.get("calculation_inputs")
    if isinstance(inputs, dict) and len(inputs.get("class_levels") or []) == 1:
        data["calculation_inputs"] = {**inputs, "class_levels": [data.get("level")]}
    kept.pop("kept_wording", None)
    data[SNAPSHOT] = {**kept, "kept_wording": wording} if wording else kept
    return data, problems


def damage_parts(text):
    """Split "1d8+3 Piercing" into its dice, modifier and type."""
    match = re.match(r"(\d+(?:d\d+)?)\s*([+\-−]\s*\d+)?\s*([A-Za-z]+)", text or "")
    return match and (match[1], int((match[2] or "0").replace("−", "-").replace(" ", "")), match[3].casefold())


def default_ability(row, scores):
    if row["kind"].startswith("ranged"):
        return "dexterity"
    dexterous = "finesse" in row["notes"].casefold() and (scores["dexterity"] or 0) > (scores["strength"] or 0)
    return "dexterity" if dexterous else "strength"


def bare(name):
    return re.sub(r" \([12]H\)$", "", name).casefold()


def merge_weapons(data, rows):
    """Carry weapon edits from the notes into the attack profiles. Special rules in a profile are kept."""
    messages, problems = [], []
    inputs = data.get("calculation_inputs")
    before = {row["name"].casefold(): row for row in (data.get(SNAPSHOT) or {}).get("weapons") or []}
    removed = before.keys() - {row["name"].casefold() for row in rows}
    # Damage that went back to Pending also clears the old attack.
    removed |= {row["name"].casefold() for row in rows
                if not row["damage"] and (before.get(row["name"].casefold()) or {}).get("damage")}
    kept = {row["name"].casefold(): row for row in rows}
    attacks = [list(row) for row in data.get("attacks") or [] if bare(row[0]) not in removed]
    managed = isinstance(inputs, dict)
    profiles = [dict(entry) for entry in (inputs.get("attack_profiles") if managed else None) or []
                if entry["name"].casefold() not in removed]
    past_scores = dict(zip(ABILITIES, data.get("scores") or [None] * 6))
    history = data.get("ability_score_history")
    scores = dict(zip(ABILITIES, calculate_ability_scores(history))) if managed and history else past_scores
    for row in rows:
        key, damage = row["name"].casefold(), damage_parts(row["damage"])
        old = before.get(key)
        if not managed:
            matches = [attack for attack in attacks if bare(attack[0]) == key]
            if old and old != row and len(matches) == 1:
                matches[0][1:] = [row["bonus"], row["damage"], row["notes"]]
            elif old and old != row and matches:
                problems.append(f"{row['name']} changed in the notes but has {len(matches)} attack rows. Update them in the JSON")
                kept[key] = old
            elif not old and matches:
                saved = [damage_parts(attack[2]) for attack in matches]
                if damage and all(saved) and (damage[0], damage[2]) not in {(part[0], part[2]) for part in saved}:
                    problems.append(f"{row['name']} is {row['damage']} in the notes but {matches[0][2]} in the JSON attacks. "
                                    "Make them match")
                    del kept[key]
                elif len(matches) == 1 and not same(row["notes"], (matches[0] + [""] * 4)[3] or ""):
                    messages.append(f"The {row['name']} details differ between the two files. The JSON wording was kept: "
                                    f"{(matches[0] + [''] * 4)[3]!r}")
            continue
        found = [entry for entry in profiles if entry["name"].casefold() == key]
        if not found:
            if damage:
                used = default_ability(row, scores)
                profiles.append({"name": row["name"], "ability": used, "proficiency": "full", "dice": damage[0],
                                 "damage_type": damage[2], "notes": row["notes"]})
                messages.append(f"{row['name']}: using {used.title()} with proficiency. "
                                "If that is wrong, correct its attack_profiles entry in the JSON.")
            continue
        if len(found) == 1 and None in (past_scores["strength"], past_scores["dexterity"]):
            # The first scores can change the default for a finesse weapon added before them.
            if found[0]["ability"] == default_ability(row, past_scores) != default_ability(row, scores):
                found[0]["ability"] = default_ability(row, scores)
                messages.append(f"{row['name']}: now using {found[0]['ability'].title()}.")
        if not damage or old == row:
            continue
        past = old and damage_parts(old["damage"])
        stale = [entry for entry in found if (entry["dice"], entry["damage_type"].casefold()) != (damage[0], damage[2])]
        if len(found) == 1 and past and (found[0]["dice"], found[0]["damage_type"].casefold()) == (past[0], past[2]):
            entry = found[0]
            if entry["ability"] == default_ability(old, scores):
                entry["ability"] = default_ability(row, scores)
            entry.update(dice=damage[0], damage_type=damage[2])
            if same(entry.get("notes"), old["notes"]):
                entry["notes"] = row["notes"]
            elif old["notes"] != row["notes"]:
                problems.append(f"{row['name']} has other notes in the JSON: {entry.get('notes')!r}. Update its attack_profiles entry")
                kept[key] = old
        elif len(stale) == len(found) or old:
            values = " and ".join(f"{entry['dice']} {entry['damage_type']}" for entry in found)
            problems.append(f"{row['name']} is {row['damage']}, {row['notes']} in the notes but {values} in the JSON "
                            "attack_profiles. Make them match")
            # Report it again, and stop exports, until someone settles it.
            if old:
                kept[key] = old
            else:
                del kept[key]
        elif len(found) == 1 and not same(found[0].get("notes"), row["notes"]):
            messages.append(f"The {row['name']} details differ between the two files. The JSON wording was kept: "
                            f"{found[0].get('notes')!r}")
    if managed:
        data["calculation_inputs"] = {**inputs, "attack_profiles": profiles or None}
    data["attacks"] = attacks or None
    data[SNAPSHOT] = {**(data.get(SNAPSHOT) or {}), "weapons": [kept[row["name"].casefold()] for row in rows if row["name"].casefold() in kept]}
    return messages, problems


def finish_weapons(data, rows):
    """After calculating, keep every weapon on the attack list and compare its totals with the notes."""
    problems, attacks = [], list(data.get("attacks") or [])
    for row in rows:
        matches = [attack for attack in attacks if bare(attack[0]) == row["name"].casefold()]
        if not matches:
            attacks.append([row["name"], row["bonus"], row["damage"], row["notes"]])
            if not row["damage"]:
                problems.append(f"{row['name']} needs its damage in the notes, such as '1d8 Piercing'")
            continue
        written, totals = damage_parts(row["damage"]), [damage_parts(attack[2]) for attack in matches]
        wrong_damage = written and written[1] and any(totals) and written[1] not in {total[1] for total in totals if total}
        if matches[0][1] and (row["bonus"] not in {attack[1] for attack in matches} or wrong_damage):
            problems.append(f"{row['name']} is {row['bonus'] or 'pending'}, {row['damage']} in the notes but calculates as "
                            f"{matches[0][1]}, {matches[0][2]}. Correct the notes, or record the special rule")
    data["attacks"] = attacks or None
    return problems


def write(path, text, *, new=False):
    check_output(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as temporary:
        temporary.write(text)
    candidate = Path(temporary.name)
    try:
        candidate.chmod(path.stat().st_mode & 0o777 if path.exists() else 0o644)
        if new:
            os.link(candidate, path)
        else:
            candidate.replace(path)
    finally:
        candidate.unlink(missing_ok=True)


def to_json(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def log(note, line):
    match = re.search(r"^## Questions and Answers[ \t]*\n.*?(?=^#{1,2} |\Z)", note, re.MULTILINE | re.DOTALL | re.I)
    if not match:
        return f"{note.rstrip()}\n\n## Questions and Answers\n\n- **Recorded** {line}\n"
    return f"{note[:match.end()].rstrip()}\n- **Recorded** {line}\n{note[match.end():]}"


def title(note):
    match = re.search(r"^# ([^\n]+)$", note, re.MULTILINE)
    return match[1].strip() if match else None


def new_character(root):
    """Save a blank pair under the next free placeholder name."""
    folder = Path(root).resolve(strict=True) / "output/character_notes"
    open_pairs = [path.name for path in sorted(folder.glob(f"{UNNAMED}*.md"))
                  if not re.search(rf"^- \*\*Recorded\*\* {UNNAMED}(?: \d+)? was named ", path.read_text(encoding="utf-8"), re.M)]
    number = 1
    while True:
        name = UNNAMED if number == 1 else f"{UNNAMED} {number}"
        path = folder / f"{name}.md"
        if not path.exists() and not notes_companion(path).exists():
            break
        number += 1
    note = (TEMPLATES / "Character Notes Template.md").read_text(encoding="utf-8").lstrip()
    note = re.sub(r"^# [^\n]+", f"# {name}", note, count=1)
    note = re.sub(r"^##### [^\n]+\n.*?(?=^#|\Z)", "", note, flags=re.MULTILINE | re.DOTALL)  # Example entries.
    note = re.sub(r"^#### Spell Level[ \t]*\n+", "", note, flags=re.MULTILINE)
    note = re.sub(r"^Pack: [^\n]+\n+", "", note, flags=re.MULTILINE)
    note = re.sub(r"^CP: 0 \|[^\n]+", "CP: | SP: | EP: | GP: | PP:", note, flags=re.MULTILINE)
    data = json.loads((TEMPLATES / "Character Notes Template.json").read_text(encoding="utf-8"))
    data["name"] = None
    write(path, note, new=True)
    write(notes_companion(path), to_json(data), new=True)
    return path, open_pairs


def rename(path, name):
    """Copy a pair to a new name and log it in both notes. The original pair is kept."""
    name = " ".join(name.split())
    if not name or name.startswith(".") or re.search(r'[/\\:*?"<>|]', name):
        raise ValueError("Use a character name that can be a filename.")
    target, companion = path.with_name(f"{name}.md"), notes_companion(path)
    if target.exists() or notes_companion(target).exists():
        raise ValueError(f"{target.name} already exists. Ask the player which character to continue with.")
    note, data = path.read_text(encoding="utf-8"), json.loads(companion.read_text(encoding="utf-8"))
    unnamed = re.fullmatch(rf"{UNNAMED}(?: \d+)?", path.stem)
    line = f"{path.stem} was {'named' if unnamed else 'renamed to'} {name}."
    write(target, log(re.sub(r"^# [^\n]+", lambda _: f"# {name}", note, count=1, flags=re.MULTILINE), line), new=True)
    write(notes_companion(target), to_json({**data, "name": name}), new=True)
    write(path, log(re.sub(r"^# [^\n]+", lambda _: f"# {path.stem}", note, count=1, flags=re.MULTILINE), line))
    return target


def refresh(path, private=()):
    """Update the JSON beside the notes. Returns (data, problems, messages)."""
    note, companion = path.read_text(encoding="utf-8"), notes_companion(path)
    source = notes_companion(path, allow_legacy=True)
    fresh = not source.is_file()
    original = json.loads((TEMPLATES / "Character Notes Template.json" if fresh else source).read_text(encoding="utf-8"))
    data = dict(original)
    unnamed = re.fullmatch(rf"{UNNAMED}(?: \d+)?", path.stem)
    if fresh or data.get("name") == "Character Name":
        data["name"] = None if unnamed else title(note)
    values, problems = read_notes(note)
    messages = []
    data, conflicts = merge(data, values, messages)
    problems += conflicts
    if private:
        data["private_notes"] = list(dict.fromkeys([*(data.get("private_notes") or []), *private]))
    problems += [f"Private note {text!r} is too short to check for on a sheet. Use at least four words"
                 for text in data.get("private_notes") or [] if len(plain(text).split()) < 4]
    rows = values.get("weapons")
    if any(values.get(key) for key in ("cantrips", "prepared", "unprepared")) and not data.get("casting"):
        # Without a casting ability the sheet has no spells at all.
        if casting := CASTING.get((data.get("cls") or "").casefold()):
            data["casting"] = casting
            messages.append(f"Spells use {casting.title()}, the {data['cls']} casting ability.")
            if isinstance(inputs := data.get("calculation_inputs"), dict) and inputs.get("spellcasting") is None:
                data["calculation_inputs"] = {**inputs, "spellcasting": {}}
    if rows is not None:
        found, conflicts = merge_weapons(data, rows)
        messages += found
        problems += conflicts
    managed = isinstance(data.get("calculation_inputs"), dict)
    if managed:
        data = calculate(data)
    else:
        messages.append("This older character has no calculation inputs. Its recorded totals were kept.")
    if rows is not None:
        problems += finish_weapons(data, rows)
    if "prepared" in values:
        try:
            check_spells(data, note)
        except ValueError as error:
            problems.append(str(error))
    if fresh or data != original or source != companion:
        write(companion, to_json(data))
    changed = {key: data[key] for key in sorted(CALCULATED_KEYS & data.keys()) if data[key] != original.get(key)}
    if managed and changed:
        messages.append("Calculated: " + json.dumps(changed, ensure_ascii=False))
    return data, problems, messages


def check_saved(path):
    """Stop an export when the notes changed after the last save. Older characters were never saved this way."""
    if not notes_companion(path, allow_legacy=True).is_file():
        return
    data = json.loads(notes_companion(path, allow_legacy=True).read_text(encoding="utf-8"))
    if SNAPSHOT not in data:
        return
    values, _ = read_notes(Path(path).read_text(encoding="utf-8"))
    merged, conflicts = merge(data, values)
    keys = [key for key in values if key not in ("weapons", "always_noted") and not unchanged(key, stored(data, key), stored(merged, key))]
    if conflicts or keys or (values.get("weapons") or []) != (data[SNAPSHOT].get("weapons") or []):
        raise ValueError("The notes and JSON differ. Run save_character.py on the notes, fix what it reports, then export.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("notes", type=Path, nargs="?", help="Character notes to save")
    parser.add_argument("--new", type=Path, metavar="PROJECT_ROOT", help="Start a character, with or without a name")
    parser.add_argument("--rename", metavar="NAME", help="Give the character a name or a new name. Keeps the original files.")
    parser.add_argument("--private-note", action="append", default=[], metavar="TEXT",
                        help="Remember something in the JSON that must never appear on a sheet")
    args = parser.parse_args()
    if (args.notes is None) == (args.new is None):
        parser.error("Give the notes file, or --new PROJECT_ROOT.")
    try:
        path = args.notes
        if args.new:
            path, others = new_character(args.new)
            if others:
                print(f"Other unnamed characters: {', '.join(others)}. Ask the player if one of them is this character.")
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"No notes file at {path}")
        heading = title(path.read_text(encoding="utf-8"))
        unnamed = re.fullmatch(rf"{UNNAMED}(?: \d+)?", path.stem)
        if args.rename is None and unnamed and heading and not blank(heading) and heading != path.stem:
            args.rename = heading  # The player or model typed the name into the notes.
        # Save under the current name first, so both copies start complete.
        data, problems, messages = refresh(path, args.private_note)
        if args.rename:
            path = rename(path, args.rename)
        elif not unnamed and heading and data.get("name") and not heading.casefold().startswith(data["name"].casefold()):
            problems.append(f"The notes are titled {heading!r} but this character is {data['name']!r}. "
                            f"To rename, restore the title and run with --rename \"{heading}\"")
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        parser.exit(1, f"Could not save the character: {error}\n")
    print(f"Saved {path}")
    for message in messages:
        print(message)
    if problems:
        parser.exit(1, "Fix these in the notes and save again:\n" + "".join(f"- {problem}.\n" for problem in problems))


if __name__ == "__main__":
    main()
