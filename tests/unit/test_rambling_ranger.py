"""Exercise fixed multiline fields and continuation pages with one saved journal."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/skills/create-dnd-character-sheets/scripts"))
from check_pdf_fonts import check_pdf_fonts
from fill_base_sheet import fill, template_path
from font_limits import MIN_SIZE
from layout_appendix import render


class RamblingRangerTest(unittest.TestCase):
    def test_multiline_overflow(self):
        with TemporaryDirectory() as folder:
            self.export_and_check(Path(folder))

    def export_and_check(self, folder):
        case = json.loads((ROOT / "tests/fixtures/rambling-ranger.json").read_text())
        journal = "\n\n".join(case["journal"])
        base = folder / "base.pdf"
        fields = {"character_name": case["name"], "character_class": "Ranger", "level": 1,
                  "appearance": case["appearance"], "equipment": case["equipment"],
                  "backstory": case["summary"]}
        # A fixed field must reject the long original before writing an unreadable file.
        with self.assertRaisesRegex(ValueError, f"backstory cannot fit at {MIN_SIZE} pt"):
            fill("Modern", {**fields, "backstory": journal}, base)
        self.assertFalse(base.exists())
        fill("Modern", fields, base)
        sheet = folder / "Rambling-Ranger-Character-Sheet---Extended-Modern.pdf"
        spec = {"name": case["name"], "template": "extended", "auto_paginate": True,
                "pages": [{"kind": "text", "title": "Trail journal",
                           "sections": [{"heading": "Full Backstory", "text": journal}]}]}
        render(spec, base, sheet)
        self.assertEqual(check_pdf_fonts(template_path("Modern"), sheet), [])
        remaining = {"appearance", "equipment", "backstory"}
        chunks = []
        with pdf.open(sheet) as doc:
            for page in doc:
                for field in page.widgets(types=[pdf.PDF_WIDGET_TYPE_TEXT]):
                    if field.field_name in remaining:
                        remaining.remove(field.field_name)
                        self.assertEqual(field.field_value, fields[field.field_name])
                    elif field.field_name.startswith("appendix_") and field.field_flags & pdf.PDF_TX_FIELD_IS_MULTILINE:
                        chunks.append((page.number, field.field_value))
                    else:
                        continue
                    self.assertEqual(page.get_textbox(field.rect).split(), field.field_value.split(),
                                     f"Clipped text in {field.field_name}")
        self.assertFalse(remaining)
        self.assertGreaterEqual(len({number for number, _ in chunks}), 2)
        self.assertEqual("\n\n".join(text for _, text in chunks), journal)
        return (sheet,)
