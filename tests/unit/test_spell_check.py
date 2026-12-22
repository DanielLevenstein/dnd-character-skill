"""Exports stop when the notes and JSON disagree about spells, and name spells that have no rules text."""
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from xml.etree import ElementTree
from zipfile import ZipFile

import pymupdf

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / ".agents/skills/create-dnd-character-sheets/scripts"
sys.path.insert(0, str(SCRIPTS))

from fill_base_sheet import check_spells, load_notes, spell_entries
from layout_appendix import render as render_appendix

FIXTURES = ROOT / "tests/fixtures/character_notes"


class SpellCheckTests(unittest.TestCase):
    def setUp(self):
        self.data = {"casting": "Intelligence", "cantrips": ["Light"], "prepared": ["Magic Missile"]}
        self.note = """## Spells
### Cantrips
#### Light
Spell level: 0
Evocation | Action | Touch | V, M | 1 hour
### Prepared Spells
#### Level 1
##### Magic Missile
Spell level: 1
Evocation | Action | 120 ft. | V, S | Instantaneous
## Sources
"""
        self.spell = self.data["prepared"][0]
        self.entry = re.search(rf"^#+ {re.escape(self.spell)}\n.*?(?=^#{{1,5}} |\Z)", self.note, re.M | re.S)[0]

    def rejects(self, data, note, *words):
        with self.assertRaises(ValueError) as caught:
            check_spells(data, note)
        for word in words:
            self.assertIn(word, str(caught.exception))

    def test_every_fixture_exports_without_a_stop(self):
        for path in FIXTURES.glob("v[01]/*.md"):
            if (path.parent / ".json" / f"{path.stem}.json").exists():
                with self.subTest(path.name):
                    warnings = check_spells(*load_notes(path))
                    if path.parent.name == "v1":
                        self.assertEqual(warnings, [])

    def test_moved_dropped_added_and_renamed_spells_stop(self):
        rest = self.data["prepared"][1:]
        self.rejects({**self.data, "prepared": rest, "unprepared": [self.spell]}, self.note,
                     f"{self.spell} is prepared in the notes but unprepared in the JSON")
        self.rejects({**self.data, "prepared": rest}, self.note, f"{self.spell} is in the notes but missing from the JSON")
        self.rejects({**self.data, "prepared": [self.spell.lower(), *rest]}, self.note, self.spell, self.spell.lower())
        self.rejects(self.data, self.note.replace(self.entry, ""), f"{self.spell} is prepared in the JSON but missing")
        self.rejects({**self.data, "cantrips": self.data["cantrips"][1:]}, self.note, self.data["cantrips"][0])
        self.rejects({**self.data, **dict.fromkeys(("cantrips", "prepared", "unprepared"))}, self.note, self.spell)
        self.rejects({**self.data, "always_prepared": ["Shield"]}, self.note, "Shield is always prepared")

    def test_gaps_that_only_warn(self):
        groups = ("cantrips", "prepared", "unprepared")
        self.assertIn("no spell lists", check_spells(
            {key: value for key, value in self.data.items() if key not in (*groups, "always_prepared")}, self.note)[0])
        self.assertIn("no casting ability", check_spells({**self.data, "casting": None}, self.note)[0])
        self.assertEqual(check_spells({}, ""), [])

    def test_entry_without_text_keeps_its_name_and_level(self):
        heading = self.entry.splitlines()[0]
        for text in ("", "Spell level: 1\n", "Spell level: 1\nSource: pending\n", "Text pending.\n"):
            with self.subTest(text=text):
                note = self.note.replace(self.entry, f"{heading}\n\n{text}\n")
                warning, = check_spells(self.data, note)
                self.assertIn(self.spell, warning)
                self.assertEqual({name: level for name, level, *_ in spell_entries(note)}[self.spell], 1)

    def test_other_headings_are_not_spells(self):
        note = ("## Spells\n\n### Spellbook and Preparation\n\nBook order.\n\n#### Cantrips\n##### Cantrip Name\n"
                "### Prepared Spells\n\n#### Spell Level\n\n### Unprepared Spells\n\nNone.\n\n## Sources\n")
        self.assertEqual(list(spell_entries(note)), [])

    def export(self, layout, change=lambda data, note: note):
        """Export Wired Wizard with the packaged command. Return the folder and last result."""
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        folder = Path(temporary.name)
        data, note = load_notes(FIXTURES / "v1/wired-wizard.md")
        data["layout"] = layout
        layout_name, base = layout.split()
        note = re.sub(r"^- Layout:.*$", f"- Layout: {layout_name}", change(data, note), flags=re.M)
        note = re.sub(r"^- Base:.*$", f"- Base: {base}", note, flags=re.M)
        (folder / ".json").mkdir()
        (folder / ".json/w.json").write_text(json.dumps(data), encoding="utf-8")
        (folder / "w.md").write_text(note, encoding="utf-8")
        for args in (["--field-template", folder / "f.json"], [folder / "w.pdf", "--fields", folder / "f.json"]):
            result = subprocess.run([sys.executable, str(SCRIPTS / "fill_base_sheet.py"), str(folder / "w.md"),
                                     *map(str, args)], capture_output=True, text=True)
            if result.returncode:
                break
        return folder, result

    @staticmethod
    def without_text(data, note):
        return re.sub(r"(^#+ Magic Missile\n).*?(?=^#{1,5} )", r"\1Spell level: 1\n\n", note, flags=re.M | re.S)

    def test_missing_casting_ability_keeps_confirmed_spells(self):
        def without_ability(data, note):
            data.pop("casting")
            return note

        for layout in ("Default Modern", "Default Classic"):
            with self.subTest(layout):
                folder, result = self.export(layout, without_ability)
                self.assertEqual(result.returncode, 0, result.stderr)
                data = json.loads((folder / ".json/w.json").read_text())
                expected = data["cantrips"] + data["prepared"]
                if layout == "Default Classic":
                    expected += data["unprepared"]
                with pymupdf.open(folder / "w.pdf") as doc:
                    fields = {w.field_name: w.field_value for page in doc for w in page.widgets()}
                    self.assertFalse(fields["spellcasting_ability"])
                    self.assertCountEqual(expected, [value for key, value in fields.items()
                                                     if value and key.startswith("spell_") and key.endswith("_name")])

    def test_name_is_printed_when_text_is_missing(self):
        for layout in ("Default Modern", "Default Classic"):
            with self.subTest(layout):
                folder, result = self.export(layout, self.without_text)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("tell the player: No rules text for Magic Missile", result.stderr)
                with pymupdf.open(folder / "w.pdf") as doc:
                    fields = {w.field_name: w.field_value for page in doc for w in page.widgets()}
                    self.assertIn("Magic Missile", "".join(page.get_text() for page in doc))
                name = next(key for key, value in fields.items() if value == "Magic Missile" and "spell" in key)
                row = {key: value for key, value in fields.items() if key.startswith(name[:-4])}
                if layout == "Default Modern":
                    self.assertEqual({key[len(name) - 4:]: value for key, value in row.items() if value not in ("", "Off")},
                                     {"name": "Magic Missile", "level": "1"})
                else:
                    self.assertNotEqual(row[name[:-4] + "prepared"], "Off")

    def test_appendix_leaves_room_for_the_description(self):
        shield = "Shield\nAbjuration | Reaction | Self | V, S | 1 round\nText."
        for template in ("dynamic", "extended"):
            for text in (f"Magic Missile\n\n{shield}", f"{shield}\n\nMagic Missile"):
                with self.subTest(template=template, text=text), TemporaryDirectory() as folder:
                    base, output = Path(folder) / "base.pdf", Path(folder) / "out.pdf"
                    with pymupdf.open() as doc:
                        doc.new_page(width=612, height=792)
                        doc.save(base)
                    render_appendix({"name": "W", "template": template, "pages": [
                        {"kind": "spells", "title": "Detailed Spells", "stats": {}, "sections": [
                            {"heading": "Level 1 Spells", "text": text, "spell_names": ["Magic Missile", "Shield"]}]}]},
                        base, output)
                    with pymupdf.open(output) as doc:
                        fields = [w for page in doc for w in page.widgets()]
                        name = next(w for w in fields if w.field_value == "Magic Missile")
                        description = next(w for w in fields if w.field_flags & pymupdf.PDF_TX_FIELD_IS_MULTILINE
                                           and not w.field_value.strip() and abs(w.rect.y0 - name.rect.y1) < 0.5)
                        self.assertGreater(description.rect.height, 3 * 1.2 * name.text_fontsize)
                        self.assertFalse(description.field_flags & pymupdf.PDF_FIELD_IS_READ_ONLY)
                        others = [w for w in fields if "Abjuration" in (w.field_value or "")]
                        self.assertEqual(len(others), 1)

    def test_every_appendix_leaves_three_empty_lines(self):
        import fixture_population as v1
        data, note = load_notes(FIXTURES / "v1/wired-wizard.md")
        note = self.without_text(data, note)
        for layout in ("Fancy Modern", "Fancy Classic", "Extended Modern", "Dynamic Classic"):
            with self.subTest(layout), TemporaryDirectory() as folder:
                data["layout"] = layout
                values = v1.fill_base_sheet.values_from_notes(data, note)
                v1.render_pdf(data, note, values, Path(folder))
                with pymupdf.open(Path(folder) / "character-sheet.pdf") as doc:
                    fields = [w for page in doc for w in page.widgets() if w.field_name.startswith(
                        ("appendix_", "Appendix_", "Dynamic_"))]
                    if layout.startswith("Fancy"):
                        text = next(w.field_value for w in fields if re.search(r"^Magic Missile$", w.field_value or "", re.M))
                        self.assertRegex(text, r"(?m)^Magic Missile\n\n\n\n")
                    else:
                        name = next(w for w in fields if w.field_value == "Magic Missile")
                        below = next(w for w in fields if w.field_name in (
                            name.field_name + "_text", name.field_name.removesuffix("_spell_1")) and w is not name)
                        self.assertFalse(re.sub(r"(?i)^granted by:.*$", "", below.field_value, flags=re.M).strip())
                        self.assertGreater(below.rect.height, 3 * 1.2 * name.text_fontsize)

    def test_word_leaves_three_empty_lines(self):
        import word_warrior
        data = json.loads(word_warrior.FIXTURE.read_text())
        data["prepared"][1][5] = ""
        with TemporaryDirectory() as folder:
            fixture = Path(folder) / "w.json"
            fixture.write_text(json.dumps(data))
            with patch.object(word_warrior, "FIXTURE", fixture):
                _, abilities = word_warrior.generate(Path(folder))
            with ZipFile(abilities) as archive:
                body = ElementTree.fromstring(archive.read("word/document.xml")).find("{*}body")
        text = ["".join(node.itertext()).strip() for node in body]
        shield = text.index("Shield")
        self.assertEqual(text[shield + 2:shield + 7], ["Description:", "", "", "", "Granted By: Wizard"])

    def test_disagreement_writes_nothing(self):
        def swap(data, note):
            names = {"Magic Missile": "Mage Armor", "Mage Armor": "Magic Missile"}
            for key in ("prepared", "unprepared"):
                data[key] = [names.get(name, name) for name in data[key]]
            return note
        folder, result = self.export("Default Modern", swap)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Mage Armor", result.stderr)
        self.assertEqual(sorted(p.name for p in folder.iterdir()), [".json", "w.md"])


if __name__ == "__main__":
    unittest.main()
