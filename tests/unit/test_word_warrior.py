import json
import os
import posixpath
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree
from zipfile import ZipFile

import word_warrior as warrior

DOWNLOADS = Path(os.environ.get("DND_TEST_DOWNLOADS", warrior.ROOT / "dist/templates"))
NOTES, ABILITIES = "Character Notes Template v4.docx", "Appendix Template Extended v3.docx"
NOTES_DOWNLOAD, ABILITIES_DOWNLOAD = "Extended-Character-Notes.docx", "Extended-Character-Abilities.docx"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

SPELL = ("Spell Level", "Spell Name", "Casting Time", "Distance", "Duration", "Notes")
NOTES_SPELL = (*SPELL, "Granted By")
WEAPONS = ("Weapon", "Attack Bonus", "Damage", "Type", "Range", "Notes")
LEVEL_2 = [["Misty Step", "Bonus Action", "Self", "Instant", "V", "Teleport up to 30 feet to a space you can see."],
           ["Web", "Action", "60 ft.", "1 hour", "V, S, M", "Fill a 20-foot cube with sticky webbing."]]


def outline(path):
    """Every heading as (level, text), every table as its column labels, and each Granted By line, in order."""
    parts = []
    for node in read(path).find("{*}body"):
        text = "".join(t.text or "" for t in node.iter(W + "t")).strip()
        style = node.find("./{*}pPr/{*}pStyle")
        if node.tag == W + "tbl":
            parts.append(tuple("".join(cell.itertext()).strip() for cell in node.find("{*}tr").findall("{*}tc")))
        elif style is not None and style.get(W + "val").startswith("Heading") and text:
            parts.append((int(style.get(W + "val")[-1]), text.rstrip(":")))
        elif text.startswith("Granted By:"):
            parts.append(text)
    return parts


def table_rows(table):
    return [["".join(cell.itertext()).strip() for cell in row.findall("{*}tc")] for row in table.findall("{*}tr")]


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

    def test_blank_notes_layout(self):
        """The model's Notes have a heading for each spell level. The player's download does not."""
        for path, level_heading in ((warrior.TEMPLATES / NOTES, [(6, "Spell Level")]), (DOWNLOADS / NOTES_DOWNLOAD, [])):
            with self.subTest(document=path.name):
                parts = outline(path)
                weapons = parts.index((5, "Weapons"))
                self.assertEqual(parts[weapons + 1], WEAPONS)
                spells = parts.index((2, "Spells"))
                self.assertEqual(parts[spells + 1:parts.index((2, "Background Features"))], [
                    (5, "Cantrips"), NOTES_SPELL,
                    (5, "Prepared Spells"), *level_heading, NOTES_SPELL,
                    (5, "UnPrepared Spells"), NOTES_SPELL,
                ])

    def test_blank_abilities_layout(self):
        model = outline(warrior.TEMPLATES / ABILITIES)
        block = [(5, "Spell Name"), SPELL, "Granted By: Source"]
        self.assertEqual(model[model.index((2, "Spells")) + 1:], [
            (4, "Cantrips"), *block,
            (3, "Prepared Spells"), (4, "Level 1"), *block,
            (3, "Unprepared Spells"), (4, "Level 1"), *block,
            (1, "Full Backstory"),
        ])
        # The download is lighter on purpose.
        download = outline(DOWNLOADS / ABILITIES_DOWNLOAD)
        self.assertEqual(download[download.index((2, "Spells")) + 1:], [
            (5, "Prepared Spells"), SPELL, "Granted By: Source",
            (5, "UnPrepared Spells"), SPELL, "Granted By: Source",
            (1, "Full Backstory"),
        ])

    def test_word_downloads_are_the_player_files(self):
        for name in (NOTES_DOWNLOAD, ABILITIES_DOWNLOAD):
            with self.subTest(document=name):
                self.assertEqual((DOWNLOADS / name).read_bytes(), (warrior.TEMPLATES / name).read_bytes())

    def test_word_files_are_complete(self):
        """Every part is readable XML and every internal link points to a part in the file."""
        paths = [warrior.TEMPLATES / NOTES, warrior.TEMPLATES / ABILITIES,
                 DOWNLOADS / NOTES_DOWNLOAD, DOWNLOADS / ABILITIES_DOWNLOAD]
        for path in paths:
            with self.subTest(document=path.name), ZipFile(path) as archive:
                self.assertIsNone(archive.testzip())
                names = set(archive.namelist())
                for name in names:
                    if name.endswith((".xml", ".rels")):
                        root = ElementTree.fromstring(archive.read(name))
                    if name.endswith(".rels"):
                        folder = name.rpartition("_rels/")[0]
                        for link in root:
                            if link.get("TargetMode") != "External":
                                target = posixpath.normpath(posixpath.join("/", folder, link.get("Target")))[1:]
                                self.assertIn(target, names)

    def test_notes_values_are_in_their_columns(self):
        data = json.loads(warrior.FIXTURE.read_text())
        with TemporaryDirectory() as folder:
            notes = read(warrior.generate(Path(folder))[0])
        tables = [table_rows(table) for table in notes.findall(".//{*}tbl")]
        self.assertEqual(tables[1][:2], [list(WEAPONS), ["Dagger (2)", "+4", "1d4 + 2", "Piercing", "20/60 ft.", "Finesse, light"]])
        for table, group, level in zip(tables[3:], ("cantrips", "prepared", "unprepared"), "011", strict=True):
            expected = [[level, *spell[:4], "Ritual" if group == "unprepared" else spell[4], "Wizard"] for spell in data[group]]
            self.assertEqual(table, [list(NOTES_SPELL), *expected])

    def test_two_prepared_spell_levels(self):
        data = json.loads(warrior.FIXTURE.read_text())
        with TemporaryDirectory() as folder:
            paths = warrior.generate(Path(folder), prepared_2=LEVEL_2)
            notes, abilities = map(outline, paths)
            tables = [table_rows(table) for table in read(paths[0]).findall(".//{*}tbl")]
            entries = [table_rows(table)[1][:2] for table in read(paths[1]).findall(".//{*}tbl")]
        start, end = notes.index((5, "Prepared Spells")), notes.index((5, "Unprepared Spells"))
        self.assertEqual(notes[start + 1:end], [(6, "Level 1"), NOTES_SPELL, (6, "Level 2"), NOTES_SPELL])
        self.assertEqual([[row[:2] for row in table[1:]] for table in tables[4:6]],
                         [[["1", spell[0]] for spell in data["prepared"]], [["2", spell[0]] for spell in LEVEL_2]])
        start, end = abilities.index((3, "Prepared Spells")), abilities.index((3, "Unprepared Spells"))
        expected = []
        for level, spells in (("1", data["prepared"]), ("2", LEVEL_2)):
            expected.append((4, f"Level {level}"))
            for spell in spells:
                expected += [(5, spell[0]), SPELL, "Granted By: Wizard"]
                self.assertIn([level, spell[0]], entries)
        self.assertEqual(abilities[start + 1:end], expected)

    def test_duration_column_fits_common_words(self):
        """A longer word than the column would break in the middle."""
        for path in (warrior.TEMPLATES / NOTES, warrior.TEMPLATES / ABILITIES,
                     DOWNLOADS / NOTES_DOWNLOAD, DOWNLOADS / ABILITIES_DOWNLOAD):
            tables = [table.findall("{*}tr") for table in read(path).findall(".//{*}tbl")]
            tables = [rows for rows in tables if "".join(rows[0].itertext()).startswith("Spell Level")]
            self.assertTrue(tables, path.name)
            for cells in (row.findall("{*}tc") for rows in tables for row in rows):
                width = int(cells[SPELL.index("Duration")].find("./{*}tcPr/{*}tcW").get(W + "w")) / 20 - 12
                for word in ("Instantaneous", "Concentration,"):
                    with self.subTest(document=path.name, word=word):
                        self.assertLessEqual(warrior.pdf.get_text_length(word, fontsize=8), width)
