"""Replay transcribed changes. OCR and player confirmation are separate live checks."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".agents/skills/create-dnd-character-sheets/scripts"))
from reconcile import reconcile


class Reconciliation(unittest.TestCase):
    def test_gaston(self):
        sheet = (Path(__file__).parent / "fixtures/existing_sheets/character-level-up.md").read_text()
        roles = dict(content="marked sheet", format="earlier Word template", history="approved snapshot")
        old = dict(level=7, hp=59, gp=145, Blight=True, skill="existing", wisdom=12)
        old["Fire resistance"] = True
        changes = []

        def entry(mark, location, field, destination, value=None, question=None):
            self.assertIn(mark, sheet)
            changes.append(dict(field=field, location=location, destination=destination,
                                source=roles["content"], mark=mark, old=old.get(field), new=value,
                                status="pending" if question else "remove" if value is None else "replace",
                                question=question))

        entry("Level up", "top margin", "level", "Class & level", 8)
        entry("+8", "Maximum HP", "hp", "Maximum HP", 67)
        entry("47", "Current HP", "current_hp", "Current HP", 47)
        for label in ("Hit Dice remaining", "Spell slots remaining"):
            entry(label, label, label, label, 2)
        entry("Staggering Smite", "below last spell", "Staggering Smite", "Spells", True)
        entry("~~Blight~~", "spell row", "Blight", "Removal log")
        entry("turn start", "Hunger of Hadar", "correction", "Review", question="What was corrected above turn start?")
        entry("Love Bites", "under Draconic", "feat", "Feats", "Love Bites")
        entry("Psyonic whips", "under Draconic", "unknown", "Review", question="Item or ability? Which source?")
        entry("ask DM", "bottom margin", "reminder", "Lore", "ask DM where I wrote down Love Bites?")
        for item in ("thermol cube", "snow goggles", "15 ft", "Fire breathing", "1 Greater health"):
            entry(item, "Equipment", item, "Equipment", item)
        entry("~~Fire resistance~~", "Equipment", "Fire resistance", "Removal log")
        for coin, number in (("gp", 136), ("sp", 8), ("cp", 2)):
            entry(str(number), "Currency", coin, coin, number)
        audit, result = reconcile(old, roles, changes)
        self.assertIsNone(result)
        self.assertEqual(len(audit), 20)
        self.assertEqual(audit[1]["proposed"], 67)
        self.assertIn("Psyonic whips", [r["mark"] for r in audit if r["question"]])
        _, result = reconcile(old, roles, changes, confirmed=True)
        self.assertEqual([result[k] for k in ("level", "hp", "current_hp", "Hit Dice remaining",
                                             "Spell slots remaining", "gp", "sp", "cp")], [8,67,47,2,2,136,8,2])
        self.assertEqual((result["skill"], result["wisdom"], result["feat"]), ("existing", 12, "Love Bites"))
        self.assertTrue(result["Staggering Smite"])
        self.assertNotIn("Blight", result)
        self.assertNotIn("Fire resistance", result)
        for invalid in (changes[:1], changes + changes):
            with self.assertRaises(ValueError):
                reconcile(old, roles, invalid, confirmed=True)
        with self.assertRaises(ValueError):
            reconcile(result, roles, changes, confirmed=True)
