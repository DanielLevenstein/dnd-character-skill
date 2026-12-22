"""The same overlong weapon and spell values must survive editable Word and PDF exports."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import pymupdf as pdf

import word_warrior
from unit.test_word_warrior import read

sys.path.insert(0, str(word_warrior.TEMPLATES.parents[1] / "scripts"))
from check_pdf_fonts import check_pdf_fonts
from check_word_fonts import ABILITIES, NOTES, check_word_fonts
from fill_base_sheet import fill, template_path
from font_limits import MIN_SIZE, PREFERRED_SIZE


class ComplexCaptionsTest(unittest.TestCase):
    def test_overflow_in_both_formats(self):
        with TemporaryDirectory() as folder:
            self.export_and_check(Path(folder))

    def assert_details(self, doc, heading, label, expected):
        body = list(doc.find("{*}body"))
        index, = [i for i, node in enumerate(body) if "".join(node.itertext()) == heading]
        table = body[index - 1]
        self.assertTrue(table.tag.endswith("}tbl"))
        row, = [r for r in table.findall("{*}tr") if label in list(r.itertext())]
        for number, (column, text) in enumerate(expected, 1):
            marker = f"[{number}]"
            self.assertIn(marker, "".join(row.itertext()))
            self.assertNotIn(text, "".join(table.itertext()))
            detail = body[index + number]
            self.assertIsNone(detail.find("./{*}pPr/{*}pStyle"))
            self.assertEqual("".join(detail.itertext()), f"{marker} {label} — {column}: {text}")

    def export_and_check(self, folder):
        case = json.loads(word_warrior.CAPTIONS.read_text())
        notes, abilities = word_warrior.generate(folder, captions=case)
        check_word_fonts(NOTES, notes)
        check_word_fonts(ABILITIES, abilities)
        self.assert_details(read(notes), "Weapon notes", case["weapon"], [("Notes", case["weapon_notes"])])
        for path in (notes, abilities):
            self.assert_details(read(path), "Spell notes", case["spell"],
                                [("Casting Time", case["casting_time"]), ("Notes", case["spell_notes"])])
        # A focused Modern table sample uses the same captions, without model inference.
        sheet = folder / "Complex Captions Table Test.pdf"
        values = {
            "character_name": case["name"], "character_class": "Wizard", "level": 1,
            "attack_1_name": case["weapon"], "attack_1_bonus": "+1",
            "attack_1_damage": "1d6-1 bludgeoning", "attack_1_notes": case["weapon_notes"],
            "spell_01_name": case["spell"], "spell_01_level": 1, "spell_01_range": "Self",
            "spell_01_casting_time": case["casting_time"], "spell_01_notes": case["spell_notes"],
            "class_features": "Ritual Adept and Arcane Recovery",
        }
        fill("Modern", values, sheet, casting=True)
        self.assertEqual(check_pdf_fonts(template_path("Modern"), sheet), [])
        with pdf.open(sheet) as doc:
            fields = {w.field_name: w for page in doc for w in page.widgets(types=[pdf.PDF_WIDGET_TYPE_TEXT])}
            details = fields["class_features"]
            self.assertTrue(details.field_value.startswith(values["class_features"]))
            visible = " ".join(doc[0].get_textbox(details.rect).split())
            self.assertNotIn("Table notes", visible)
            for name, caption, label in (
                ("attack_1_notes", "Versatile", "Quarterstaff"),
                ("spell_01_casting_time", "React.", "Shield (casting time)"),
                ("spell_01_notes", "V, S", "Shield"),
            ):
                cell = fields[name]
                self.assertGreaterEqual(cell.text_fontsize, PREFERRED_SIZE)
                self.assertEqual(cell.field_value, caption)
                self.assertIn(f"{label}: {values[name]}", visible)
                self.assertEqual(details.field_value.count(values[name]), 1)
        return notes, abilities, sheet

    def test_unresolvable_overflow_stops_export(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "unreadable.pdf"
            for field in ("character_name", "attack_1_notes"):
                with self.subTest(field=field), self.assertRaisesRegex(ValueError, f"{MIN_SIZE} pt"):
                    fill("Modern", {field: "too much text " * 500}, path)
                self.assertFalse(path.exists())
