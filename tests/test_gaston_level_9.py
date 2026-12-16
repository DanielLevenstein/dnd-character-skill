"""The expected level 9 record keeps every level 8 value unless a red mark or the new proficiency bonus
changes it. See tests/fixtures/existing_sheets/gaston-level-9-handwritten.md."""

import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/create-dnd-character-sheets/scripts"))

from fill_base_sheet import fill, load_notes, spell_entries, values_from_notes  # noqa: E402

SHEETS = ROOT / "tests/fixtures/existing_sheets"
LEVEL_8 = ROOT / "tests/fixtures/character_notes/v1/gaston.md"
LEVEL_9 = SHEETS / "gaston-level-9-expected.md"

# Changed by a red mark on the sheet.
HANDWRITTEN = {"level": 9, "xp": 48000, "pb": 4, "hp": 75, "current_hp": 75, "hd_spent": 0,
               "hit_dice_total": "9d8", "dc": 15, "attack": 7, "slots": [0, 0, 0, 0, 2], "gp": 211}
# Follow from the new proficiency bonus or the level, not written by hand.
CALCULATED = {"init", "passive", "save_mods", "skill_mods", "attacks", "hit_dice_remaining", "slots_used",
              "prepared_limit", "prepared", "gear", "class_text", "extra_features"}


class GastonLevelNineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.old_note = load_notes(LEVEL_8)
        cls.new, cls.new_note = load_notes(LEVEL_9)

    def test_images_exist_in_pairs(self):
        for folder in ("gaston-level-8", "gaston-level-9-handwritten"):
            self.assertEqual(sorted(p.name for p in (SHEETS / folder).glob("*.png")), ["page-1.png", "page-2.png"])

    def test_handwritten_values_win(self):
        for key, value in HANDWRITTEN.items():
            self.assertEqual(self.new[key], value, key)

    def test_everything_else_is_carried_forward(self):
        untouched = self.old.keys() - HANDWRITTEN.keys() - CALCULATED
        for key in sorted(untouched):
            self.assertEqual(self.new[key], self.old[key], key)
        self.assertEqual(self.new.keys(), self.old.keys())

    def test_recalculated_from_proficiency_bonus(self):
        self.assertEqual(self.new["init"], self.old["init"] + 1)
        self.assertEqual(self.new["passive"], self.old["passive"] + 1)
        for i, (old, new) in enumerate(zip(self.old["save_mods"], self.new["save_mods"])):
            self.assertEqual(new, old + (1 if str(i) in self.new["saves"] else 0))
        self.assertEqual([row[1] for row in self.new["attacks"]], ["+7", "+7", "+7", "+3"])

    def test_lists_only_grow_or_lose_struck_items(self):
        self.assertEqual(self.new["prepared"], self.old["prepared"] + ["Hold Monster"])
        old_spells = [name for name, *_ in spell_entries(self.old_note)]
        new_spells = [name for name, *_ in spell_entries(self.new_note)]
        self.assertEqual(new_spells, old_spells + ["Hold Monster"])
        gear = self.new["gear"]
        for item in ("thermol cube", "snow goggles", "flask of fire breathing", "potion of greater healing",
                     "Ring of Swimming", "50 ft. of silk rope"):
            self.assertIn(item, gear)
        self.assertNotIn("15 ft. of rope", gear)
        for kept in ("Psyonic whips", "Love Bites", "Staggering Smite", "\"13?\""):
            self.assertIn(kept, self.new_note)
        self.assertEqual(self.new["scores"], self.old["scores"])  # "13?" is tentative

    def test_level_nine_sheet_renders(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "output/character_sheets/drafts/Gaston Character Sheet - Default Modern_2.pdf"
            fill("Modern", values_from_notes(self.new, self.new_note), out, casting=True)
            with pdf.open(out) as doc:
                fields = {w.field_name: w.field_value for page in doc for w in page.widgets()}
        self.assertEqual((fields["level"], fields["hit_points_max"], fields["spell_slots_5_total"]), ("9", "75", "2"))
        self.assertIn("Hold Monster", fields.values())


if __name__ == "__main__":
    unittest.main()
