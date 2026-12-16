import json
import re
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / ".agents/skills/create-dnd-character-sheets/scripts"
sys.path.insert(0, str(SCRIPTS))

from calculate_character_data import SKILL_ABILITIES, calculate, calculate_ability_scores
from fill_base_sheet import load_notes, notes_companion, weapon_attack_rows
from revise_character_notes import apply_review


class CalculationTests(unittest.TestCase):
    def setUp(self):
        self.data = {
            "scores": [16, 14, 14, 10, 12, 18],
            "saves": "05",
            "skills": ["Athletics", "Perception"],
            "casting": "Charisma",
            "hd": "d10",
            "hd_spent": 1,
            "current_hp": 8,
            "slots_used": [1],
            "calculation_inputs": {
                "class_levels": [5],
                "saving_throws": {},
                "skill_checks": {"expertise": ["Athletics"], "half_proficiency": True},
                "passive_perception": {},
                "initiative": {"proficiency": "full", "bonus": 1},
                "armor_class": {"base": 14, "dexterity": True, "dexterity_cap": 2, "bonus": 2},
                "hit_points": {"die_values": [10, 6, 6, 6, 6], "per_level_bonus": 1},
                "spellcasting": {"attack_bonus": 2, "dc_bonus": 1},
                "spell_slots": {"rows": {"5": [4, 2]}},
                "attack_profiles": [
                    {"name": "Longsword", "ability": "Strength", "proficiency": "full",
                     "dice": "1d8", "damage_type": "slashing", "damage_bonus": 2},
                ],
                "walking_speed": {"base": 30, "bonus": 5},
            },
        }

    def test_first_scores_from_blank_template(self):
        template = SCRIPTS.parent / "assets/templates/Character Notes Template.json"
        with TemporaryDirectory() as folder:
            companion = Path(folder) / "new.json"
            companion.write_bytes(template.read_bytes())
            command = [sys.executable, str(SCRIPTS / "calculate_character_data.py"), str(companion),
                       "--output", str(companion.parent / "output/character_notes/drafts/result_1.json")]
            subprocess.run(command + ["--base-score", "strength", "15", "--base-score", "dexterity", "14"],
                           check=True, capture_output=True)
            saved = json.loads(Path(command[-1]).read_bytes())
            self.assertEqual(saved["ability_score_history"],
                             {"base_scores": [15, 14, None, None, None, None], "increases": None})
            self.assertEqual(saved["scores"], [None] * 6)
            self.assertEqual(saved["mods"], [None] * 6)

    def test_batched_base_score_command(self):
        fixture = Path(__file__).parent / "fixtures/character_notes/v1/.json/barbra-bard.json"
        with TemporaryDirectory() as folder:
            companion = Path(folder) / "draft.json"
            companion.write_bytes(fixture.read_bytes())
            command = [sys.executable, str(SCRIPTS / "calculate_character_data.py"), str(companion),
                       "--output", str(companion.parent / "output/character_notes/drafts/result_1.json")]
            result = subprocess.run(command + ["--base-score", "Dexterity", "14",
                                               "--base-score", "wisdom", "12"],
                                    check=True, capture_output=True, text=True)
            expected = json.loads(fixture.read_bytes())
            expected["ability_score_history"]["base_scores"][1] = 14
            expected["ability_score_history"]["base_scores"][4] = 12
            self.assertEqual(json.loads(Path(command[-1]).read_bytes()), calculate(expected))
            self.assertEqual(json.loads(result.stdout)["changed"]["scores"], calculate(expected)["scores"])
            command[-1] = str(companion.parent / "output/character_notes/drafts/result_2.json")
            before = companion.read_bytes()
            failure = subprocess.run(command + ["--base-score", "wisdom", "11",
                                                "--base-score", "unknown", "9"], capture_output=True)
            self.assertNotEqual(failure.returncode, 0)
            self.assertEqual(companion.read_bytes(), before)
            companion.write_text(json.dumps(self.data))
            failure = subprocess.run(command + ["--base-score", "wisdom", "11"], capture_output=True)
            self.assertNotEqual(failure.returncode, 0)
            self.assertEqual(json.loads(companion.read_bytes()), self.data)

    def test_all_configured_formulas_and_trackers(self):
        result = calculate(self.data)
        self.assertEqual(result["mods"], [3, 2, 2, 0, 1, 4])
        self.assertEqual(result["save_mods"], [6, 2, 2, 0, 1, 7])
        skills = dict(zip(SKILL_ABILITIES, result["skill_mods"], strict=True))
        self.assertEqual((skills["athletics"], skills["perception"], skills["arcana"]), (9, 4, 1))
        expected = {
            "level": 5, "pb": 3, "passive": 14, "init": 6, "ac": 18, "hp": 49,
            "spellcasting_modifier": 4, "attack": 9, "dc": 16, "slots": [4, 2],
            "hit_dice_total": "5d10", "hit_dice_remaining": "4d10",
            "attacks": [["Longsword", "+6", "1d8+5 slashing", ""]],
            "speed": "35 ft.", "current_hp": 8, "hd_spent": 1, "slots_used": [1],
        }
        self.assertEqual({key: result[key] for key in expected}, expected)
        self.assertEqual(calculate(result), result)

    def test_pending_inputs_clear_stale_calculations(self):
        data = calculate(self.data)
        data["calculation_inputs"] = data["calculation_inputs"] | {"class_levels": [None], "armor_class": None}
        result = calculate(data)
        for key in ("level", "pb", "init", "passive", "ac", "hp", "attack", "dc", "slots", "hit_dice_total"):
            self.assertIsNone(result[key], key)
        self.assertEqual(result["save_mods"], [None, 2, 2, 0, 1, None])
        self.assertEqual(result["current_hp"], 8)

    def test_calculates_each_confirmed_weapon_grip_separately(self):
        base = self.data["calculation_inputs"]["attack_profiles"][0]
        one_handed = {**base, "grip": "one_handed"}
        two_handed = {**base, "grip": "two_handed", "dice": "1d10", "damage_bonus": 0}
        self.data["calculation_inputs"]["attack_profiles"] = [one_handed, two_handed]
        self.assertEqual(calculate(self.data)["attacks"], [
            ["Longsword (1H)", "+6", "1d8+5 slashing", ""],
            ["Longsword (2H)", "+6", "1d10+3 slashing", ""],
        ])
        self.data["calculation_inputs"]["attack_profiles"] = [two_handed]
        self.assertEqual(calculate(self.data)["attacks"], [["Longsword (2H)", "+6", "1d10+3 slashing", ""]])

    def test_expands_explicit_legacy_weapon_damage(self):
        combined = ["Longsword", "+5", "1d8 + 3 slashing or 1d10 + 3 two-handed", "Sap"]
        self.assertEqual(list(weapon_attack_rows([combined])), [
            ["Longsword (1H)", "+5", "1d8 + 3 slashing", "Sap"],
            ["Longsword (2H)", "+5", "1d10 + 3 slashing", "Sap"],
        ])
        quarterstaff = ["Quarterstaff", "+2", "1d6-1 bludgeon", "Versatile 1d8-1"]
        self.assertEqual(list(weapon_attack_rows([quarterstaff]))[1],
                         ["Quarterstaff (2H)", "+2", "1d8-1 bludgeon", ""])
        selected = ["Longsword (2H)", *combined[1:]]
        self.assertEqual(list(weapon_attack_rows([selected])), [["Longsword (2H)", "+5", "1d10 + 3 slashing", "Sap"]])
        with self.assertRaisesRegex(ValueError, "Confirm the damage modes for Longsword"):
            list(weapon_attack_rows([["Longsword", "+5", "1d8 slashing or 1d10 slashing"]]))

    def test_numbered_companion_requires_new_destination(self):
        with TemporaryDirectory() as root:
            source = Path(root) / "Notes_1.json"
            target = Path(root) / "output/character_notes/drafts/Notes_2.json"
            source.write_text(json.dumps(self.data))
            original = source.read_bytes()
            command = [sys.executable, str(SCRIPTS / "calculate_character_data.py"), str(source)]
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            command += ["--output", str(target)]
            subprocess.run(command, check=True)
            self.assertEqual(json.loads(target.read_text()), calculate(self.data))
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(source.read_bytes(), original)

    def test_cli_updates_only_companion_and_is_idempotent(self):
        with TemporaryDirectory() as root:
            companion = Path(root) / "Notes.json"
            prose = companion.with_suffix(".md")
            companion.write_text(json.dumps(self.data), encoding="utf-8")
            prose.write_text("Character notes\n", encoding="utf-8")
            command = [sys.executable, str(SCRIPTS / "calculate_character_data.py"), str(companion),
                       "--output", str(companion.parent / "output/character_notes/drafts/result_1.json")]
            subprocess.run(command, check=True)
            result = Path(command[-1])
            self.assertEqual(json.loads(result.read_text()), calculate(self.data))
            self.assertNotEqual(subprocess.run(command[:-2], capture_output=True).returncode, 0)
            self.assertEqual(json.loads(companion.read_text()), self.data)
            command[-1] = str(result.with_name("result_2.json"))
            subprocess.run(command, check=True)
            self.assertEqual(result.read_bytes(), Path(command[-1]).read_bytes())
            self.assertEqual(prose.read_text(), "Character notes\n")

    def test_cited_increases_replace_cached_scores_and_update_modifiers(self):
        self.data["ability_score_history"] = {
            "base_scores": [16, 14, 14, 10, 12, 15],
            "increases": [
                {"ability": "charisma", "amount": 2, "source": "Background",
                 "reference": "Campaign notes, background selection", "level": 1},
                {"ability": "charisma", "amount": 1, "source": "Feat",
                 "reference": "Campaign notes, advancement selection", "level": 4},
            ],
        }
        self.data["scores"] = [16, 14, 14, 10, 12, 10]
        result = calculate(self.data)
        self.assertEqual(result["scores"], [16, 14, 14, 10, 12, 18])
        self.assertEqual(result["dc"], 16)
        self.assertEqual(result["ability_score_history"], self.data["ability_score_history"])
        self.assertEqual(calculate(result), result)

    def test_missing_reference_and_duplicate_increases_are_rejected(self):
        base = [10] * 6
        increase = {"ability": "strength", "amount": 2, "source": "Background", "reference": " "}
        with self.assertRaisesRegex(ValueError, "needs a reference"):
            calculate_ability_scores({"base_scores": base, "increases": [increase]})
        increase["reference"] = "Campaign notes, Background"
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            calculate_ability_scores({"base_scores": base, "increases": [increase, increase]})
        self.assertEqual(calculate_ability_scores({"base_scores": base, "increases": None}), [None] * 6)
        self.assertEqual(calculate_ability_scores({"base_scores": base, "increases": []}), base)

    def test_revision_preserves_citations_and_applies_new_increase(self):
        with TemporaryDirectory() as root:
            source = Path(root) / "Character Notes.md"
            companion = notes_companion(source)
            companion.parent.mkdir()
            first = {"ability": "strength", "amount": 2, "source": "Background", "reference": "Notes, background"}
            new = {"ability": "strength", "amount": 1, "source": "Feat", "reference": "Notes, level 4"}
            self.data.update(
                name="Test", layout="Default Modern",
                ability_score_history={"base_scores": [14, 14, 14, 10, 12, 18], "increases": [first]},
            )
            source.write_text("# Test character\n", encoding="utf-8")
            companion.write_text(json.dumps(calculate(self.data)), encoding="utf-8")
            destination = source.parent / "output/character_notes/drafts/Character Notes_2.md"
            review = {"updates": {"ability_score_history": {"increases": [new]}}, "questions": []}
            with self.assertRaisesRegex(ValueError, "remove a cited"):
                apply_review(source, destination, review)
            review["updates"]["ability_score_history"]["increases"] = [first, new]
            apply_review(source, destination, review)
            revised, _ = load_notes(destination)
            self.assertEqual(revised["scores"][0], 17)
            self.assertEqual(revised["ability_score_history"]["increases"], [first, new])


if __name__ == "__main__":
    unittest.main()


class PreparedAndSourcesTests(unittest.TestCase):
    def test_wizard_uses_prepared_list(self):
        from fill_base_sheet import values_from_notes
        data, note = load_notes(Path(__file__).parent / "fixtures/character_notes/v1/wired-wizard.md")
        classic = values_from_notes({**data, "layout": "Default Classic"}, note)
        names = {classic[key] for key in classic if re.fullmatch(r"spell_level_[1-9]_\d\d_name", key)}
        marked = {classic[key.replace("_prepared", "_name")] for key, value in classic.items()
                  if key.endswith("_prepared") and value}
        self.assertEqual(marked, set(data["prepared"]))
        self.assertEqual(names, set(data["prepared"]) | set(data["unprepared"]))
        modern = values_from_notes(data, note)
        listed = {modern[key] for key in modern if re.fullmatch(r"spell_\d\d_name", key)}
        self.assertEqual(listed, set(data["cantrips"]) | set(data["prepared"]))
        self.assertNotIn("Feather Fall", listed)

    def test_spell_text_attribution_heading_counts_as_sources(self):
        from fill_base_sheet import sources
        note = ("## Spellcasting\n\n### Light\n\nSpell level: Cantrip\nSource: System Reference Document 5.2.1 (2024 rules)\n\n"
                "Evocation | Action | Touch | V, M (a firefly) | 1 hour\nText.\n\n"
                "## Spell text attribution\n\nThis work includes material from the System Reference Document 5.2.1.\n")
        self.assertEqual(sources(note), ["This work includes material from the System Reference Document 5.2.1."])
