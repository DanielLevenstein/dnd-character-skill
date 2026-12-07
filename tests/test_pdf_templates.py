"""Deterministic smoke tests for the bundled PDF layouts."""

from pathlib import Path
import re
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import pymupdf as pdf

from e2e_pdf_layouts import validate_form_index

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / ".agents/skills/create-dnd-character-sheets/assets/templates"
FANCY = "Character Template Fancy.v3.pdf"
STATIC_APPENDICES = {
    "Extended": ("Appendix Template Extended.pdf", "CHARACTER ABILITIES"),
    "Fancy Extended": ("Appendix Template Fancy Extended.pdf", "Character Abilities"),
}
BASE_FIELDS = {
    "2014": {
        (0, "character_name"): "Test Adventurer",
        (0, "attack_1_name"): "Greatsword",
        (0, "attack_1_damage"): "1d4+3 piercing",
        (0, "strength_save"): "-1",
        (0, "acrobatics_modifier"): "+5",
        (0, "hit_dice_total"): "2d8",
        (0, "bonds"): "Her nieces and nephews, and the party she fusses over like family.",
        (0, "flaws"): "Snaps when a combat plan ignores its own assumptions.",
        (0, "strength_save_proficient"): True,
        (1, "backstory"): "The watch ended at dawn.",
        (2, "spellcasting_ability"): "Wisdom",
        (2, "spell_level_0_01_name"): "Minor Illusion",
        (2, "spell_level_1_02_name"): "Dissonant Whispers",
        (2, "spell_level_1_02_prepared"): True,
    },
    "2024": {
        (0, "character_name"): "Test Adventurer",
        (0, "attack_1_name"): "Greatsword",
        (0, "strength_save_proficient"): True,
        (1, "backstory"): "The watch ended at dawn.",
        (1, "spellcasting_ability"): "Wisdom",
    },
}
FANCY_FIELDS = {
    (0, "Appendix_RacialAbilities"): "Darkvision",
    (1, "Appendix_DetailedSpells_Left"): "Light",
    (2, "Appendix_SpellContinuation_Right"): "Aid",
    (3, "Appendix_FullBackstory"): "The watch ended at dawn.",
}


class PdfTemplatesTest(unittest.TestCase):
    def widget(self, page, name):
        matches = [widget for widget in page.widgets() if widget.field_name == name]
        self.assertEqual(len(matches), 1, f"Page {page.number + 1}, field {name}")
        return matches[0]

    def fill(self, document, fields):
        for (index, name), value in fields.items():
            page = document[index]
            widget = self.widget(page, name)
            self.assertFalse(widget.field_flags & pdf.PDF_FIELD_IS_READ_ONLY, name)
            if value is True:
                value = widget.on_state()
                self.assertTrue(value, name)
            widget.field_value = value
            widget.update()

    def check_saved(self, document, fields):
        with pdf.open(stream=document.tobytes(), filetype="pdf") as saved:
            self.assertFalse(saved.is_repaired)
            validate_form_index(saved)
            for page in saved:
                self.assertTrue(page.get_pixmap().samples)
            for (index, name), value in fields.items():
                page = saved[index]
                widget = self.widget(page, name)
                self.assertFalse(widget.field_flags & pdf.PDF_FIELD_IS_READ_ONLY, name)
                self.assertEqual(widget.field_value, widget.on_state() if value is True else value, name)
                if isinstance(value, str):
                    self.assertIn(value, " ".join(page.get_textbox(widget.rect).split()), name)
                else:
                    checked = page.get_pixmap(clip=widget.rect).samples
                    widget.field_value = "Off"
                    widget.update()
                    page = saved.reload_page(page)
                    self.assertNotEqual(checked, page.get_pixmap(clip=widget.rect).samples, name)

    def test_base_template_form_indexes_match_page_widgets(self):
        for year in BASE_FIELDS:
            path = TEMPLATES / f"dnd-5e-{year}-character-sheet-fillable.pdf"
            with self.subTest(path=path), pdf.open(path) as document:
                validate_form_index(document)

    def test_classic_widget_font_sizes(self):
        limits = {
            "strength_save": 7, "acrobatics_modifier": 7, "hit_dice_total": 7,
            "attack_1_damage": 8, "bonds": 9, "flaws": 9,
        }
        with pdf.open(TEMPLATES / "dnd-5e-2014-character-sheet-fillable.pdf") as base:
            page = base[0]
            for name, limit in limits.items():
                with self.subTest(field=name):
                    size = self.widget(page, name).text_fontsize
                    self.assertGreater(size, 0)
                    self.assertLessEqual(size, limit)
            self.assertEqual(self.widget(base[1], "backstory").text_fontsize, 10)
            self.assertEqual(self.widget(base[2], "spell_level_0_01_name").text_fontsize, 8)
            self.assertEqual(self.widget(base[2], "spell_level_1_02_name").text_fontsize, 7)

    def test_classic_export_restores_field_bounds_and_borders(self):
        names = ("class_and_level", "background", "player_name", "character_name", "species", "alignment", "experience_points")
        with TemporaryDirectory(prefix=".pdf-test-") as directory, pdf.open(TEMPLATES / "dnd-5e-2014-character-sheet-fillable.pdf") as base:
            source = Path(directory) / "filled.pdf"
            target = Path(directory) / "normalized.pdf"
            self.fill(base, {(0, "class_and_level"): "Bard 2", (0, "acrobatics_modifier"): "+5", (0, "passive_perception"): "13"})
            page = base[0]
            for name in ("acrobatics_modifier", "passive_perception"):
                widget = self.widget(page, name)
                widget.text_fontsize = 12
                widget.border_width = 1
                widget.update()
            # A broken merge can retain populated page widgets with an empty form index.
            kind, form = base.xref_get_key(base.pdf_catalog(), "AcroForm")
            self.assertEqual(kind, "xref")
            base.xref_set_key(int(form.split()[0]), "Fields", "[]")
            base.save(source)
            with pdf.open(source) as detached:
                with self.assertRaisesRegex(AssertionError, "missing from the form index"):
                    validate_form_index(detached)
            run([sys.executable, str(TEMPLATES.parents[1] / "scripts/normalize_classic_fields.py"),
                 str(source), str(target)], check=True)
            with pdf.open(target) as saved:
                validate_form_index(saved)
                page = saved[0]
                _, index = saved.xref_get_key(saved.pdf_catalog(), "AcroForm/Fields")
                indexed = {int(xref) for xref in re.findall(r"(\d+) 0 R", index)}
                self.assertTrue(indexed)
                for name in ("character_name", "acrobatics_modifier", "passive_perception"):
                    self.assertIn(self.widget(page, name).xref, indexed)
                for name in names:
                    widget = self.widget(page, name)
                    self.assertEqual(saved.xref_get_key(widget.xref, "BS/W"), ("int", "0"))
                for name, size, value in (("acrobatics_modifier", 7, "+5"), ("passive_perception", 9, "13")):
                    widget = self.widget(page, name)
                    self.assertEqual(widget.text_fontsize, size)
                    self.assertEqual(page.get_textbox(widget.rect).strip(), value)

    def test_base_field_names_are_logical_and_unique(self):
        for year in BASE_FIELDS:
            with self.subTest(year=year), pdf.open(TEMPLATES / f"dnd-5e-{year}-character-sheet-fillable.pdf") as base:
                names = [widget.field_name for page in base for widget in page.widgets()]
                self.assertEqual(len(names), len(set(names)))
                self.assertTrue(all(re.fullmatch(r"[a-z][a-z0-9_]*", name) for name in names))
                self.assertIn("character_name", names)
                self.assertIn("armor_class", names)
                validate_form_index(base)

    def test_default_bases(self):
        for year, fields in BASE_FIELDS.items():
            with self.subTest(year=year), pdf.open(TEMPLATES / f"dnd-5e-{year}-character-sheet-fillable.pdf") as base:
                self.fill(base, fields)
                self.check_saved(base, fields)

    def test_release_downloads(self):
        with TemporaryDirectory(prefix=".pdf-test-") as directory:
            run(
                [sys.executable, str(ROOT / "release_skill.py"), "--dist-dir", directory],
                check=True,
            )
            with ZipFile(Path(directory) / "create-dnd-character-sheets.zip") as archive:
                self.assertIsNone(archive.testzip())
                self.assertIn("create-dnd-character-sheets/SKILL.md", archive.namelist())
            templates = Path(directory) / "templates"
            copies = {
                "Classic-Fillable.pdf": "dnd-5e-2014-character-sheet-fillable.pdf",
                "Modern-Fillable.pdf": "dnd-5e-2024-character-sheet-fillable.pdf",
                "Character-Notes-Template.docx": "Character Notes Template.docx",
            }
            fancy = "Fancy-Fillable.pdf"
            self.assertEqual({path.name for path in templates.iterdir()}, {*copies, fancy})
            for filename, source in copies.items():
                self.assertEqual((templates / filename).read_bytes(), (TEMPLATES / source).read_bytes())

            base_fields = BASE_FIELDS["2024"]
            base_pages = max(index for index, _ in base_fields) + 1
            fields = {
                **base_fields,
                **{(base_pages + index, name): value for (index, name), value in FANCY_FIELDS.items()},
            }
            with pdf.open(templates / fancy) as document:
                self.assertFalse(document.is_repaired)
                self.assertEqual(len(document), base_pages + 4)
                self.fill(document, fields)
                self.check_saved(document, fields)

    def test_static_appendix_references(self):
        for layout, (filename, heading) in STATIC_APPENDICES.items():
            for year, fields in BASE_FIELDS.items():
                with self.subTest(layout=layout, year=year):
                    with pdf.open(TEMPLATES / filename) as appendix, pdf.open(
                        TEMPLATES / f"dnd-5e-{year}-character-sheet-fillable.pdf"
                    ) as document:
                        self.assertFalse(appendix.is_repaired)
                        self.assertIn(heading, appendix[0].get_text())
                        self.fill(document, fields)
                        base_pages = len(document)
                        document.insert_pdf(appendix, from_page=0, to_page=0)
                        self.assertEqual(len(document), base_pages + 1)
                        self.assertIn(heading, document[base_pages].get_text())
                        self.assertFalse(list(document[base_pages].widgets()))
                        self.check_saved(document, fields)

    def test_packaged_templates_match_source(self):
        filenames = [FANCY, *(filename for filename, _ in STATIC_APPENDICES.values())]
        filenames.extend(f"dnd-5e-{year}-character-sheet-fillable.pdf" for year in BASE_FIELDS)
        with ZipFile(ROOT / "dist/create-dnd-character-sheets.zip") as archive:
            for filename in filenames:
                with self.subTest(filename=filename):
                    self.assertEqual(
                        archive.read(f"create-dnd-character-sheets/assets/templates/{filename}"),
                        (TEMPLATES / filename).read_bytes(),
                    )


if __name__ == "__main__":
    unittest.main()
