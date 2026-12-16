"""Scripted run of Gaston's level 8 to 9 update: the answer key's reading of the red marks, applied
to the level 8 record, must give the expected level 9 record and sheet. No model and no network;
tests/e2e_level_up.py runs the same steps with a live vision model and the live API."""

import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))

from level_up import EXPECTED, LEVEL_8, answer_key, apply_marks, compare_with_expected, score_marks  # noqa: E402
from fill_base_sheet import base_for, fill, load_notes, spell_entries, values_from_notes  # noqa: E402
from sheet_text import find_internal_notes, sheet_values  # noqa: E402

# Offline stand-ins for dnd_api.py: the Hold Monster entry already fetched into the expected record, and
# `dnd_api.py class-level warlock 9` ("Prepared spells: 10").
EXPECTED_NOTE = load_notes(EXPECTED)[1]


def cached_spell(name):
    return re.search(rf"^### {re.escape(name)}\n.*?(?=^#{{2,3}} )", EXPECTED_NOTE, re.M | re.S)[0]


def class_table(cls, level):
    return {("Warlock", 9): 10}[(cls, level)]


class LevelUpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.old_note = load_notes(LEVEL_8)
        cls.expected, _ = load_notes(EXPECTED)
        cls.new, cls.new_note, cls.changes = apply_marks(cls.old, cls.old_note, answer_key(),
                                                         spell_markdown=cached_spell, prepared_limit=class_table)

    def test_answer_key_scores_itself_perfectly(self):
        self.assertEqual(score_marks(answer_key(), answer_key()), {})

    def test_scoring_reports_missed_and_misread_marks(self):
        reading = [m for m in answer_key() if m["field"] != "gp"]
        reading = [{**m, "new": "14"} if m["field"] == "spell_save_dc" else m for m in reading]
        result = score_marks(reading, answer_key())
        self.assertEqual([m["field"] for m in result["missed"]], ["gp"])
        self.assertEqual([m["expected"]["field"] for m in result["misread"]], ["spell_save_dc"])

    def test_update_matches_the_expected_level_9_record(self):
        self.assertEqual(compare_with_expected(self.new, self.expected), [])

    def test_tentative_wisdom_and_the_dm_question_change_nothing(self):
        self.assertEqual(self.new["scores"], self.old["scores"])
        abouts = [n["about"] for n in self.new["model_notes"]]
        self.assertIn("Wisdom", abouts)
        self.assertIn("Love Bites", abouts)

    def test_change_summary_names_a_source_for_every_change(self):
        sources = {what: source for what, _, _, source in self.changes}
        self.assertEqual(sources["level"], "handwriting")
        self.assertEqual(sources["skill_mods"], "calculated")
        self.assertEqual(sources["prepared_limit"], "class table")
        self.assertEqual(sources["Wisdom"], "no change: tentative")

    def test_level_9_sheet_renders_with_the_new_values(self):
        self.assertIn("Hold Monster", [name for name, *_ in spell_entries(self.new_note)])
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "output/character_sheets/drafts/Gaston-Default-Modern_1.pdf"
            fill(base_for(self.new), values_from_notes(self.new, self.new_note), out, casting=True)
            values = sheet_values(out)
        self.assertEqual(find_internal_notes(values), {})
        expected = values_from_notes(self.expected, load_notes(EXPECTED)[1])
        for key in ("level", "experience_points", "proficiency_bonus", "hit_points_max", "hit_points_current",
                    "initiative", "passive_perception", "spell_save_dc", "spell_attack_bonus", "coins_gp",
                    "attack_1_bonus", "attack_4_bonus", "spell_slots_5_total", "wisdom_score"):
            self.assertEqual(str(values.get(key)), str(expected.get(key)), key)
        self.assertIn("Hold Monster", values.values())
        self.assertIn("Ring of Swimming", values["equipment"])
        self.assertNotIn("15 ft. of rope", values["equipment"])


if __name__ == "__main__":
    unittest.main()
