"""Check Extended fields after a viewer redraw, including text near page breaks."""
from math import ceil
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest

import fixture_population as fixtures


class ExtendedRedraw(unittest.TestCase):
    def check_redraw(self, slug):
        data, note = fixtures.load_notes(fixtures.FIXTURES / f"{slug}.md")
        fields = fixtures.field_template(data, note)["fields"]
        spells = []
        with TemporaryDirectory() as tmp:
            path = fixtures.render_pdf(data, note, {k: v for k, v in fields.items() if v is not None}, Path(tmp))
            with fixtures.pdf.open(path) as doc:
                for page in doc:
                    for body in page.widgets():
                        if re.fullmatch(r"appendix_\d+_spell_\d+", body.field_name):
                            spells.append(body.field_value)
                        if not body.field_name.startswith("appendix_") or not body.field_value:
                            continue
                        if not body.field_flags & fixtures.pdf.PDF_TX_FIELD_IS_MULTILINE:
                            continue
                        with self.subTest(page=page.number + 1, field=body.field_name):
                            expected = body.field_value.split()
                            self.assertGreaterEqual(body.text_fontsize, 6)
                            # PDFKit redraws 9.5 pt as 10 pt. Verify the visible
                            # text inside the field after regenerating its appearance.
                            body.text_fontsize = ceil(body.text_fontsize)
                            body.border_width = 0
                            body.update()
                            self.assertEqual(page.get_text("text", clip=body.rect).split(), expected)
        return spells, data

    def test_extended_modern_spells(self):
        spells, data = self.check_redraw("wired-wizard")
        self.assertIn("Comprehend Languages", spells)
        self.assertCountEqual(spells, data["cantrips"] + data["prepared"] + data["unprepared"])

    def test_extended_classic(self):
        spells, _ = self.check_redraw("barbra-bard")
        self.assertIn("Phantasmal Force", spells)
