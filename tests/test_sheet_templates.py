import json
import shutil
import sys
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pymupdf as pdf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".agents/skills/create-dnd-character-sheets/scripts"))

from file_safety import digest, store_upload
from fill_base_sheet import fill, load_notes, template_path, values_from_notes
import sheet_templates

FIXTURES = Path(__file__).resolve().parent / "fixtures/character_notes/v1"


class TemplateIntakeTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "campaign"
        self.root.mkdir()
        self.incoming = Path(tmp.name) / "incoming"
        self.incoming.mkdir()

    def store(self, path):
        return store_upload(path, self.root)

    def intake(self, path):
        return sheet_templates.intake(self.store(path), self.root)

    def custom_pdf(self, name="Dragon Sheet.pdf"):
        path = self.incoming / name
        with pdf.open() as doc:
            page = doc.new_page()
            page.insert_text((40, 40), "Hand-made dragon sheet")
            for i, (field, value) in enumerate((("Hero", "Gaston"), ("Scales", "Green"), ("Gold", "136"))):
                widget = pdf.Widget()
                widget.field_name, widget.field_type = field, pdf.PDF_WIDGET_TYPE_TEXT
                widget.rect = pdf.Rect(40, 60 + 30 * i, 200, 80 + 30 * i)
                widget.field_value = value
                page.add_widget(widget)
            box = pdf.Widget()
            box.field_name, box.field_type = "Hoard", pdf.PDF_WIDGET_TYPE_CHECKBOX
            box.rect = pdf.Rect(40, 160, 52, 172)
            box.field_value = True
            page.add_widget(box)
            doc.save(path)
        return path

    def test_custom_pdf_becomes_blank_template_once(self):
        source = self.custom_pdf()
        original = source.read_bytes()
        result = self.intake(source)
        self.assertEqual((result["kind"], result["layout"], result["status"]), ("fillable_pdf", "Custom", "ready"))
        template = self.root / result["template"]
        self.assertTrue(template.is_relative_to(self.root / "output/templates"))
        self.assertEqual(template.name, "Dragon Sheet Template_1.pdf")
        with pdf.open(template) as doc:
            values = {w.field_name: w.field_value for page in doc for w in page.widgets()}
            self.assertIn("Hand-made dragon sheet", doc[0].get_text())
        self.assertEqual(values, {"Hero": "", "Scales": "", "Gold": "", "Hoard": "Off"})
        record = json.loads((self.root / result["record"]).read_text())
        self.assertEqual(record["source_sha256"], digest(source))
        self.assertEqual([f["name"] for f in record["fields"]], ["Hero", "Scales", "Gold", "Hoard"])
        # Originals stay untouched, in the upload folder and where the player had them.
        self.assertEqual(source.read_bytes(), original)
        self.assertEqual((self.root / result["source"]).read_bytes(), original)
        # Seen again: reuse, never a second template.
        again = self.intake(source)
        self.assertEqual((again["status"], again["template"]), ("reused", result["template"]))
        self.assertEqual(sorted(p.name for p in template.parent.iterdir()),
                         ["Dragon Sheet Template_1.pdf", "Dragon Sheet Template_1.template.json"])

    def test_bundled_sheets_are_recognised(self):
        for base, layout in (("Classic", "Default Classic"), ("Modern", "Default Modern"),
                             ("Christmas", "Default Christmas")):
            with self.subTest(base=base):
                copy = self.incoming / f"my {base} sheet.pdf"
                shutil.copyfile(template_path(base), copy)
                result = self.intake(copy)
                self.assertEqual((result["layout"], result["template"]), (layout, None))

    def test_images_and_scans_fall_back_to_modern(self):
        photo = self.incoming / "sheet photo.png"
        pdf.Pixmap(pdf.csRGB, pdf.IRect(0, 0, 20, 20), False).save(photo)
        scan = self.incoming / "scan.pdf"
        with pdf.open() as doc:
            doc.new_page().insert_image(pdf.Rect(0, 0, 200, 200), filename=photo)
            doc.save(scan)
        for path, kind in ((photo, "image"), (scan, "scanned_pdf")):
            with self.subTest(kind=kind):
                result = self.intake(path)
                self.assertEqual((result["kind"], result["status"], result["layout"], result["template"]),
                                 (kind, "no_template", "Default Modern", None))
                self.assertNotIn("Classic", result["layout"])
        self.assertFalse((self.root / "output/templates").exists())

    def test_flat_pdf_and_word_get_templates_to_finish(self):
        flat = self.incoming / "printed.pdf"
        with pdf.open() as doc:
            doc.new_page().insert_text((40, 40), "Name: Scribbles Scout")
            doc.save(flat)
        word = self.incoming / "notes.docx"
        with zipfile.ZipFile(word, "w") as archive:
            archive.writestr("[Content_Types].xml", "<Types/>")
            archive.writestr("word/document.xml", "<w:document/>")
        expected = {flat: ("flat_pdf", "needs_fields", "printed Template_1.pdf"),
                    word: ("word", "needs_blanking", "notes Template_1.docx")}
        for path, (kind, status, name) in expected.items():
            with self.subTest(kind=kind):
                result = self.intake(path)
                self.assertEqual((result["kind"], result["status"], result["layout"]), (kind, status, "Custom"))
                self.assertEqual(Path(result["template"]).name, name)
                self.assertEqual((self.root / result["template"]).read_bytes(), path.read_bytes())

    def test_upload_must_be_stored_first(self):
        with self.assertRaisesRegex(ValueError, "Store the upload first"):
            sheet_templates.intake(self.custom_pdf(), self.root)


def darkness(page, rect):
    """Mean darkness (0 white .. 1 black) of the middle of a rect on the rendered page."""
    inner = pdf.Rect(rect.x0 + rect.width * 0.35, rect.y0 + rect.height * 0.35,
                     rect.x1 - rect.width * 0.35, rect.y1 - rect.height * 0.35)
    pix = page.get_pixmap(clip=inner, dpi=288, colorspace=pdf.csGRAY)
    return 1 - sum(pix.samples) / (255 * len(pix.samples))


class CustomTemplateFillTests(unittest.TestCase):
    """Daniel, 2026-12-16: the filled-checkbox rule also applies to custom templates."""

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "campaign"
        self.root.mkdir()
        upload = Path(tmp.name) / "Dragon Sheet.pdf"
        with pdf.open() as doc:
            page = doc.new_page()
            page.draw_circle((46, 66), 5, color=(0, 0, 0), width=0.8)   # printed circle
            page.draw_rect(pdf.Rect(40, 90, 52, 102), color=(0, 0, 0), width=0.8)  # printed square
            for name, rect, border in (("Proficient", pdf.Rect(41, 61, 51, 71), 0),
                                       ("Inspiration", pdf.Rect(40, 90, 52, 102), 0),
                                       ("Bordered", pdf.Rect(40, 120, 52, 132), 1)):
                box = pdf.Widget()
                box.field_name, box.field_type, box.rect = name, pdf.PDF_WIDGET_TYPE_CHECKBOX, rect
                box.border_width = border
                box.border_color = (0, 0, 0) if border else None
                box.field_value = True
                page.add_widget(box)
            spell = pdf.Widget()
            spell.field_name, spell.field_type = "Spell 1", pdf.PDF_WIDGET_TYPE_TEXT
            spell.rect = pdf.Rect(80, 220, 250, 234)
            page.add_widget(spell)
            text = pdf.Widget()
            text.field_name, text.field_type = "Features", pdf.PDF_WIDGET_TYPE_TEXT
            text.rect = pdf.Rect(80, 60, 400, 200)
            text.field_flags = pdf.PDF_TX_FIELD_IS_MULTILINE
            page.add_widget(text)
            doc.save(upload)
        result = sheet_templates.intake(store_upload(upload, self.root), self.root)
        self.template = self.root / result["template"]

    def fill(self, values, name="Dragon Character Sheet - Custom_1.pdf", bold=()):
        output = self.root / "output/character_sheets/drafts" / name
        sheet_templates.fill_template(self.template, values, output, bold=bold)
        return output

    def test_ticked_boxes_are_filled_in_their_printed_shape(self):
        output = self.fill({"Proficient": True, "Inspiration": True, "Bordered": True})
        with pdf.open(output) as doc:
            page = doc[0]
            widgets = {w.field_name: w for w in page.widgets()}
            for name, caption in (("Proficient", "l"), ("Inspiration", "n"), ("Bordered", "n")):
                with self.subTest(field=name):
                    widget = widgets[name]
                    self.assertEqual(widget.field_value, widget.on_state())
                    self.assertEqual(doc.xref_get_key(widget.xref, "MK/CA"), ("string", caption))
                    # Filled in completely: the middle of the box is solid, not a thin check glyph.
                    self.assertGreater(darkness(page, widget.rect), 0.9)

    def test_unticked_boxes_keep_the_templates_own_look(self):
        output = self.fill({"Proficient": False, "Inspiration": False, "Bordered": False})
        with pdf.open(output) as doc:
            page = doc[0]
            widgets = {w.field_name: w for w in page.widgets()}
            for name in ("Proficient", "Inspiration", "Bordered"):
                with self.subTest(field=name):
                    self.assertEqual(widgets[name].field_value, "Off")
                    self.assertLess(darkness(page, widgets[name].rect), 0.1)
            # The widget-drawn border still shows when the box is empty.
            edge = widgets["Bordered"].rect
            pix = page.get_pixmap(clip=pdf.Rect(edge.x0, edge.y0 + 4, edge.x0 + 1, edge.y1 - 4), dpi=288,
                                  colorspace=pdf.csGRAY)
            self.assertLess(min(pix.samples), 128)

    def test_text_follows_the_sheet_style_rules(self):
        output = self.fill({"Features": "Hex Warrior: Use Charisma for attacks. Love Bites (level 8, handwritten): "
                                         "bite twice."})
        with pdf.open(output) as doc:
            value = next(w.field_value for w in doc[0].widgets() if w.field_name == "Features")
        self.assertEqual(value.splitlines(), ["Hex Warrior: Use Charisma for attacks.", "Love Bites: bite twice."])

    def test_spell_names_print_bold(self):
        output = self.fill({"Spell 1": "Hex"}, bold=("Spell 1",))
        with pdf.open(output) as doc:
            widget = next(w for w in doc[0].widgets() if w.field_name == "Spell 1")
            self.assertEqual(widget.field_value, "Hex")
            self.assertIn("/HeBo", doc.xref_get_key(widget.xref, "DA")[1])
            fonts = {span["font"] for block in doc[0].get_text("dict", clip=widget.rect)["blocks"]
                     for line in block.get("lines", ()) for span in line["spans"]}
            self.assertTrue(any("Bold" in font for font in fonts), fonts)

    def test_unknown_fields_and_existing_outputs_are_refused(self):
        with self.assertRaisesRegex(ValueError, "Unknown template fields: Hoard"):
            self.fill({"Hoard": True})
        self.fill({"Proficient": True})
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.fill({"Proficient": True})


class ChristmasLayoutTests(unittest.TestCase):
    def render(self, fixture, tmp):
        work = Path(tmp) / "work"
        (work / ".json").mkdir(parents=True)
        shutil.copyfile(FIXTURES / f"{fixture}.md", work / f"{fixture}.md")
        data = json.loads((FIXTURES / f".json/{fixture}.json").read_text())
        data["layout"] = "Default Christmas"
        (work / f".json/{fixture}.json").write_text(json.dumps(data))
        data, note = load_notes(work / f"{fixture}.md")
        values = values_from_notes(data, note)
        output = Path(tmp) / "output/character_sheets/drafts" / f"{fixture}_1.pdf"
        fill("Christmas", values, output, casting=bool(data.get("casting")))
        with pdf.open(output) as doc:
            return len(doc), {w.field_name: w.field_value for page in doc for w in page.widgets()}

    def test_gaston_keeps_every_record(self):
        with TemporaryDirectory() as tmp:
            pages, fields = self.render("gaston", tmp)
        self.assertEqual(pages, 3)
        self.assertEqual((fields["character_name"], fields["class_and_level"], fields["subclass"]),
                         ("Gaston", "Warlock 8", "Hexblade Patron"))
        self.assertEqual((fields["hit_points_max"], fields["hit_points_current"], fields["coins_gp"]),
                         ("67", "47", "136"))
        spells = {v for k, v in fields.items() if k.startswith("spell_level_") and k.endswith("_name") and v}
        # Spells whose text is still pending stay on the sheet.
        self.assertTrue({"Hunger of Hadar", "Staggering Smite", "Hex"} <= spells)
        self.assertNotIn("Blight", spells)
        self.assertIn("Psyonic whips", fields["backstory"])
        self.assertIn("Love Bites", fields["features_and_traits"])
        self.assertEqual(fields["wisdom_save_proficient"], "Yes")

    def test_ticked_boxes_are_filled_in(self):
        """Daniel, 2026-12-16: Christmas gets the filled-checkbox rule too, square Heroic Inspiration included."""
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / "output/character_sheets/drafts/Christmas_1.pdf"
            fill("Christmas", {"heroic_inspiration": True, "strength_save_proficient": True,
                               "death_save_success_1": True, "acrobatics_expertise": False}, output)
            with pdf.open(output) as doc:
                page = doc[0]
                widgets = {w.field_name: w for w in page.widgets()}
                for name, caption, dark in (("heroic_inspiration", "n", True), ("strength_save_proficient", "l", True),
                                            ("death_save_success_1", "l", True), ("acrobatics_expertise", "l", False)):
                    with self.subTest(field=name):
                        widget = widgets[name]
                        self.assertEqual(doc.xref_get_key(widget.xref, "MK/CA"), ("string", caption))
                        if dark:
                            self.assertGreater(darkness(page, widget.rect), 0.9)
                        else:
                            self.assertLess(darkness(page, widget.rect), 0.1)

    def test_non_caster_drops_spell_page(self):
        with TemporaryDirectory() as tmp:
            pages, fields = self.render("fighting-fred", tmp)
        self.assertEqual(pages, 2)
        self.assertTrue(fields["character_name"])


if __name__ == "__main__":
    unittest.main()
