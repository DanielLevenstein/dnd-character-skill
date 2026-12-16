from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.dom import minidom
from zipfile import ZipFile

import e2e_fixture_v1 as fixture
from editable_trackers import prepare, pdf
from fill_base_sheet import TEMPLATES
from grants import review_grants
from word_runs import edit, WORD


class Workflows(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.drafts = self.root / "output/character_notes/drafts"
        self.drafts.mkdir(parents=True)

    def test_word_two_revisions(self):
        source = self.root / "Campaign.docx"
        source.write_bytes((TEMPLATES / "Character Notes Template v2.docx").read_bytes())
        first = self.drafts / "Notes_1.docx"
        second = self.drafts / "Notes_2.docx"
        edit(source, first, [dict(index=0, old="Character ", new="Robin "), dict(index=1, old="Name", new="Ash")])
        edit(first, second, [dict(index=1, old="Ash", new="Birch")])
        with ZipFile(source) as original:
            for path, expected in ((first, "Ash"), (second, "Birch")):
                with ZipFile(path) as saved:
                    self.assertEqual(saved.namelist(), original.namelist())
                    for part in original.namelist():
                        if part != "word/document.xml":
                            self.assertEqual(saved.read(part), original.read(part))
                    doc = minidom.parseString(saved.read("word/document.xml"))
                    nodes = doc.getElementsByTagNameNS(WORD, "t")
                    self.assertEqual([n.firstChild.data for n in nodes[:2]], ["Robin ", expected])
                    old = minidom.parseString(original.read("word/document.xml"))
                    for tag in ("pPr", "rPr", "tblPr", "sectPr"):
                        self.assertEqual([n.toxml() for n in doc.getElementsByTagNameNS(WORD, tag)],
                                         [n.toxml() for n in old.getElementsByTagNameNS(WORD, tag)])
        self.assertEqual(source.read_bytes(), (self.root / "input/uploads/Campaign.docx").read_bytes())

    def test_populated_custom_pdf(self):
        source = TEMPLATES.parent / "examples/Tamsin Ashreed Character Sheet - Fancy.pdf"
        output = self.drafts / "Tamsin_1.pdf"
        plan = {"fields": {"hit_points_max": {"name": "Text16", "value": 50},
                           "hit_points_temporary": {"name": "Text15", "value": 4}}}
        prepare(source, output, plan)
        def fields(doc):
            return {(page.number, w.field_name): w.field_value for page in doc for w in page.widgets()}
        with pdf.open(source) as doc:
            expected = fields(doc)
        expected.update({(0, "Text16"): "50", (0, "Text15"): "4"})
        with pdf.open(output) as doc:
            self.assertEqual(fields(doc), expected)
            for page in doc:
                for w in page.widgets():
                    if w.field_name in ("Text16", "Text15", "Text226", "Text267", "Text268", "Text269", "Text270"):
                        value = str(int(w.field_name[4:]) % 100)
                        w.field_value = value
                        w.update()
                        expected[page.number, w.field_name] = value
            data = doc.tobytes()
        with pdf.open(stream=data, filetype="pdf") as doc:
            self.assertEqual(fields(doc), expected)
            for p in doc:
                self.assertTrue(p.get_pixmap().width)

    def test_grant_review(self):
        base = dict(id="feat", edition=2024, source="Campaign", evidence="DM ruling", confirmed=True,
                    active=True, included=False, stacking_basis="DM confirmed both", third_party=True, permission=True)
        for override in (dict(edition=2014), dict(permission=False), dict(evidence="snippet"),
                         dict(confirmed=False), dict(stacking_basis=None), dict(active=None)):
            entries, questions = review_grants(2024, [{**base, **override}])
            self.assertFalse(entries)
            self.assertIn("feat", questions)
        self.assertEqual(review_grants(2024, [base, dict(base, id="item", included=True),
                                              dict(base, id="temporary", active=False)]), ([base], {}))
        with self.assertRaises(ValueError):
            review_grants(2024, [base, base])

    def test_fresh_creation(self):
        from calculate_character_data import calculate
        from fill_base_sheet import field_template, load_notes, base_for
        from revise_character_notes import save_notes_draft
        import json
        blank = json.loads((TEMPLATES / "Character Notes Template.json").read_text())
        selections, note = load_notes(fixture.FIXTURES / "fighting-fred.md")
        data = {**blank, **selections}
        name = "Rowan"
        data = calculate(dict(data, name=name))
        path = self.drafts / "Rowan_1.md"
        save_notes_draft(path, note.replace("Fighting Fred", name), data)
        data, note = load_notes(path)
        fields = field_template(data, note)["fields"]
        output = self.drafts / "Rowan_1.pdf"
        fixture.fill(base_for(data), {k:v for k,v in fields.items() if v is not None}, output)
        fixture.validate_pdf(output, data, note)
        with pdf.open(output) as doc:
            self.assertIn(name, doc[0].get_text())
            self.assertTrue(any(w.field_name == "character_name" and not w.field_flags & 1 for w in doc[0].widgets()))
        self.assertFalse((self.root / "output/character_sheets/Rowan.pdf").exists())
