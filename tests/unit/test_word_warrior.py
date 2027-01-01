import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree
from zipfile import ZipFile

import word_warrior as warrior


def read(path):
    with ZipFile(path) as archive:
        return ElementTree.fromstring(archive.read(warrior.DOCUMENT))


class WordWarriorTest(unittest.TestCase):
    def assert_equipment_body_text(self, notes):
        paragraphs = notes.findall(".//{*}p")
        heading, = [p for p in paragraphs if "".join(p.itertext()) == "Equipment:"]
        style = heading.find("./{*}pPr/{*}pStyle")
        self.assertEqual(style.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val"), "Heading5")
        inventory = paragraphs[paragraphs.index(heading) + 1]
        self.assertIsNone(inventory.find("./{*}pPr/{*}pStyle"))
        self.assertIn("Robe, spellbook", "".join(inventory.itertext()))
        self.assertIn("Pack: Scholar’s pack", "".join(inventory.itertext()))

    def assert_spell_tables(self, abilities, data):
        expected = []
        for group in ("cantrips", "prepared", "unprepared"):
            for name, time, distance, duration, components, description in data[group]:
                level = "0" if group == "cantrips" else "1"
                notes = components + (" • Ritual" if group == "unprepared" else "")
                expected.append([level, name, time, distance, duration, notes])
        tables = abilities.findall(".//{*}tbl")
        self.assertEqual(len(tables), len(expected))
        for table, spell in zip(tables, expected, strict=True):
            labels, values = [["".join(cell.itertext()).strip() for cell in row.findall("{*}tc")]
                              for row in table.findall("{*}tr")]
            self.assertEqual(labels, ["Spell Level", "Spell Name", "Casting Time", "Distance", "Duration", "Notes"])
            self.assertEqual(values, spell)
        paragraphs = ["".join(p.itertext()) for p in abilities.findall("./{*}body/{*}p")]
        self.assertNotIn("Spell Name", paragraphs)
        self.assertNotIn("Granted By: Source", paragraphs)
        self.assertEqual(paragraphs.count("Granted By: Wizard"), len(expected))

    def test_both_word_documents(self):
        with TemporaryDirectory() as folder:
            self.check_documents(warrior.generate(Path(folder)))

    def check_documents(self, paths):
        data = json.loads(warrior.FIXTURE.read_text())
        notes, abilities = map(read, paths)
        self.assert_equipment_body_text(notes)
        tables = notes.findall(".//{*}tbl")
        self.assertEqual(len(tables), 6)
        for doc in (notes, abilities):
            text = list(doc.itertext())
            self.assertIn(data["story"], text)
            self.assertIn(data["sources"], text)
            self.assertIn("Word Warrior", "".join(text))
            for paragraph in doc.findall(".//{*}p"):
                self.assertNotRegex("".join(paragraph.itertext()), r"(?i)\((?:not prepared|continued)\)\s*$")
        self.assert_spell_tables(abilities, data)
        for group in ("cantrips", "prepared", "unprepared"):
            table = tables[{"cantrips": 3, "prepared": 4, "unprepared": 5}[group]]
            for name, *_, description in data[group]:
                self.assertIn(name, list(table.itertext()))
                self.assertIn(name, list(abilities.itertext()))
                self.assertIn(description, list(abilities.itertext()))
        rituals = [list(row.itertext()) for row in tables[5].findall("{*}tr")[1:]]
        self.assertEqual([(row[1], row[-2]) for row in rituals], [
            ("Comprehend Languages", "Ritual"), ("Detect Magic", "Ritual")
        ])
        for row in rituals:
            self.assertNotIn(row[1], list(tables[4].itertext()))
        ranges = [list(row.itertext())[4] for row in tables[1].findall("{*}tr")]
        self.assertEqual(ranges, ["Range", "20/60 ft.", "5 ft.", "120 ft.", "60 ft."])
        self.assertNotIn("Spell Level", ["".join(p.itertext()) for p in notes.findall("./{*}body/{*}p")])
        for table in tables[3:]:
            header, *spells = [[*row.itertext()][-1] for row in table.findall("{*}tr")]
            self.assertEqual((header, set(spells)), ("Granted By", {"Wizard"}))
        features = "".join(abilities.itertext())
        self.assertIn("Ritual Adept", features)
        self.assertIn("even when unprepared", features)
        self.assertIn("spend no slot", features)
        self.assertIn("HP: 8/8", "".join(notes.itertext()))
        self.assertIn("INT 17", "".join(notes.itertext()))

    def test_unused_table_is_omitted(self):
        with TemporaryDirectory() as folder:
            self.check_without_unprepared(warrior.generate(Path(folder), include_unprepared=False))

    def check_without_unprepared(self, paths):
        for path in paths:
            self.assertTrue(path.name.startswith("Unprepared Practitioner Character "))
        notes, abilities = map(read, paths)
        self.assert_equipment_body_text(notes)
        data = json.loads(warrior.FIXTURE.read_text())
        data["unprepared"] = []
        self.assert_spell_tables(abilities, data)
        self.assertEqual(len(notes.findall(".//{*}tbl")), 5)
        for document in (notes, abilities):
            text = "".join(document.itertext())
            self.assertIn("Unprepared Practitioner", text)
            self.assertNotIn("Word Warrior", text)
            self.assertNotIn("Unprepared Spells", text)
            self.assertNotIn("Detect Magic", text)
            self.assertNotIn("Comprehend Languages", text)
            self.assertIn("Magic Missile", text)
