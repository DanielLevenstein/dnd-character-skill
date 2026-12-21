"""Fill the renamed Classic, Modern and holiday (Christmas, New Year) form widgets from Character Notes Markdown."""

from file_safety import check_output
import argparse
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import pymupdf as pdf

from calculate_character_data import ABILITIES, GRIP_LABELS, SKILL_ABILITIES, attack_name
from font_limits import MIN_SIZE, PREFERRED_SIZE
from checkbox_appearances import apply_checkbox_appearances
from normalize_classic_fields import normalize, register_widgets
from pdf_spell_names import bold_spell_lines, is_spell_name_field
from private_notes import check_private_notes

TEMPLATES = Path(__file__).resolve().parents[1] / "assets/templates"
TEMPLATE_NAMES = {"Classic": "2014", "Modern": "2024"}
# Bundled holiday designs that are not official sheets: base name -> template file. All four share the
# Christmas sheet's field names.
EXTRA_BASES = {
    "Christmas": "Character Template Christmas v1.pdf",
    "Midnight Chimes": "Character Template New Year Midnight-Chimes.pdf",
    "New Year Festivals": "Character Template New Year New-Year-Festivals.pdf",
    "New Year New Life": "Character Template New Year New-Year-New-Life.pdf",
}
# Exact JSON `layout` values: appendix style first, then base design. Fancy (Fancy v4 appendix)
# and Dynamic (layout_appendix.py on the Dynamic template) are different layouts.
LAYOUTS = ("Default Classic", "Default Modern", "Extended", "Extended Classic", "Extended Modern",
           "Fancy Classic", "Fancy Modern", "Dynamic Classic", "Dynamic Modern",
           *(f"{base}" for base in EXTRA_BASES), "Custom")
SKILLS = tuple(SKILL_ABILITIES)
CORE = {"character_name", "species", "background", "armor_class", "hit_points_max", "hit_points_current",
        "speed", "initiative", "proficiency_bonus", "passive_perception",
        *(f"{ability}_{suffix}" for ability in ABILITIES for suffix in ("score", "modifier", "save")),
        *(f"{skill}_modifier" for skill in SKILLS)}
CALCULATED_WIDGETS = {
    "armor_class", "hit_points_max", "initiative", "passive_perception", "proficiency_bonus",
    "speed", "spellcasting_modifier", "spell_save_dc", "spell_attack_bonus",
    "hit_dice_total", "hit_dice_remaining",
    *(f"{ability}_{kind}" for ability in ABILITIES for kind in ("modifier", "save")),
    *(f"{skill}_modifier" for skill in SKILLS),
}
ABILITY_SCORE_WIDGETS = {f"{ability}_score" for ability in ABILITIES}


def is_calculated_widget(name):
    return name in CALCULATED_WIDGETS or re.fullmatch(r"attack_\d+_(?:bonus|damage)|spell_slots_\d+_total", name) is not None


def notes_companion(path, *, allow_legacy=False):
    path = Path(path).with_suffix(".json")
    companion = path.parent / ".json" / path.name
    if allow_legacy and not companion.is_file() and path.is_file():
        return path
    return companion


def load_notes(path, *, legacy=False):
    """Read notes and their JSON companion. The notes are never checked for structure.
    ``legacy`` is accepted for older callers and has no effect."""
    path = Path(path)
    note = path.read_text(encoding="utf-8")
    companion = notes_companion(path, allow_legacy=True)
    if companion.is_file():
        data = json.loads(companion.read_text(encoding="utf-8"))
    else:
        match = re.search(r"^```json[ \t]*\n(.*?)^```[ \t]*$", note, re.MULTILINE | re.DOTALL)
        if match is None:
            raise ValueError(f"Save the working companion at .json/{companion.name} beside the notes.")
        data = json.loads(match[1])
    if not isinstance(data, dict) or not {"name", "layout", "ac"} <= data.keys():
        raise ValueError("Character data must include name, layout, and ac.")
    data["layout"] = normalize_layout(data["layout"])
    check_layout(data["layout"])
    return data, note


def normalize_layout(layout):
    """Return the canonical style-first name, so "Classic Fancy" is read as "Fancy Classic".

    Both orders are accepted to match the base-first names of the blank template downloads
    (for example Classic-Fancy-Sheet.pdf). Anything else is returned unchanged.
    """
    if isinstance(layout, str) and layout not in LAYOUTS:
        swapped = " ".join(reversed(layout.split()))
        if swapped in LAYOUTS:
            return swapped
    return layout


def record_appendix_choice(data, reply):
    """Resolve a Fancy or Dynamic menu reply against the prior sheet before export."""
    choice = normalize_layout(" ".join(reply.title().split()))
    if choice in ("Fancy", "Dynamic"):
        previous = normalize_layout(data.get("layout", ""))
        base = "Classic" if previous in ("Classic", "Default Classic", "Extended Classic",
                                         "Dynamic Classic", "Fancy Classic") else "Modern"
        choice = f"{choice} {base}"
    if choice not in ("Fancy Modern", "Fancy Classic", "Dynamic Modern", "Dynamic Classic"):
        raise ValueError("Expected a Fancy or Dynamic choice with an optional base.")
    data["layout"] = choice
    return f"Recorded: {choice} (PDF)"


def check_layout(layout):
    """Reject layout names the renderers would misread. Base-first names such as "Classic Fancy"
    are accepted; load_notes stores them in the canonical style-first order."""
    if normalize_layout(layout) in LAYOUTS:
        return
    raise ValueError(f"Unknown layout {layout!r}. Use one of: {', '.join(LAYOUTS)}.")


def section(note, heading):
    # A section runs to the next level-1 or level-2 heading (the template groups sections under
    # "# CHARACTER SUMMARY" and "# CHARACTER ABILITIES").
    for match in re.finditer(r"^## ([^\n]+)\n(.*?)(?=^#{1,2} |\Z)", note, re.MULTILINE | re.DOTALL):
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


# Headings whose lines are citations for the PDF's Sources section. Older notes used
# "Spell text attribution" for the SRD notice; it is read as part of Sources.
SOURCE_HEADINGS = ("Sources", "Spell text attribution", "References")


def sources(note, spells=None):
    """Citation lines for the Sources section: the notes' source headings, then each spell's
    Source: field, with repeated references listed once."""
    citations = []
    for heading in SOURCE_HEADINGS:
        for line in section(note, heading).splitlines():
            line = re.sub(r"^\s*[-*]\s+", "", line).strip()
            if line:
                citations.append(line)
    spells = spell_entries(note) if spells is None else spells
    for source in (source for _, _, _, references in spells for source in references):
        # "System Reference Document 5.2.1 (2024 rules)" is already covered by the SRD notice.
        title = source.split("(")[0].split(",")[0].strip().casefold()
        if not any(title in citation.casefold() for citation in citations):
            citations.append(source)
    return list(dict.fromkeys(citations))


def spell_entries(note):
    """Yield spell names, levels, rules text, and their separate source fields."""
    # Template notes keep spells under "## Spells"; legacy (v0) notes used "## Spellcasting".
    source = section(note, "Spells") or section(note, "Spellcasting")
    for heading, text in re.findall(
        r"^#{3,5} ([^\n]+)\n(.*?)(?=^#{3,5} |\Z)",
        source,
        re.MULTILINE | re.DOTALL,
    ):
        if heading.casefold() in SPELL_GROUP_HEADINGS or re.fullmatch(
            r"Level (\d+)(?: spells)?", heading, re.I
        ):
            continue
        if text.strip():
            source_lines = []
            rules_lines = []
            spell_level = None
            granted = []
            for line in text.strip().splitlines():
                granted_match = re.fullmatch(r"\s*(?:\*\*)?Granted by:\s*(?:\*\*)?\s*(.+)", line, re.I)
                if granted_match:
                    granted.append(granted_match[1].strip())
                    continue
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
            if granted:
                # Shown at the end of the spell's appendix entry, so players see where it came from.
                rules += "\n" + "\n".join(f"Granted by: {source}" for source in granted)
            if not rules or "|" not in rules.splitlines()[0]:
                continue
            if spell_level is None:
                raise ValueError(
                    f"Spell {heading!r} needs an explicit 'Spell level:' field."
                )
            yield heading, spell_level, check_casting_time(heading, rules), source_lines


SPELL_GROUP_HEADINGS = ("cantrips", "prepared spells", "unprepared spells", "spellbook (not prepared)")


def sheet_spell_order(spells, prepared=None, *, unprepared=True):
    """Order spells for a sheet: cantrips, then prepared spells, then the unprepared rest.

    With ``unprepared=False`` only cantrips and prepared spells are returned (Modern base page and
    Fancy appendix). Without a ``prepared`` list every leveled spell counts as prepared. The sort is
    stable, so each group keeps the order of the notes.
    """
    spells = list(spells)
    if prepared is None:
        return spells
    ordered = sorted(spells, key=lambda spell: 0 if spell[1] == 0 else 1 if spell[0] in prepared else 2)
    return [spell for spell in ordered if unprepared or spell[1] == 0 or spell[0] in prepared]


def base_sheet_spells(data, note):
    """The spells a base page prints: Classic lists every spell with its prepared circle,
    Modern has no prepared marker and lists only cantrips and prepared spells."""
    return sheet_spell_order(spell_entries(note), data.get("prepared"), unprepared=base_for(data) in ("Classic", *EXTRA_BASES))


def check_spells(data, note):
    """Stop an export when the notes and the JSON disagree about spells, or an entry has no usable text.

    Older notes without Prepared or Unprepared headings do not say which group a leveled spell is in,
    so only its name is compared. Notes with spells need the JSON spell lists.
    """
    problems = []
    entries = {}
    for name, level, _, _ in spell_entries(note):
        if name in entries:
            problems.append(f"{name} appears more than once in the notes")
        entries[name] = level
    headings = [title.strip() for title in re.findall(
        r"^#{3,5} ([^\n]+)$", section(note, "Spells") or section(note, "Spellcasting"), re.MULTILINE)]
    split = any(title.casefold() == "prepared spells" for title in headings)
    group, placed, empty = None, {}, []
    for title in headings:
        if title.casefold() in SPELL_GROUP_HEADINGS:
            group = ("cantrips", "prepared", "unprepared", "unprepared")[SPELL_GROUP_HEADINGS.index(title.casefold())]
        elif re.fullmatch(r"Level (\d+)(?: spells)?", title, re.I):
            if group == "cantrips":
                group = None
        elif title in entries:
            if group == "cantrips" and entries[title] and not split:
                placed[title] = None
            else:
                placed[title] = group or ("cantrips" if entries[title] == 0 else None)
            if (entries[title] == 0) != (placed[title] == "cantrips") and placed[title]:
                problems.append(f"{title} has a spell level that does not fit the notes' {placed[title]} group")
        else:
            empty.append(title)

    groups = ("cantrips", "prepared", "unprepared")
    listed = {}
    for key in groups:
        for name in data.get(key) or []:
            if name in listed:
                problems.append(f"{name} is listed more than once in the JSON")
            listed[name] = key
    titles = set(headings)
    for name in dict.fromkeys([*empty, *(name for name in listed if name in titles and name not in entries)]):
        problems.append(f"{name} has no usable text in the notes (it needs the "
                        "'School | Casting time | Range | Components | Duration' line and its rules text)")
    if entries and not any(key in data for key in groups):
        problems.append("the notes contain spells but the JSON has no cantrips, prepared or unprepared lists")
    else:
        for name, key in listed.items():
            if name not in titles:
                problems.append(f"{name} is {key} in the JSON but missing from the notes")
            elif name in entries and placed[name] != key and (placed[name] or key == "cantrips"):
                problems.append(f"{name} is {placed[name] or 'a leveled spell'} in the notes but {key} in the JSON")
        problems += [f"{name} is in the notes but missing from the JSON" for name in entries if name not in listed]
    for name in data.get("always_prepared") or []:
        if name not in (data.get("prepared") or []):
            problems.append(f"{name} is always prepared but missing from the JSON prepared list")
    if entries and not data.get("casting"):
        problems.append("the JSON has no casting ability, and without one the sheet leaves out every spell")
    if problems:
        raise ValueError("Spells need correcting before export: " + "; ".join(problems) + ".")


CASTING_TIMES = ("Action", "Bonus Action", "Reaction", "1 minute", "10 minutes", "1 hour",
                 "8 hours", "12 hours", "24 hours")
RITUAL = " or Ritual"


def check_casting_time(name, rules):
    """Require one of CASTING_TIMES (optionally "or Ritual") in the spell header line.

    Triggers never go in the header: a Reaction spell needs a "Trigger: ..." line straight after
    it, and a Bonus Action spell may have one. Returns the rules with the canonical spelling.
    """
    header, _, body = rules.partition("\n")
    parts = [part.strip() for part in header.split("|")]
    timing = re.sub(r"\s+", " ", parts[1]) if len(parts) > 1 else ""
    ritual = timing.casefold().endswith(RITUAL.casefold())
    base = timing[:-len(RITUAL)] if ritual else timing
    canonical = next((choice for choice in CASTING_TIMES if choice.casefold() == base.casefold()), None)
    if canonical is None:
        raise ValueError(
            f"Spell {name!r} has casting time {timing!r}. Use one of: {', '.join(CASTING_TIMES)} "
            f"(add '{RITUAL.strip()}' where allowed), and put any trigger on a 'Trigger:' line below the header."
        )
    trigger = body.splitlines()[0] if body else ""
    if canonical == "Reaction" and not trigger.startswith("Trigger: "):
        raise ValueError(f"Spell {name!r} is a Reaction and needs a 'Trigger: ...' line right after its header.")
    if trigger.startswith("Trigger: ") and canonical not in ("Reaction", "Bonus Action"):
        raise ValueError(f"Spell {name!r} has a trigger but casting time {canonical!r}.")
    parts[1] = canonical + (RITUAL if ritual else "")
    return "\n".join([" | ".join(parts), *([body] if body else [])])


def weapon_lines(note):
    """Return (name, bonus) for each weapon bullet such as '- Dagger: +5 to hit, ...' in the notes."""
    return re.findall(r"^\s*[-*]\s+([^:\n]+?):\s*([+-]\d+) to hit\b", note, re.MULTILINE)


def template_path(base):
    if base in EXTRA_BASES:
        return TEMPLATES / EXTRA_BASES[base]
    return TEMPLATES / f"dnd-5e-{TEMPLATE_NAMES[base]}-character-sheet-fillable.pdf"


def field_names(base):
    with pdf.open(template_path(base)) as doc:
        return {w.field_name for page in doc for w in page.widgets()
                if w.field_type in (pdf.PDF_WIDGET_TYPE_TEXT, pdf.PDF_WIDGET_TYPE_CHECKBOX)}


def base_for(data):
    for base in (*EXTRA_BASES, "Classic"):
        if data["layout"].endswith(base):
            return base
    return "Modern"


WEAPON_DICE = r"\d+d\d+(?:\s*[+\-−]\s*\d+)?"
WEAPON_DAMAGE = re.compile(rf"({WEAPON_DICE})\s+([a-z]+\.?)(?:\s+\(?one[- ]handed\)?)?", re.IGNORECASE)
TWO_HANDED_DAMAGE = re.compile(rf"({WEAPON_DICE})(?:\s+([a-z]+\.?))?\s+\(?two[- ]handed\)?", re.IGNORECASE)
VERSATILE_NOTE = re.compile(rf"versatile\s+(?:\(({WEAPON_DICE})\)|({WEAPON_DICE}))", re.IGNORECASE)


def weapon_attack_rows(attacks):
    """Expand explicit one- and two-handed values from older attack rows."""
    for row in attacks:
        if len(row) < 3 or not isinstance(row[2], str):
            yield row
            continue
        name, bonus, damage = row[:3]
        notes = (row[3] or "") if len(row) > 3 else ""
        alternatives = re.split(r"\s+or\s+", damage, flags=re.IGNORECASE)
        if len(alternatives) == 1 and isinstance(name, str) and name.endswith(tuple(GRIP_LABELS.values())):
            yield row
            continue
        primary = WEAPON_DAMAGE.fullmatch(alternatives[0])
        if len(alternatives) == 2 and primary and (alternate := TWO_HANDED_DAMAGE.fullmatch(alternatives[1])):
            two_handed = f"{alternate[1]} {alternate[2] or primary[2]}"
        elif len(alternatives) == 1 and primary:
            parts = [part.strip() for part in notes.split(";")]
            versatile = next((part for part in parts if VERSATILE_NOTE.fullmatch(part)), None)
            if versatile is None:
                yield row
                continue
            alternate = VERSATILE_NOTE.fullmatch(versatile)
            two_handed = f"{alternate[1] or alternate[2]} {primary[2]}"
            notes = "; ".join(part for part in parts if part != versatile)
        elif len(alternatives) > 1 and sum(len(re.findall(WEAPON_DICE, part, re.IGNORECASE)) for part in alternatives) > 1:
            raise ValueError(f"Confirm the damage modes for {name}, then record one damage value per attack row.")
        else:
            yield row
            continue
        one_handed = f"{primary[1]} {primary[2]}"
        if name.endswith(GRIP_LABELS["one_handed"]):
            yield [name, bonus, one_handed, notes]
        elif name.endswith(GRIP_LABELS["two_handed"]):
            yield [name, bonus, two_handed, notes]
        else:
            yield [attack_name(name, "one_handed"), bonus, one_handed, notes]
            yield [attack_name(name, "two_handed"), bonus, two_handed, notes]


def values_from_notes(data, note):
    """Project known values. Keys absent from the result stay available for enrichment."""
    sheet = base_for(data)
    # The holiday sheets share the Classic spell rows and slot counters; holiday_values() adjusts the rest.
    base = "Classic" if sheet in EXTRA_BASES else sheet
    keys = {
        "name": "character_name", "species": "species", "bg": "background", "xp": "experience_points",
        "ac": "armor_class", "hp": "hit_points_max", "speed": "speed", "size": "size",
        "pb": "proficiency_bonus", "init": "initiative", "passive": "passive_perception",
        "summary": "backstory", "gear": "equipment", "gp": "coins_gp", "sp": "coins_sp",
        "casting": "spellcasting_ability", "dc": "spell_save_dc", "attack": "spell_attack_bonus",
        "current_hp": "hit_points_current", "temp_hp": "hit_points_temporary",
        "cp": "coins_cp", "ep": "coins_ep", "pp": "coins_pp",
        "alignment": "alignment", "player": "player_name", "appearance": "appearance",
        "traits": "personality_traits", "ideals": "ideals", "bonds": "bonds", "flaws": "flaws",
        "allies": "allies_and_organizations", "treasure": "treasure", "age": "age", "height": "height",
        "weight": "weight", "eyes": "eyes", "skin": "skin", "hair": "hair", "faction": "faction_name",
        "faction_notes": "faction_notes",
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
    if data.get("cls") and data.get("level") is not None:
        if base == "Classic":
            values["class_and_level"] = f'{data["cls"]} {data["level"]}'
            if data.get("sub"):
                values["class_and_level"] += f' / {data["sub"]}'
        else:
            values.update(character_class=data["cls"], level=data["level"], subclass=data.get("sub"))
        if data.get("hd"):
            values["hit_dice_total"] = data.get("hit_dice_total", f'{data["level"]}{data["hd"]}')
            if data.get("hd_spent") is not None:
                if base == "Classic":
                    values["hit_dice_remaining"] = data.get("hit_dice_remaining", f'{data["level"] - data["hd_spent"]}{data["hd"]}')
                else:
                    values["hit_dice_spent"] = data["hd_spent"]
    for label, key in (("score", "scores"), ("modifier", "mods"), ("save", "save_mods")):
        entries = data.get(key)
        if entries is None and label == "modifier" and data.get("scores"):
            entries = [(score - 10) // 2 if score is not None else None for score in data["scores"]]
        if entries is not None:
            values.update({f"{ability}_{label}": f"{entry:+d}" if label != "score" else entry
                           for ability, entry in zip(ABILITIES, entries, strict=True) if entry is not None})
    if data.get("saves") is not None:
        for i, ability in enumerate(ABILITIES):
            values[f"{ability}_save_proficient"] = str(i) in str(data["saves"])
    if data.get("skills") is not None:
        trained = {re.sub(r"[^a-z]+", "_", skill.lower()) for skill in data["skills"]}
        values.update({f"{skill}_proficient": skill in trained for skill in SKILLS})
    if data.get("skill_mods") is not None:
        values.update({f"{skill}_modifier": f"{entry:+d}"
                       for skill, entry in zip(SKILLS, data["skill_mods"], strict=True) if entry is not None})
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
    attacks = list(weapon_attack_rows(data.get("attacks") or []))
    rows = 3 if sheet == "Classic" else 6
    shown_attacks = attacks[:rows]
    if base == "Modern" and len(attacks) > rows and any(
        row and isinstance(row[0], str) and row[0].endswith(tuple(GRIP_LABELS.values())) for row in attacks
    ):
        raise ValueError("Which attacks or weapon grips should appear in the six Modern weapon rows?")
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
        elif (modifier := data.get("spellcasting_modifier")) is not None:
            values["spellcasting_modifier"] = f"{modifier:+d}"
        elif "calculation_inputs" not in data and data.get("attack") is not None and data.get("pb") is not None:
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
        for index, (name, level, text, _) in enumerate(base_sheet_spells(data, note), 1):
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
        guarded = ("calculation_inputs" in data and is_calculated_widget(key)) or (
            "ability_score_history" in data and key in ABILITY_SCORE_WIDGETS
        )
        if values.get(key) is None and not guarded:
            values[key] = value
    if sheet in EXTRA_BASES:
        holiday_values(data, values, shown_attacks)
    names = field_names(sheet)
    return {key: value for key, value in values.items() if key in names and value is not None}


def holiday_values(data, values, attacks):
    """Adjust the Classic projection to the holiday sheets' own boxes (Christmas and New Year share one field set)."""
    if data.get("cls") and data.get("level") is not None:
        values["class_and_level"] = f'{data["cls"]} {data["level"]}'
        values["subclass"] = data.get("sub")
    values["character_name_2"] = data.get("name")
    if data.get("edition"):
        values["rules_edition"] = f'{data["edition"]} rules'
    values.pop("inspiration", None)
    if data.get("inspiration") is not None:
        values["heroic_inspiration"] = bool(data["inspiration"])
    values.pop("hit_dice_remaining", None)
    if data.get("hd_spent") is not None:
        values["hit_dice_spent"] = data["hd_spent"]
    armor = ", ".join(training for index, training in enumerate(("Shields", "Light", "Medium", "Heavy"), 12)
                      if index in (data.get("armor") or []))
    weapons = "\n".join(line for line in (f"Armor: {armor}" if armor else None, data.get("arms")) if line)
    for field, value in (("weapon_proficiencies", weapons), ("tool_proficiencies", data.get("tools")),
                         ("languages", data.get("langs"))):
        if value:
            values[field] = value
    # Three columns per attack row: keep short notes with the damage; longer ones go under Features & Traits.
    attack_notes = []
    for idx, row in enumerate(attacks, 1):
        if len(row) > 3 and row[3]:
            combined = f"{row[2]}; {row[3]}" if row[2] else row[3]
            if pdf.get_text_length(combined, fontname="helv", fontsize=MIN_SIZE) <= 75:
                values[f"attack_{idx}_damage"] = combined
            else:
                attack_notes.append(f"{row[0]}: {row[3]}")
    if data.get("expertise") is not None:
        expert = {re.sub(r"[^a-z]+", "_", skill.lower()) for skill in data["expertise"]}
        values.update({f"{skill}_expertise": skill in expert for skill in SKILLS})
    if data.get("casting"):
        values["spellcasting_class"] = data.get("cls")
    if data.get("attuned") is not None:
        names = [item for item, _ in list(data["attuned"])[:3] if item]
        values["attuned_items"] = ", ".join(names) or None
    # The sheet has no boxes for these, so keep them in the nearest box instead of dropping them.
    looks = ", ".join(f"{label} {data[key]}" for key, label in (
        ("size", "Size"), ("age", "Age"), ("height", "Height"), ("weight", "Weight"), ("eyes", "Eyes"),
        ("skin", "Skin"), ("hair", "Hair")) if data.get(key))
    if looks:
        values["appearance"] = "\n".join(part for part in (looks + ".", data.get("appearance")) if part)
    extras = [(label, data.get(key)) for key, label in (
        ("extra_features", "Other features"), ("treasure", "Treasure"), ("allies", "Allies"),
        ("faction", "Faction"), ("faction_notes", "Faction notes")) if data.get(key) not in (None, "", "None", "None yet.")]
    if extras:
        values["backstory"] = "\n".join([*([values["backstory"]] if values.get("backstory") else []),
                                         *(f"{label}: {text}" for label, text in extras)])
    if "features_and_traits" not in values:
        features = ("species_text", "class_text", "sub_text", "feat", "bg_text")
        values["features_and_traits"] = "\n".join(data[k] for k in features if data.get(k)) or None
    if attack_notes:
        values["features_and_traits"] = "\n".join(
            [*([values["features_and_traits"]] if values.get("features_and_traits") else []), *attack_notes])



def field_template(data, note):
    """Seed a layout-specific JSON draft from the confirmed notes."""
    values = values_from_notes(data, note)
    return {"layout": data["layout"],
            "fields": {name: values.get(name) for name in sorted(field_names(base_for(data)))}}


def read_field_draft(path, template, *, managed=False, sourced_scores=False):
    """Read the filled JSON while preserving confirmed deterministic values."""
    draft = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(draft, dict) or draft.get("layout") != template["layout"]:
        raise ValueError("The JSON layout must match the selected layout in Character Notes.")
    fields = draft.get("fields")
    if isinstance(fields, dict) and "faction_notes" not in fields and "faction_notes" in template["fields"]:
        # Older Classic drafts predate the editable organization notes box.
        fields["faction_notes"] = template["fields"]["faction_notes"]
    if not isinstance(fields, dict) or fields.keys() != template["fields"].keys():
        raise ValueError("Keep the PDF field keys from the generated JSON template.")
    for name, seeded in template["fields"].items():
        if seeded is not None and (type(fields[name]) is not type(seeded) or fields[name] != seeded):
            raise ValueError(f"Update Character Notes before changing confirmed field {name}.")
        guarded = (managed and is_calculated_widget(name)) or (sourced_scores and name in ABILITY_SCORE_WIDGETS)
        if guarded and seeded is None and fields[name] is not None:
            raise ValueError(f"Confirm the calculation inputs for {name} before filling it.")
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
    required = CORE | ({"class_and_level"} if base in ("Classic", *EXTRA_BASES) else {"character_class", "level"})
    if data.get("casting"):
        required |= {"spellcasting_ability", "spell_save_dc", "spell_attack_bonus", "spell_slots_1_total"}
        for index, (_, rank, _, _) in enumerate(base_sheet_spells(data, note), 1):
            if base == "Modern" and rank is None:
                required.add(f"spell_{index:02}_level")
    story = section(note, "Full Backstory")
    if story and not story.casefold().startswith("no backstory"):
        required.add("backstory")
    # Weapons recorded in the notes must reach the attack rows, not only the prose.
    for index in range(1, min(len(weapon_lines(note)), 3 if base == "Classic" else 6) + 1):
        required |= {f"attack_{index}_{part}" for part in ("name", "bonus", "damage")}
    return required - values.keys()


def available_size(widget, text):
    """Measure before applying the font floor so overflow can be relocated."""
    size = widget.text_fontsize or 10
    width = max(1, widget.rect.width - 5)
    spell = is_spell_name_field(widget.field_name)
    if spell or not widget.field_flags & pdf.PDF_TX_FIELD_IS_MULTILINE:
        if len(text.splitlines()) > 1:
            return 0
        length = pdf.get_text_length(text, fontname="hebo" if spell else "helv", fontsize=size)
        return min(size, size * width / max(length, 1))
    font = pdf.Font("helv")
    while size >= MIN_SIZE:
        lines = sum(max(1, int(font.text_length(line, fontsize=size) / width) + 1)
                    for line in text.splitlines())
        if lines * size * 1.22 <= widget.rect.height - 4:
            return size
        if size == MIN_SIZE:
            break
        size = max(MIN_SIZE, size - 0.5)
    return 0


def fitted_size(widget, text):
    size = available_size(widget, text)
    if size < MIN_SIZE:
        raise ValueError(f"{widget.field_name} cannot fit at {MIN_SIZE} pt. Move the extra text "
                         "to a labeled freeform section or continuation page.")
    return size


def table_values(document, values):
    """Keep the JSON intact. Use the Modern freeform box below attacks for keyed details."""
    if not any(name.startswith(("attack_", "spell_")) for name in values):
        return values
    fields = {w.field_name: w for page in document for w in page.widgets(types=[pdf.PDF_WIDGET_TYPE_TEXT])}
    if "class_features" not in fields:
        return values
    result = values.copy()
    details = []
    note_keys = {}
    timing = {"Bonus Action": "BA", "Action or Ritual": "A/R", "Reaction": "React.",
              "1 minute": "1 min", "10 minutes": "10 min"}
    for name, value in sorted(values.items()):
        match = re.fullmatch(r"(attack|spell)_(\d+)_(.+)", name)
        if not match or name not in fields or not isinstance(value, str) or not value:
            continue
        size = available_size(fields[name], value)
        if size >= PREFERRED_SIZE:
            continue
        group, index, column = match.groups()
        if column == "casting_time" and value in timing:
            short = timing[value]
            line = f"{short} = {value}"
        elif column == "notes" or size < MIN_SIZE:
            label = values.get(f"{group}_{index}_name") or f"{group.title()} {index}"
            key = f"{'W' if group == 'attack' else 'S'}{int(index)}"
            if column == "notes":
                key = note_keys.setdefault((group, value), key)
            else:
                key += column[0].upper()
            short = f"[{key}]"
            if column == "notes":
                first = value.split(". ")[0]
                if len(first) < len(value) and available_size(fields[name], f"{first} {short}") >= PREFERRED_SIZE:
                    short = f"{first} {short}"
                line = f"[{key}] {value}"
            else:
                title = column.replace("_", " ")
                line = f"[{key}] {title}: {value}" if column == "name" else f"[{key}] {label} ({title}): {value}"
        else:
            continue
        result[name] = short
        if line not in details:
            details.append(line)
    if details:
        original = result.get("class_features") or ""
        notes = "\n".join(["Table notes", *details])
        combined = "\n".join(filter(None, [original, notes]))
        # The second Class Features column can hold a separate block when unused.
        if (original and "subclass_features" in fields and not result.get("subclass_features")
                and available_size(fields["class_features"], combined) < PREFERRED_SIZE
                and available_size(fields["subclass_features"], notes) >= PREFERRED_SIZE):
            result["subclass_features"] = notes
        else:
            result["class_features"] = combined
    return result


def fill(base, values, destination, *, casting=False):
    template = template_path(base)
    unknown = values.keys() - field_names(base)
    if unknown:
        raise ValueError(f"Unknown {base} fields: {', '.join(sorted(unknown))}")
    destination = Path(destination)
    check_output(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with pdf.open(template) as doc, TemporaryDirectory(prefix=".base-sheet-", dir=destination.parent) as tmp:
        # The base renderer cannot know which pages were requested or what follows
        # an appendix merge. Only review the last page of the completed document.
        if base == "Classic" and values.get("character_name"):
            values = {**values, "background_character_name": values["character_name"]}
        values = table_values(doc, values)
        for page in doc:
            for widget in page.widgets():
                name = widget.field_name
                if name not in values:
                    continue
                value = values[name]
                spell_name = is_spell_name_field(name)
                if widget.field_type == pdf.PDF_WIDGET_TYPE_CHECKBOX:
                    if not isinstance(value, bool):
                        raise ValueError(f"{name} requires a boolean.")
                    widget.field_value = widget.on_state() if value else "Off"
                else:
                    if isinstance(value, (bool, list, dict)) or value is None:
                        raise ValueError(f"{name} requires text or a number.")
                    widget.field_value = str(value).translate(str.maketrans({"−": "-", "’": "'", "“": '"', "”": '"'}))
                    widget.text_fontsize = fitted_size(widget, widget.field_value)
                widget.update()
                if spell_name and widget.field_value:
                    bold_spell_lines(page, widget, (widget.field_value,))
        if base == "Classic":
            with pdf.open(template) as source:
                normalize(doc, source)
        else:
            apply_checkbox_appearances(doc, printed_shapes=base in EXTRA_BASES)  # holiday sheets: match printed shapes
            register_widgets(doc)
            doc.need_appearances(False)
        candidate = Path(tmp) / destination.name
        doc.save(candidate, garbage=2, deflate=True)
        for column in ("class_features", "subclass_features"):
            if "Table notes\n" not in str(values.get(column, "")):
                continue
            with pdf.open(candidate) as saved:
                page = saved[0]
                notes = next(w for w in page.widgets() if w.field_name == column)
                visible = "".join(page.get_textbox(notes.rect).split())
                if "".join(notes.field_value.split()) not in visible:
                    raise ValueError("Table notes are clipped. Move details to a continuation page.")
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
    parser.add_argument("--check-spells", action="store_true",
                        help="Only compare the notes' spells with the JSON. Run this before a Word export.")
    parser.add_argument("--blank-json", type=Path, help="Write the blank fields on the exported base pages.")
    args = parser.parse_args()
    for path in (args.output, args.field_template, args.blank_json, args.missing_json):
        if path is not None:
            check_output(path)
    data, note = load_notes(args.notes)
    from save_character import check_saved  # Imported here because that script uses this one.
    try:
        check_saved(args.notes)
        check_spells(data, note)
    except ValueError as error:
        parser.error(str(error))
    if args.check_spells:
        return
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
            values = read_field_draft(
                args.fields, field_template(data, note), managed="calculation_inputs" in data,
                sourced_scores="ability_score_history" in data,
            )
            check_private_notes(data, map(str, values.values()))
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
    if "calculation_inputs" not in data and data.get("hp") is not None:
        values.setdefault("hit_points_current", data["hp"])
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
        if "calculation_inputs" in data and any(is_calculated_widget(name) for name in extra):
            parser.error("Confirm calculation inputs before filling calculated fields.")
        if "ability_score_history" in data and extra.keys() & ABILITY_SCORE_WIDGETS:
            parser.error("Confirm base scores and cited increases before filling ability scores.")
        values.update(extra)
    if missing - values.keys():
        parser.error(f"Required fields still missing: {', '.join(sorted(missing - values.keys()))}")
    try:
        check_private_notes(data, map(str, values.values()))
    except ValueError as error:
        parser.error(str(error))
    fill(base_for(data), values, args.output, casting=bool(data.get("casting")))


if __name__ == "__main__":
    main()
