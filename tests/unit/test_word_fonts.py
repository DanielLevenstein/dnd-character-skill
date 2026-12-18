"""Separate template typography checks from preservation during fixture population."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import word_warrior

sys.path.insert(0, str(word_warrior.TEMPLATES.parents[1] / "scripts"))
from check_word_fonts import ABILITIES, NOTES, W, check_word_fonts, word_profile

DOWNLOADS = Path(os.environ.get("DND_TEST_DOWNLOADS", word_warrior.ROOT / "dist/templates"))


class WordFonts(unittest.TestCase):
    def test_blank_notes(self):
        self.assertEqual(check_word_fonts(NOTES), {
            "heading": ("Calibri", 11), "body": ("Calibri", 10),
            "summary or equipment table": ("Calibri", 10), "spell table": ("Calibri", 8),
        })

    def test_blank_abilities(self):
        self.assertEqual(check_word_fonts(ABILITIES), {
            "heading": ("Cambria", 11), "body": ("Calibri", 10), "spell table": ("Calibri", 10),
        })

    def test_distributed_fonts(self):
        for template, kind in ((NOTES, "Notes"), (ABILITIES, "Abilities")):
            with self.subTest(document=kind):
                path = DOWNLOADS / f"Extended-Character-{kind}.docx"
                self.assertEqual(check_word_fonts(template, path), check_word_fonts(template))

    def test_exported_fonts(self):
        for include in (True, False):
            with TemporaryDirectory() as folder:
                paths = word_warrior.generate(Path(folder), include_unprepared=include)
                for template, path in zip((NOTES, ABILITIES), paths, strict=True):
                    with self.subTest(document=path.name):
                        self.assertEqual(check_word_fonts(template, path), check_word_fonts(template))

    def test_inconsistent_template_paragraph_mark_is_rejected(self):
        with TemporaryDirectory() as folder:
            changed = Path(folder) / NOTES.name
            with ZipFile(NOTES) as source, ZipFile(changed, "w") as target:
                for name in source.namelist():
                    data = source.read(name)
                    if name == "word/document.xml":
                        doc = ET.fromstring(data)
                        props = doc.find("./{*}body/{*}p/{*}pPr")
                        mark = props.find(W + "rPr")
                        if mark is None:
                            mark = ET.SubElement(props, W + "rPr")
                        fonts = mark.find(W + "rFonts")
                        if fonts is None:
                            fonts = ET.SubElement(mark, W + "rFonts")
                        fonts.attrib.pop(W + "asciiTheme", None)
                        fonts.set(W + "ascii", "Arial")
                        data = ET.tostring(doc)
                    target.writestr(name, data)
            with self.assertRaisesRegex(ValueError, "paragraph 1"):
                word_profile(changed, notes=True)

    def test_uniform_export_changes_are_detected(self):
        # A document can be internally consistent and still violate the source template.
        with TemporaryDirectory() as folder:
            notes, _ = word_warrior.generate(Path(folder))
            for old, new in ((b'Calibri', b'Arial'), (b'w:val="16"', b'w:val="18"')):
                with self.subTest(change=new):
                    altered = Path(folder) / "altered.docx"
                    with ZipFile(notes) as source, ZipFile(altered, "w") as target:
                        for name in source.namelist():
                            data = source.read(name)
                            if name in ("word/document.xml", "word/styles.xml"):
                                data = data.replace(old, new)
                            target.writestr(name, data)
                    with self.assertRaisesRegex(ValueError, "altered.docx: .*expected"):
                        check_word_fonts(NOTES, altered)
