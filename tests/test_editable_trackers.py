import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import e2e_fixture_v1 as fixture
from editable_trackers import COINS, HP, prepare, pdf
from fill_base_sheet import TEMPLATES, values_from_notes


class TrackerTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "original.pdf"
        self.output = Path(tmp.name) / "draft.pdf"

    def test_protected_tracker_destination(self):
        with self.assertRaisesRegex(ValueError, "originals are read-only"):
            prepare(self.source, self.output.parent / "uploads" / "draft.pdf", {})

    def check_edits(self, path, values):
        with pdf.open(path) as doc:
            for page in doc:
                for widget in page.widgets():
                    if widget.field_name in values:
                        self.assertEqual(widget.field_type, pdf.PDF_WIDGET_TYPE_TEXT)
                        self.assertFalse(widget.field_flags & 1)
                        self.assertEqual(widget.field_value, values[widget.field_name])
                        widget.field_value = str(100 + list(values).index(widget.field_name))
                        widget.update()
            data = doc.tobytes()
        with pdf.open(stream=data, filetype="pdf") as doc:
            actual = [(w.field_name, w.field_value) for p in doc for w in p.widgets()
                      if w.field_name in values]
            self.assertCountEqual(actual, [(key, str(100 + i)) for i, key in enumerate(values)])

    def test_bundled_creation(self):
        data = json.loads((TEMPLATES / "Character Notes Template.json").read_text())
        keys = ("hp", "temp_hp", "cp", "sp", "ep", "gp", "pp")
        numbers = (67, 0, 2, 8, 0, 136, 1)
        for key in keys:
            self.assertIsNone(data[key])
        data.update(zip(keys, numbers))
        values = dict(zip(HP + COINS, map(str, numbers)))
        for base in ("Classic", "Modern"):
            with self.subTest(base=base):
                path = self.source.parent / "output/character_sheets/drafts" / (base + "_1.pdf")
                data["layout"] = "Default " + base
                projected = values_from_notes(data, "")
                fixture.fill(base, {key: projected[key] for key in values}, path)
                self.check_edits(path, values)

    def test_custom_first_page_and_classic_second_page(self):
        with pdf.open() as doc:
            page = doc.new_page()
            page.insert_text((10, 18), "Original custom heading")
            page.insert_text((100, 45), "3")
            for name, rect, value in [("Maximum", (10, 30, 60, 55), "67"),
                                      ("Money", (10, 80, 200, 110), "145 GP 8 SP 2 CP")]:
                w = pdf.Widget()
                w.field_name, w.field_value = name, value
                w.field_type = pdf.PDF_WIDGET_TYPE_TEXT
                w.field_flags = 1
                w.rect = pdf.Rect(rect)
                page.add_widget(w)
            doc.save(self.source)
        original = self.source.read_bytes()
        plan = {"append_classic_backstory": True,
                "shared_coins": {"name": "Money", "original": "145 GP 8 SP 2 CP"},
                "fields": {"hit_points_max": {"name": "Maximum"},
                           "hit_points_temporary": {"rect": [90,30,140,55], "value": 3,
                                                    "background": [1,1,1]},
                           "coins_gp": {"rect": [10,80,60,110], "value": 145},
                           "coins_sp": {"rect": [70,80,120,110], "value": 8},
                           "coins_cp": {"rect": [130,80,180,110], "value": 2}}}
        self.output = self.source.parent / "output/character_sheets/drafts/Custom_1.pdf"
        self.output.parent.mkdir(parents=True)
        prepare(self.source, self.output, plan)
        stored = self.source.parent / "input/uploads" / self.source.name
        self.assertEqual(stored.read_bytes(), original)
        self.assertEqual(self.source.read_bytes(), original)
        with pdf.open(self.output) as doc:
            self.assertEqual(len(doc), 2)
            self.assertIn("Original custom heading", doc[0].get_text())
            self.assertIn("backstory", [w.field_name for w in doc[1].widgets()])
            self.assertNotIn("Money", [w.field_name for w in doc[0].widgets()])
            page = doc[0]
            box = next(w for w in page.widgets() if w.field_name == "hit_points_temporary")
            area = box.rect
            self.assertLess(min(page.get_pixmap(clip=area).samples), 200)
            # Hiding widgets must not reveal the former printed amount.
            self.assertEqual(min(page.get_pixmap(clip=area, annots=False).samples), 255)
            before = page.get_pixmap(clip=area).samples
            box.field_value = "0"
            box.update()
            page = doc.reload_page(page)
            self.assertNotEqual(before, page.get_pixmap(clip=area).samples)
        self.check_edits(self.output, {"Maximum":"67", "hit_points_temporary":"3",
                                      "coins_gp":"145", "coins_sp":"8", "coins_cp":"2"})
        with self.assertRaises(FileExistsError):
            prepare(self.source, self.output, plan)
        plan["shared_coins"]["original"] = "stale"
        with self.assertRaises(ValueError):
            prepare(self.source, self.output, plan)

    def test_reject_overlapping_boxes(self):
        self.source = self.source.parent / "output/character_sheets/drafts/base_1.pdf"
        self.output = self.source.with_name("draft_1.pdf")
        fixture.fill("Modern", {}, self.source)
        with self.assertRaises(ValueError):
            prepare(self.source, self.output, {"fields": {k: {"rect":[1,1,15,15], "value":0}
                                                          for k in HP}})
        self.assertFalse(self.output.exists())
