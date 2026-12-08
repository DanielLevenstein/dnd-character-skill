"""Fill the renamed Classic and Modern form widgets from Character Notes Markdown."""

import argparse
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import pymupdf as pdf

from checkbox_appearances import apply_circle_checkboxes
from normalize_classic_fields import normalize, register_widgets

TEMPLATES = Path(__file__).resolve().parents[1] / "assets/templates"
TEMPLATE_NAMES = {"Classic": "2014", "Modern": "2024"}
ABILITIES = "strength dexterity constitution intelligence wisdom charisma".split()
SKILLS = "acrobatics animal_handling arcana athletics deception history insight intimidation investigation medicine nature perception performance persuasion religion sleight_of_hand stealth survival".split()
CORE = {"character_name", "species", "background", "armor_class", "hit_points_max", "hit_points_current",
        "speed", "initiative", "proficiency_bonus", "passive_perception",
        *(f"{ability}_{suffix}" for ability in ABILITIES for suffix in ("score", "modifier", "save")),
        *(f"{skill}_modifier" for skill in SKILLS)}


def notes_companion(path, *, allow_legacy=False):
    path = Path(path).with_suffix(".json")
    companion = path.parent / ".json" / path.name
    if allow_legacy and not companion.is_file() and path.is_file():
        return path
    return companion


def load_notes(path):
    path = Path(path)
    note = path.read_text(encoding="utf-8")
    companion = notes_companion(path, allow_legacy=True)
    if companion.is_file():
        data = json.loads(companion.read_text(encoding="utf-8"))
    else:
        match = re.search(r"^```json[ \t]*\n(.*?)^```[ \t]*$", note, re.MULTILINE | re.DOTALL)
        if match is None:
            raise ValueError(f"Supply the character data in .json/{companion.name} or a fenced JSON block.")
        data = json.loads(match[1])
    if not isinstance(data, dict) or not {"name", "layout", "ac"} <= data.keys():
        raise ValueError("Character data must include name, layout, and ac.")
    return data, note


def section(note, heading):
    for match in re.finditer(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", note, re.MULTILINE | re.DOTALL):
        if match[1].strip().casefold() == heading.casefold():
            return match[2].strip()
    if heading.casefold() == "full backstory":
        match = re.search(
            r"^#{1,2} Character Backstory[ \t]*\n(.*?)(?=^#{1,6} |\Z)",
            note, re.MULTILINE | re.DOTALL | re.IGNORECASE,
        )
        if match:
            return match[1].strip()
    return ""


def spell_entries(note):
    """Yield spell names, levels, rules text, and their separate source fields."""
    source = section(note, "Spellcasting")
    for heading, text in re.findall(
        r"^#{3,4} ([^\n]+)\n(.*?)(?=^#{3,4} |\Z)",
        source,
        re.MULTILINE | re.DOTALL,
    ):
        if heading.casefold() == "cantrips" or re.fullmatch(
            r"Level (\d+) spells", heading, re.I
        ):
            continue
        if text.strip():
            source_lines = []
            rules_lines = []
            spell_level = None
            for line in text.strip().splitlines():
                source_match = re.fullmatch(
                    r"\s*(?:[-*]\s+)?(?:\*\*)?Sources?:\s*(?:\*\*)?\s*(.+)",
                    line,
                    re.I,
                )
                level_match = re.fullmatch(
                    r"\s*(?:\*\*)?Spell level:\s*(Cantrip|[1-9])\s*(?:\*\*)?\s*",
                    line,
                    re.I,
                )
                if source_match:
                    source_lines.append(source_match[1].strip())
                elif level_match:
                    if spell_level is not None:
                        raise ValueError(f"Spell {heading!r} has multiple spell levels.")
                    spell_level = (
                        0 if level_match[1].casefold() == "cantrip" else int(level_match[1])
                    )
                else:
                    rules_lines.append(line)
            rules = "\n".join(rules_lines).strip()
            if not rules or "|" not in rules.splitlines()[0]:
                continue
            if spell_level is None:
                raise ValueError(
                    f"Spell {heading!r} needs an explicit 'Spell level:' field."
                )
            yield heading, spell_level, rules, source_lines


def weapon_lines(note):
    """Return (name, bonus) for each weapon bullet such as '- Dagger: +5 to hit, ...' in the notes."""
    return re.findall(r"^\s*[-*]\s+([^:\n]+?):\s*([+-]\d+) to hit\b", note, re.MULTILINE)


def template_path(base):
    return TEMPLATES / f"dnd-5e-{TEMPLATE_NAMES[base]}-character-sheet-fillable.pdf"


def field_names(base):
    with pdf.open(template_path(base)) as doc:
        return {w.field_name for page in doc for w in page.widgets()
                if w.field_type in (pdf.PDF_WIDGET_TYPE_TEXT, pdf.PDF_WIDGET_TYPE_CHECKBOX)}


def base_for(data):
    return "Classic" if data["layout"].endswith("Classic") else "Modern"


def values_from_notes(data, note):
    """Project known values. Keys absent from the result stay available for enrichment."""
    base = base_for(data)
    keys = {
        "name": "character_name", "species": "species", "bg": "background", "xp": "experience_points",
        "ac": "armor_class", "hp": "hit_points_max", "speed": "speed", "size": "size",
        "pb": "proficiency_bonus", "init": "initiative", "passive": "passive_perception",
        "summary": "backstory", "gear": "equipment", "gp": "coins_gp", "sp": "coins_sp",
        "casting": "spellcasting_ability", "dc": "spell_save_dc", "attack": "spell_attack_bonus",
        "temp_hp": "hit_points_temporary", "cp": "coins_cp", "ep": "coins_ep", "pp": "coins_pp",
        "alignment": "alignment", "player": "player_name", "appearance": "appearance",
        "traits": "personality_traits", "ideals": "ideals", "bonds": "bonds", "flaws": "flaws",
        "allies": "allies_and_organizations", "treasure": "treasure", "age": "age", "height": "height",
        "weight": "weight", "eyes": "eyes", "skin": "skin", "hair": "hair", "faction": "faction_name",
        "extra_features": "additional_features_and_traits",
    }
    values = {target: data[key] for key, target in keys.items() if data.get(key) is not None}
    for key in ("initiative", "proficiency_bonus", "spell_attack_bonus"):
        if isinstance(values.get(key), int):
            values[key] = f"{values[key]:+d}"
    if data.get("inspiration") is not None:
        values["inspiration" if base == "Classic" else "heroic_inspiration"] = (
            ("1" if data["inspiration"] else "0") if base == "Classic" else bool(data["inspiration"]))
    if data.get("death_saves") is not None:
        successes, failures = data["death_saves"]
        for box in range(1, 4):
            values[f"death_save_success_{box}"] = box <= successes
            values[f"death_save_failure_{box}"] = box <= failures
    if data.get("attuned") is not None:
        items = list(data["attuned"])[:3]
        for box in range(1, 4):
            item, active = items[box - 1] if box <= len(items) else (None, False)
            if item:
                values[f"attuned_item_{box}"] = item
            values[f"attuned_item_{box}_active"] = bool(active)
    if data.get("hp") is not None:
        current = data.get("current_hp")
        values["hit_points_current"] = data["hp"] if current is None else current
    if data.get("cls") and data.get("level") is not None:
        if base == "Classic":
            values["class_and_level"] = f'{data["cls"]} {data["level"]}'
            if data.get("sub"):
                values["class_and_level"] += f' / {data["sub"]}'
        else:
            values.update(character_class=data["cls"], level=data["level"], subclass=data.get("sub"))
        if data.get("hd"):
            values["hit_dice_total"] = f'{data["level"]}{data["hd"]}'
            if data.get("hd_spent") is not None:
                if base == "Classic":
                    values["hit_dice_remaining"] = f'{data["level"] - data["hd_spent"]}{data["hd"]}'
                else:
                    values["hit_dice_spent"] = data["hd_spent"]
    for label, key in (("score", "scores"), ("modifier", "mods"), ("save", "save_mods")):
        entries = data.get(key)
        if entries is None and label == "modifier" and data.get("scores"):
            entries = [(score - 10) // 2 for score in data["scores"]]
        if entries is not None:
            values.update({f"{ability}_{label}": f"{entry:+d}" if label != "score" else entry
                           for ability, entry in zip(ABILITIES, entries, strict=True)})
    if data.get("saves") is not None:
        for i, ability in enumerate(ABILITIES):
            values[f"{ability}_save_proficient"] = str(i) in str(data["saves"])
    if data.get("skills") is not None:
        trained = {re.sub(r"[^a-z]+", "_", skill.lower()) for skill in data["skills"]}
        values.update({f"{skill}_proficient": skill in trained for skill in SKILLS})
    if data.get("skill_mods") is not None:
        values.update({f"{skill}_modifier": f"{entry:+d}" for skill, entry in zip(SKILLS, data["skill_mods"], strict=True)})
    features = ("species_text", "class_text", "sub_text", "feat", "bg_text")
    if base == "Classic":
        if data.get("summary"):
            values["background_character_name"] = data["name"]
        armor = ", ".join(training for index, training in enumerate(("Shields", "Light", "Medium", "Heavy"), 12)
                          if index in (data.get("armor") or []))
        lines = [f"Armor: {armor}" if armor else None, *(str(data[k]) for k in ("arms", "tools", "langs") if data.get(k))]
        if combined := "\n".join(line for line in lines if line):
            values["proficiencies_and_languages"] = combined
        if combined := "\n".join(data[k] for k in features if data.get(k)):
            values["features_and_traits"] = combined
    else:
        for key, field in zip((*features[:4], "arms", "tools", "langs"),
                              ("species_traits", "class_features", "subclass_features", "feats",
                               "weapon_proficiencies", "tool_proficiencies", "languages"), strict=True):
            if data.get(key):
                values[field] = data[key]
        if data.get("shield") is not None:
            values["shield_equipped"] = bool(data["shield"])
        if "armor" in data:
            values.update({f"armor_training_{training}": index in data["armor"]
                           for index, training in enumerate(("shields", "light", "medium", "heavy"), 12)})
    attacks = data.get("attacks") or []
    rows = 3 if base == "Classic" else 6
    for idx, row in enumerate(attacks[:rows], 1):
        for field, value in zip(("name", "bonus", "damage", "notes"), row):
            values[f"attack_{idx}_{field}"] = value
    if base == "Classic":
        # The Classic attack rows have no notes column: keep notes and extra rows in the box below them.
        lines = [f"{row[0]}: {row[3]}" for row in attacks[:rows] if len(row) > 3 and row[3]]
        lines += [", ".join(str(part) for part in row if part) for row in attacks[rows:]]
        if lines:
            values["attacks_and_spellcasting"] = "\n".join(lines)
    if data.get("casting"):
        if base == "Classic" and data.get("cls"):
            values["spellcasting_class"] = data["cls"]
        elif data.get("attack") is not None and data.get("pb") is not None:
            values["spellcasting_modifier"] = f'{data["attack"] - data["pb"]:+d}'
        for level, total in enumerate((data.get("slots") or []), 1):
            values[f"spell_slots_{level}_total"] = total
        for level, used in enumerate((data.get("slots_used") or []), 1):
            if base == "Classic":
                values[f"spell_slots_{level}_expended"] = used
            else:
                values.update({f"spell_slots_{level}_expended_{box}": box <= used for box in range(1, 5)})
        rows = {}
        prepared = data.get("prepared")
        for index, (name, level, text, _) in enumerate(spell_entries(note), 1):
            if base == "Classic":
                if level is None:
                    continue
                rows[level] = row = rows.get(level, 0) + 1
                values[f"spell_level_{level}_{row:02}_name"] = name
                if level:
                    # Leveled spells are prepared unless the notes list a "prepared" subset.
                    values[f"spell_level_{level}_{row:02}_prepared"] = prepared is None or name in prepared
            else:
                prefix = f"spell_{index:02}_"
                metadata = [part.strip() for part in text.splitlines()[0].split("|")]
                values[prefix + "name"] = name
                values[prefix + "level"] = level
                if len(metadata) >= 5:
                    timing = metadata[1]
                    values.update({prefix + "casting_time": timing.split(",")[0],
                                   prefix + "range": metadata[2],
                                   prefix + "ritual": "ritual" in timing.casefold(),
                                   prefix + "material": bool(re.search(r"\bM\b", metadata[3])),
                                   prefix + "concentration": "concentration" in metadata[4].casefold(),
                                   prefix + "notes": re.sub(r"^concentration,\s*", "", metadata[4], flags=re.I)})
    # Retain approved widget-specific entries when rendering this layout again.
    for key, value in data.get("reviewed_pdf_fields", {}).get(data["layout"], {}).items():
        if values.get(key) is None:
            values[key] = value
    names = field_names(base)
    return {key: value for key, value in values.items() if key in names and value is not None}



def field_template(data, note):
    """Seed a layout-specific JSON draft from the confirmed notes."""
    values = values_from_notes(data, note)
    if data.get("current_hp") is None:
        values.pop("hit_points_current", None)
    return {"layout": data["layout"],
            "fields": {name: values.get(name) for name in sorted(field_names(base_for(data)))}}


def read_field_draft(path, template):
    """Read the filled JSON while preserving confirmed deterministic values."""
    draft = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(draft, dict) or draft.get("layout") != template["layout"]:
        raise ValueError("The JSON layout must match the selected layout in Character Notes.")
    fields = draft.get("fields")
    if not isinstance(fields, dict) or fields.keys() != template["fields"].keys():
        raise ValueError("Keep the PDF field keys from the generated JSON template.")
    for name, seeded in template["fields"].items():
        if seeded is not None and (type(fields[name]) is not type(seeded) or fields[name] != seeded):
            raise ValueError(f"Update Character Notes before changing confirmed field {name}.")
    return {name: value for name, value in fields.items()
            if value is not None and (not isinstance(value, str) or value.strip())}


def blank_fields(path, values):
    """Report unfilled controls that are actually present on the exported pages."""
    with pdf.open(path) as document:
        return sorted({widget.field_name for page in document for widget in page.widgets()
                       if widget.field_type in (pdf.PDF_WIDGET_TYPE_TEXT, pdf.PDF_WIDGET_TYPE_CHECKBOX)
                       and widget.field_name not in values and widget.field_value in (None, "", "Off")})


def missing_fields(data, note, values):
    base = base_for(data)
    required = CORE | ({"class_and_level"} if base == "Classic" else {"character_class", "level"})
    if data.get("casting"):
        required |= {"spellcasting_ability", "spell_save_dc", "spell_attack_bonus", "spell_slots_1_total"}
        for index, (_, rank, _, _) in enumerate(spell_entries(note), 1):
            if base == "Modern" and rank is None:
                required.add(f"spell_{index:02}_level")
    story = section(note, "Full Backstory")
    if story and not story.casefold().startswith("no backstory"):
        required.add("backstory")
    # Weapons recorded in the notes must reach the attack rows, not only the prose.
    for index in range(1, min(len(weapon_lines(note)), 3 if base == "Classic" else 6) + 1):
        required |= {f"attack_{index}_{part}" for part in ("name", "bonus", "damage")}
    return required - values.keys()


def fill(base, values, destination, *, casting=False):
    template = template_path(base)
    unknown = values.keys() - field_names(base)
    if unknown:
        raise ValueError(f"Unknown {base} fields: {', '.join(sorted(unknown))}")
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with pdf.open(template) as doc, TemporaryDirectory(prefix=".base-sheet-", dir=destination.parent) as tmp:
        if base == "Classic":
            if not casting and not any(key.startswith(("spell_level_", "spell_slots_")) for key in values):
                doc.delete_page(2)
            if not any(values.get(key) for key in ("backstory", "appearance", "age", "height", "weight", "eyes",
                                                  "skin", "hair", "allies_and_organizations", "faction_name",
                                                  "additional_features_and_traits", "treasure")):
                doc.delete_page(1)
            elif values.get("character_name"):
                values = {**values, "background_character_name": values["character_name"]}
        for page in doc:
            for widget in page.widgets():
                name = widget.field_name
                if name not in values:
                    continue
                value = values[name]
                if widget.field_type == pdf.PDF_WIDGET_TYPE_CHECKBOX:
                    if not isinstance(value, bool):
                        raise ValueError(f"{name} requires a boolean.")
                    widget.field_value = widget.on_state() if value else "Off"
                else:
                    if isinstance(value, (bool, list, dict)) or value is None:
                        raise ValueError(f"{name} requires text or a number.")
                    widget.field_value = str(value).translate(str.maketrans({"−": "-", "’": "'", "“": '"', "”": '"'}))
                    size = widget.text_fontsize or 10
                    width = max(1, widget.rect.width - 5)
                    if not widget.field_flags & pdf.PDF_TX_FIELD_IS_MULTILINE:
                        length = pdf.get_text_length(widget.field_value, fontsize=size)
                        widget.text_fontsize = min(size, size * width / max(length, 1))
                    else:
                        font = pdf.Font("helv")
                        while size > 6 and (sum(max(1, int(font.text_length(line, fontsize=size) / width) + 1)
                                    for line in widget.field_value.splitlines()) * size * 1.22 > widget.rect.height - 4):
                            size -= 0.5
                        widget.text_fontsize = size
                widget.update()
        if base == "Classic":
            with pdf.open(template) as source:
                normalize(doc, source)
        else:
            apply_circle_checkboxes(doc)
            register_widgets(doc)
            doc.need_appearances(False)
        candidate = Path(tmp) / destination.name
        doc.save(candidate, garbage=2, deflate=True)
        candidate.replace(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--missing-json", type=Path, help="Write deterministic values and outstanding required fields.")
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--supplement", type=Path, help="JSON object with confirmed values missing from the notes projection.")
    inputs.add_argument("--fields", type=Path, help="Populated PDF field JSON. Unfilled fields stay blank in the draft.")
    parser.add_argument("--field-template", type=Path, help="Write a layout-specific JSON template seeded from Character Notes.")
    parser.add_argument("--blank-json", type=Path, help="Write the blank fields on the exported base pages.")
    args = parser.parse_args()
    data, note = load_notes(args.notes)
    if args.field_template:
        if args.output or args.fields or args.supplement or args.missing_json or args.blank_json:
            parser.error("Use --field-template on its own to prepare the JSON.")
        with args.field_template.open("x", encoding="utf-8") as stream:
            json.dump(field_template(data, note), stream, indent=2, ensure_ascii=False)
            stream.write("\n")
        return
    if args.fields:
        if not args.output or args.missing_json:
            parser.error("--fields requires an output PDF. Use --blank-json to report unfilled fields.")
        if args.output.exists():
            parser.error("Choose a new PDF draft path.")
        try:
            values = read_field_draft(args.fields, field_template(data, note))
            fill(base_for(data), values, args.output, casting=bool(data.get("casting")))
        except ValueError as error:
            parser.error(str(error))
        if args.blank_json:
            args.blank_json.write_text(json.dumps(blank_fields(args.output, values), indent=2) + "\n",
                                       encoding="utf-8")
        return
    if args.blank_json:
        parser.error("--blank-json requires --fields.")
    values = values_from_notes(data, note)
    missing = missing_fields(data, note, values)
    if args.missing_json:
        args.missing_json.write_text(json.dumps({"values": values, "missing": sorted(missing)}, indent=2) + "\n")
    if args.output is None:
        if not args.missing_json or args.supplement:
            parser.error("Provide an output PDF or use --missing-json to request a field plan.")
        return
    if args.supplement:
        extra = json.loads(args.supplement.read_text())
        if not isinstance(extra, dict) or extra.keys() & values.keys():
            parser.error("Supplement must be an object containing only previously unfilled fields.")
        values.update(extra)
    if missing - values.keys():
        parser.error(f"Required fields still missing: {', '.join(sorted(missing - values.keys()))}")
    fill(base_for(data), values, args.output, casting=bool(data.get("casting")))


if __name__ == "__main__":
    main()
