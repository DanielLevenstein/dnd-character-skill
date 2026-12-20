"""Reviewed text styles per PDF page and editable field family. No release-derived baselines."""
from collections import Counter
import json
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / ".agents/skills/create-dnd-character-sheets/assets/templates"
sys.path.insert(0, str(SOURCE.parents[1] / "scripts"))
from check_pdf_fonts import check_pdf_fonts, family
from fill_base_sheet import fill, template_path

DOWNLOADS = Path(os.environ.get("DND_TEST_DOWNLOADS", ROOT / "dist/templates"))
PROFILES = json.loads((ROOT / "tests/fixtures/pdf-fonts.json").read_text())
BASES = {"Classic": "dnd-5e-2014-character-sheet-fillable.pdf",
         "Modern": "dnd-5e-2024-character-sheet-fillable.pdf"}


def check_page(page, expected, layout=""):
    # Include visible labels and saved appearances, even on pages without form fields.
    text = Counter(f"{s['font']} {s['size']:.2f}" for block in page.get_text("dict")["blocks"]
                   for line in block.get("lines", ()) for s in line["spans"] if s["text"].strip())
    wanted = Counter(expected["text"])
    if layout == "Fancy":  # The blank-sheet generator renumbers the footer in regular Helvetica.
        wanted["Helvetica-Bold 8.00"] -= 1
        wanted["Helvetica 8.00"] += 1
    if layout == "Dynamic" and any("_Base" in names for names in expected["fields"].values()):
        wanted["Helvetica 9.00"] += 1
    if text != wanted:
        raise ValueError(f"unexpected text styles {dict(text-wanted)}, missing {dict(wanted-text)}")

    check_fields(page, expected)


def check_fields(page, expected):
    styles = {name: font for font, names in expected["fields"].items() for name in names.split()}
    seen = set()
    for widget in page.widgets(types=[pdf.PDF_WIDGET_TYPE_TEXT]):
        name = widget.field_name
        # Classic cantrip rows use a different size from leveled spells.
        key = re.sub(r"\d+", "#", name.replace("spell_level_0_", "cantrip_"))
        font = family(widget.text_font)
        actual = f"{font} {widget.text_fontsize:g}"
        if styles.get(key) != actual:
            raise ValueError(f"{name}: expected {styles.get(key)}, found {actual}")
        seen.add(key)
    if styles.keys() - seen:
        raise ValueError(f"missing field groups {sorted(styles.keys() - seen)}")


class PdfFonts(unittest.TestCase):
    def check_document(self, path, pages):
        with pdf.open(path) as doc:
            self.assertEqual(len(doc), len(pages), path.name)
            for page, (profile, layout) in zip(doc, pages, strict=True):
                with self.subTest(file=path.name, page=page.number + 1):
                    check_page(page, profile, layout)

    def test_template_fonts(self):
        self.assertEqual({p.name for p in SOURCE.glob("*.pdf")}, set(PROFILES))
        for name, pages in PROFILES.items():
            self.check_document(SOURCE / name, [(page, "") for page in pages])

    def test_download_fonts(self):
        fancy = Path(os.environ.get("DND_FANCY_TEMPLATE", "Character Template Fancy.v4.pdf")).name
        appendices = {"Default": [], "Fancy": PROFILES[fancy], "Dynamic": PROFILES["Appendix Template Dynamic v1.pdf"]}
        plans = {}
        for base, name in BASES.items():
            for layout, appendix in appendices.items():
                plans[f"{base}-{layout}-Sheet.pdf"] = ([(p, "") for p in PROFILES[name]] +
                                                       [(p, layout) for p in appendix])
        holidays = {"Holiday-Christmas-Sheet.pdf": "Character Template Christmas v1.pdf",
                    "Holiday-New-Year-Midnight-Chimes.pdf": "Character Template New Year Midnight-Chimes.pdf",
                    "Holiday-New-Year-Festivals.pdf": "Character Template New Year New-Year-Festivals.pdf",
                    "Holiday-New-Year-New-Life.pdf": "Character Template New Year New-Year-New-Life.pdf"}
        available = {p.name: p for p in DOWNLOADS.glob("*.pdf")}
        if existing := os.environ.get("DND_TEST_EXISTING"):
            for path in Path(existing).glob("*.pdf"):
                available.setdefault(path.name, path)
        for holiday, source in holidays.items():
            if holiday in available:
                plans[holiday] = [(p, "") for p in PROFILES[source]]
        self.assertEqual(set(available), set(plans))
        for name, plan in plans.items():
            self.check_document(available[name], plan)

    def test_filled_base_fields_preserve_fonts(self):
        for layout in BASES:
            with self.subTest(layout=layout), TemporaryDirectory() as folder:
                output = Path(folder) / "filled.pdf"
                fill(layout, {"character_name": "Test", "strength_score": "16"}, output)
                self.assertEqual(check_pdf_fonts(template_path(layout), output), [])

    def test_wrong_field_family_and_size_are_rejected(self):
        source = template_path("Modern")
        for attr, change in (("text_font", "Cour"), ("text_fontsize", 5)):
            with self.subTest(attribute=attr), TemporaryDirectory() as folder:
                output = Path(folder) / "altered.pdf"
                with pdf.open(source) as doc:
                    page = doc[0]
                    field = next(w for w in page.widgets() if w.field_name == "character_name")
                    field.field_value = "Test"
                    setattr(field, attr, change)
                    field.update()
                    doc.save(output)
                with pdf.open(output) as doc, self.assertRaisesRegex(ValueError, "character_name"):
                    check_fields(doc[0], PROFILES[source.name][0])
                with self.assertRaisesRegex(ValueError, "character_name"):
                    check_pdf_fonts(source, output)
