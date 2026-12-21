"""Exports stop, before writing anything, when the notes and JSON disagree about spells."""
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / ".agents/skills/create-dnd-character-sheets/scripts"
sys.path.insert(0, str(SCRIPTS))

from fill_base_sheet import check_spells, load_notes

FIXTURES = ROOT / "tests/fixtures/character_notes"


class SpellCheckTests(unittest.TestCase):
    def setUp(self):
        self.data, self.note = load_notes(FIXTURES / "v1/new-light.md")
        self.spell = self.data["prepared"][0]
        self.entry = re.search(rf"^#+ {re.escape(self.spell)}\n.*?(?=^#{{1,5}} |\Z)", self.note, re.M | re.S)[0]

    def rejects(self, data, note, *words):
        with self.assertRaises(ValueError) as caught:
            check_spells(data, note)
        for word in words:
            self.assertIn(word, str(caught.exception))

    def test_every_fixture_agrees(self):
        for path in FIXTURES.glob("v1/*.md"):
            with self.subTest(path.name):
                check_spells(*load_notes(path))

    def test_json_without_spell_lists(self):
        groups = ("cantrips", "prepared", "unprepared")
        data = {key: value for key, value in self.data.items() if key not in groups}
        self.rejects(data, self.note, "the JSON has no cantrips, prepared or unprepared lists")
        self.rejects({**self.data, **dict.fromkeys(groups)}, self.note, self.spell)
        check_spells({}, "")

    def test_blank_character_passes(self):
        check_spells({"cantrips": None, "prepared": None, "always_prepared": None, "unprepared": None}, "")

    def test_moved_dropped_added_and_renamed_spells(self):
        rest = self.data["prepared"][1:]
        self.rejects({**self.data, "prepared": rest, "unprepared": [self.spell]}, self.note,
                     f"{self.spell} is prepared in the notes but unprepared in the JSON")
        self.rejects({**self.data, "prepared": rest}, self.note, f"{self.spell} is in the notes but missing from the JSON")
        self.rejects({**self.data, "prepared": [self.spell.lower(), *rest]}, self.note, self.spell, self.spell.lower())
        self.rejects(self.data, self.note.replace(self.entry, ""), f"{self.spell} is prepared in the JSON but missing")
        self.rejects({**self.data, "cantrips": self.data["cantrips"][1:]}, self.note, self.data["cantrips"][0])

    def test_entry_without_usable_text(self):
        heading = self.entry.splitlines()[0] + "\n\n"
        for broken in (heading, self.entry.replace("|", ",")):
            self.rejects(self.data, self.note.replace(self.entry, broken), f"{self.spell} has no usable text")

    def test_older_heading_without_text_or_json_entry(self):
        note = "# Old\n\n## Spellcasting\n\n### Fire Bolt\n\n### Light\n"
        data = {"casting": "intelligence", "cantrips": [], "prepared": [], "unprepared": []}
        with self.assertRaisesRegex(ValueError, "Fire Bolt has no usable text.*Light has no usable text"):
            check_spells(data, note)

    def test_always_prepared_spells(self):
        self.rejects({**self.data, "always_prepared": ["Shield"]}, self.note, "Shield is always prepared")

    def test_failed_check_writes_nothing(self):
        data, note = load_notes(FIXTURES / "v1/wired-wizard.md")
        swap = {"Magic Missile": "Mage Armor", "Mage Armor": "Magic Missile"}
        for key in ("prepared", "unprepared"):
            data[key] = [swap.get(name, name) for name in data[key]]
        with TemporaryDirectory() as folder:
            notes = Path(folder) / "Wizard.md"
            notes.write_text(note, encoding="utf-8")
            companion = notes.parent / ".json/Wizard.json"
            companion.parent.mkdir()
            companion.write_text(json.dumps(data), encoding="utf-8")
            before = companion.read_bytes()
            for extra in (["--field-template", str(notes.parent / "fields.json")], [str(notes.parent / "Wizard.pdf")],
                          ["--check-spells"]):
                result = subprocess.run([sys.executable, str(SCRIPTS / "fill_base_sheet.py"), str(notes), *extra],
                                        capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Mage Armor", result.stderr)
            self.assertEqual(sorted(p.name for p in notes.parent.iterdir()), [".json", "Wizard.md"])
            self.assertEqual(companion.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
