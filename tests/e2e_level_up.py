"""Check Gaston's level 8 to 9 update from reviewed fixture changes.

No images or model required. Uses the live rules API for spell and class data.
Run tests/e2e_handwriting.py separately to measure image recognition.
"""

import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from level_up import EXPECTED, LEVEL_8, answer_key, apply_marks, compare_with_expected
from fill_base_sheet import base_for, fill, load_notes, values_from_notes  # noqa: E402
from sheet_text import find_internal_notes, sheet_values  # noqa: E402
import dnd_api  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output/test/level_up"


def next_path(stem, suffix):
    numbers = [int(p.stem.rsplit("_", 1)[1]) for p in OUTPUT.glob(f"{stem}_*{suffix}") if p.stem.rsplit("_", 1)[1].isdigit()]
    return OUTPUT / f"{stem}_{max(numbers, default=0) + 1}{suffix}"


def live_spell(name):
    dnd_api.set_edition("2024")
    return dnd_api.spell_markdown(dnd_api.spell_entry(dnd_api.find_spell(name)))


def live_prepared_limit(cls, level):
    dnd_api.set_edition("2024")
    data = dnd_api.fetch(f"classes/{dnd_api.slug(cls)}/levels/{level}")
    return (data.get("spellcasting") or {}).get("prepared_spells")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scripted", action="store_true", help="Accepted for compatibility. Reviewed changes are now the default.")
    parser.parse_args(argv)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    failed = run(answer_key())
    print("FAIL" if failed else "PASS", "Gaston level 9 update from reviewed changes")
    return int(failed)


def run(marks):
    """Apply reviewed changes once, then verify the record and exported sheet."""
    failed = False
    old, old_note = load_notes(LEVEL_8)
    try:
        new, new_note, changes = apply_marks(old, old_note, marks, spell_markdown=live_spell,
                                             prepared_limit=live_prepared_limit)
    except (dnd_api.NotFound, dnd_api.Unreachable) as error:
        print(f"FAIL looking up rules text: {error}", file=sys.stderr)
        return True
    except (KeyError, ValueError, TypeError, AttributeError) as error:
        print(f"FAIL applying the reading: {error!r}", file=sys.stderr)
        return True
    summary = next_path("Gaston-Level-9-Change-Summary", ".md")
    summary.write_text("# Gaston level 9: change summary\n\n| Value | Old | New | Source |\n|---|---|---|---|\n" + "".join(
        f"| {what} | {json.dumps(before, ensure_ascii=False)} | {json.dumps(after, ensure_ascii=False)} | {how} |\n"
        for what, before, after, how in changes), encoding="utf-8")

    expected, expected_note = load_notes(EXPECTED)
    problems = compare_with_expected(new, expected)
    with TemporaryDirectory() as tmp:
        draft = Path(tmp) / "output/character_sheets/drafts/Gaston-Level-9-Default-Modern_1.pdf"
        try:
            fill(base_for(new), values_from_notes(new, new_note), draft, casting=True)
        except ValueError as error:
            print(f"FAIL rendering the level 9 sheet: {error}", file=sys.stderr)
            return True
        sheet = next_path("Gaston-Level-9-Default-Modern", ".pdf")
        sheet.write_bytes(draft.read_bytes())
    values = sheet_values(sheet)
    if notes := find_internal_notes(values):
        problems.append(f"internal notes on the sheet: {notes}")
    wanted = values_from_notes(expected, expected_note)
    for field in ("level", "experience_points", "proficiency_bonus", "hit_points_max", "hit_points_current",
                  "hit_dice_total", "hit_dice_spent", "wisdom_score", "spell_save_dc", "spell_attack_bonus",
                  "spell_slots_4_total", "spell_slots_5_total", "spell_13_name", "coins_gp"):
        if str(values.get(field)) != str(wanted.get(field)):
            problems.append(f"sheet {field}: expected {wanted.get(field)!r}, found {values.get(field)!r}")
    for field, entries in (("class_features", ("Contact Patron", "Gift of the Depths")),
                           ("equipment", ("Ring of Swimming", "silk rope", "flask of fire breathing"))):
        for entry in entries:
            if entry not in values.get(field, ""):
                problems.append(f"sheet {field}: missing {entry}")
    if "15 ft. of rope" in values.get("equipment", ""):
        problems.append("sheet equipment: struck rope still present")
    for problem in problems:
        failed = True
        print(f"  WRONG   {problem}")
    print(f"Sheet: {sheet}\nChange summary: {summary}")
    return failed


if __name__ == "__main__":
    sys.exit(main())
