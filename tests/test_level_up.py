"""Scripted run of Gaston's level 8 to 9 update: the answer key's reading of the red marks, applied
to the level 8 record, must give the expected level 9 record and sheet. No model and no network;
tests/e2e_level_up.py exercises the live API. Handwriting is scored separately."""

import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest import mock
import json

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

    def test_invalid_or_conflicting_levels_never_reach_the_api(self):
        for values in (["9", "48000"], ["8", "9"], ["9d8"], ["0"]):
            marks = [dict(kind="change", field="level", new=value) for value in values]
            lookup = mock.Mock()
            with self.subTest(values=values), self.assertRaisesRegex(ValueError, "level"):
                apply_marks(self.old, self.old_note, marks, spell_markdown=lookup, prepared_limit=lookup)
            lookup.assert_not_called()

    def test_isolated_handwriting_in_both_inks_without_export(self):
        import e2e_handwriting as runner

        # Only the strings visible in the isolated crops, no operations or field IDs.
        readings = [
            ["LEVEL 9!! (Dec session)"], ["9"], ["75"], ["0"], ["48000"], ["75"], ["9d8"],
            ["+4"], ["+7"], ["13?"], ["+ Contact Patron", "+ Gift of the Depths (7th invocation)"],
            ["ask DM: does Love Bites scale at 9?"], ["15"], ["+7"], ["2"], ["5 Hold Monster"],
            ["+ Ring of Swimming", "+ 50 ft silk rope"], ["211"],
        ]
        responses = iter(readings * 2)

        def transcribe(url, model, prompt, images, schema, timeout):
            self.assertEqual(len(images), 1)
            answer = {"lines": next(responses)}
            return json.dumps(answer), answer

        with TemporaryDirectory() as tmp, mock.patch.object(runner, "OUTPUT", Path(tmp)), \
                mock.patch.object(runner, "can_read_images", return_value=True), \
                mock.patch("level_up.ollama_chat", side_effect=transcribe) as chat:
            self.assertEqual(runner.main(["--no-cache"]), 0)
            self.assertEqual(chat.call_count, 2 * len(readings))
            reports = list(Path(tmp).glob("*.json"))
            self.assertEqual(len(reports), 2)
            for report in reports:
                reading = json.loads(report.read_text())
                self.assertEqual(score_marks(reading["marks"], answer_key()), {})
            self.assertFalse(list(Path(tmp).glob("*.pdf")))

    def test_reviewed_changes_export_once_without_vision(self):
        import e2e_level_up as runner

        with TemporaryDirectory() as tmp, mock.patch.object(runner, "OUTPUT", Path(tmp)), \
                mock.patch("level_up.ollama_chat", side_effect=AssertionError("unexpected OCR")), \
                mock.patch.object(runner, "live_spell", cached_spell), \
                mock.patch.object(runner, "live_prepared_limit", class_table):
            self.assertEqual(runner.main([]), 0)
            sheets = list(Path(tmp).glob("*.pdf"))
            self.assertEqual(len(sheets), 1)
            for sheet in sheets:
                values = sheet_values(sheet)
                self.assertIn("Hold Monster", values.values())
                self.assertNotIn("15 ft. of rope", values["equipment"])
                self.assertIn("flask of fire breathing", values["equipment"])

    def test_uncertain_readings_retry_then_finish_scoring_without_export(self):
        import e2e_handwriting as runner

        # Red's implausible level recovers. Dice and pencil's level stay unreadable.
        levels = iter(["1234567890?", "9", "?", "?"])
        dice = iter(["?d18", "?d18", "9d8"])

        def transcribe(url, model, prompt, images, schema, timeout):
            if "in the Level on" in prompt:
                value = next(levels)
            elif "in the Hit Dice, max on" in prompt:
                value = next(dice)
            elif "in the Spells," in prompt:
                value = "5 Hold Monster"
            else:
                value = "1"
            answer = {"lines": [value]}
            return json.dumps(answer), answer

        with TemporaryDirectory() as tmp, mock.patch.object(runner, "OUTPUT", Path(tmp)), \
                mock.patch.object(runner, "can_read_images", return_value=True), \
                mock.patch("level_up.ollama_chat", side_effect=transcribe), \
                mock.patch("level_up.apply_marks") as apply:
            self.assertEqual(runner.main(["--no-cache"]), 1)
            apply.assert_not_called()
            logs = list(Path(tmp).glob("*.txt"))
            self.assertEqual(len(logs), 2)
            for log in logs:
                text = log.read_text()
                problem = "Hit Dice, max reading '?d18'" if "red_" in log.name else "Level reading '?'"
                self.assertIn(f"SKIPPED, Invalid {problem}", text)
                self.assertIn("page 2 area 7/7", text)

    def test_handwriting_threshold_per_ink_and_extra_penalty(self):
        import e2e_handwriting as runner

        key = answer_key()
        partial = key[:-4]
        extra = partial + [key[0]]
        with TemporaryDirectory() as tmp, mock.patch.object(runner, "OUTPUT", Path(tmp)), \
                mock.patch.object(runner, "can_read_images", return_value=True), \
                mock.patch.object(runner, "read_marks_ollama",
                                  side_effect=[partial, key, extra, partial, extra]):
            self.assertEqual(runner.main(["--ink", "red"]), 0)
            report = json.loads(next(Path(tmp).glob("*.json")).read_text())
            self.assertTrue(report["passed"])
            self.assertEqual(len(report["score"]["missed"]), 4)
            self.assertEqual(runner.main([]), 1)  # Perfect red cannot offset pencil extras.
            self.assertEqual(runner.main(["--ink", "red", "--min-score", "100"]), 1)
            self.assertEqual(runner.main(["--ink", "red", "--min-score", "75"]), 0)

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
