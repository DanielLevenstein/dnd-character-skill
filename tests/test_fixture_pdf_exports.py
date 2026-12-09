"""Regression coverage for saved fixture PDFs without a model server."""

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import e2e_fixture_v1 as v1


class FixturePDFExports(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def render(self, slug):
        data, note = v1.load_notes(v1.FIXTURES / f"{slug}.md")
        fields = v1.field_template(data, note)["fields"]
        return v1.render_pdf(data, note, {k: v for k, v in fields.items() if v is not None}, self.root), data, note

    def test_barbra_spell_starts_on_a_new_page_and_stays_together(self):
        path, data, note = self.render("barbra-bard")
        v1.validate_pdf(path, data, note)
        with v1.pdf.open(path) as document:
            start = "Phantasmal Force\n"
            tail = "if the phantasm represents a dangerous creature"
            pages = [page for page in document if tail in page.get_text()]
            self.assertEqual(len(pages), 1)
            page = pages[0]
            # The name has its own bold field, over the top line of its own description field.
            names = [w for w in page.widgets() if w.field_value == start.strip()]
            self.assertEqual(len(names), 1)
            self.assertIn("/HeBo", document.xref_get_key(names[0].xref, "DA")[1])
            spell_fields = [w for w in page.widgets() if w.field_name == names[0].field_name + "_text"
                            or (w.field_name == names[0].field_name.rsplit("_spell_", 1)[0]
                                and names[0].field_name.endswith("_spell_1"))]
            self.assertEqual(len(spell_fields), 1)
            widget = spell_fields[0]
            self.assertIn(tail, v1.shown_text(page, widget))
            self.assertTrue(v1.displays_bold_spell(page, widget, start.strip()))
            previous = document[page.number - 1]
            self.assertIn("Tasha's Hideous Laughter", previous.get_text())
            self.assertNotIn(start, previous.get_text())
            page.delete_widget(widget)
            page.delete_widget(next(w for w in page.widgets() if w.field_value == start.strip()))
            clipped = self.root / "missing-paragraph.pdf"
            document.save(clipped)
        with self.assertRaisesRegex(ValueError, "Phantasmal Force"):
            v1.validate_pdf(clipped, data, note)

    def test_wired_background_has_clearance_and_spell_names_are_bold(self):
        path, _, _ = self.render("wired-wizard")
        with v1.pdf.open(path) as document:
            page = document[2]
            background = next(w for w in page.widgets() if str(w.field_value).startswith("Observatory apprentice"))
            self.assertGreaterEqual(background.rect.height, 2 * background.text_fontsize * 1.22)
            self.assertEqual(background.field_value, page.get_textbox(background.rect))
            for page_number in (1, 3):
                self.assertTrue(any(
                    span["text"].strip() == "Fire Bolt" and span["flags"] & v1.pdf.TEXT_FONT_BOLD
                    for block in document[page_number].get_text("dict")["blocks"]
                    for line in block.get("lines", ())
                    for span in line["spans"]
                ), f"Page {page_number + 1} has no bold Fire Bolt spell name")

    def test_dynamic_borrows_fancy_character_abilities_boxes(self):
        path, data, note = self.render("ivo-grimsby")
        v1.validate_pdf(path, data, note)
        with v1.pdf.open(path) as document:
            page = next(page for page in document if "Character Abilities" in page.get_text())
            headings = {w.field_value for w in page.widgets()}
            for heading in ("RACIAL ABILITIES", "BACKGROUND", "CLASS ABILITIES", "FEATS & MAGIC ITEMS"):
                self.assertIn(heading, headings)
            text = page.get_text()
            self.assertIn("Resourceful", text)
            self.assertIn("Pact Magic", text)
            self.assertIn("Stage-act forger", text)
            self.assertIn("Crafter (Human)", text)

    def test_sources_print_on_every_appendix_layout(self):
        for slug, expected in (("granite-guard", "Savage Attacker and Tough"),
                               ("wired-wizard", "Creative Commons Attribution"),
                               ("ivo-grimsby", "Archfey Patron")):
            path, _, _ = self.render(slug)
            with v1.pdf.open(path) as document:
                self.assertIn(expected, " ".join(document[-1].get_text().split()), slug)

    def test_checkbox_appearances_follow_printed_shapes(self):
        for base, fields in (
            ("Modern", {
                "shield_equipped": ("u", True),
                "death_save_success_1": ("u", True),
                "armor_training_light": ("u", True),
                "spell_slots_1_expended_1": ("u", False),
                "spell_01_material": ("u", True),
                "attuned_item_1_active": ("u", False),
                "strength_save_proficient": ("l", True),
            }),
            ("Classic", {"death_save_success_1": ("l", True), "strength_save_proficient": ("l", True)}),
        ):
            path = self.root / f"{base}.pdf"
            v1.fill(base, {name: value for name, (_, value) in fields.items()}, path)
            with v1.pdf.open(path) as document:
                pages = list(document)
                widgets = {widget.field_name: widget for page in pages for widget in page.widgets()}
                for name, (caption, selected) in fields.items():
                    with self.subTest(base=base, field=name):
                        widget = widgets[name]
                        on_state = widget.on_state()
                        state = on_state if selected else "Off"
                        self.assertEqual(widget.field_value, state)
                        self.assertEqual(document.xref_get_key(widget.xref, "V"), ("name", f"/{state}"))
                        self.assertEqual(document.xref_get_key(widget.xref, "AS"), ("name", f"/{state}"))
                        self.assertEqual(document.xref_get_key(widget.xref, "MK/CA"), ("string", caption))
                        _, on_ref = document.xref_get_key(widget.xref, f"AP/N/{on_state}")
                        _, off_ref = document.xref_get_key(widget.xref, "AP/N/Off")
                        self.assertTrue(document.xref_stream(int(on_ref.split()[0])))
                        self.assertEqual(document.xref_stream(int(off_ref.split()[0])), b"")

    def test_v1_preserves_failed_candidate_and_keeps_normal_numbering(self):
        output = self.root / "v1"
        output.mkdir()
        fixture = v1.FIXTURES / "fighting-fred.md"
        args = SimpleNamespace(ollama_url="", model="", timeout=0, num_ctx=0)
        with patch.object(v1, "run_ollama", return_value={}):
            with TemporaryDirectory(dir=output) as workspace:
                with patch.object(v1, "assert_populated_fields", side_effect=ValueError("bad field")):
                    with self.assertRaisesRegex(ValueError, "bad field"):
                        v1.run_fixture(args, fixture, Path(workspace), self.root / "test.log", output=output)
            with TemporaryDirectory(dir=output) as workspace:
                valid = v1.run_fixture(args, fixture, Path(workspace), self.root / "test.log", output=output)
        self.assertEqual([valid], list(output.glob("*.pdf")))
        with v1.pdf.open(output / "failed" / valid.name) as document:
            self.assertTrue(any(w.field_name == "character_name" for w in document[0].widgets()))

    def test_wizard_lists_prepared_spells_before_unprepared(self):
        data, note = v1.load_notes(v1.FIXTURES / "wired-wizard.md")
        fields = v1.field_template(data, note)["fields"]
        rows = sorted((key, value) for key, value in fields.items()
                      if key.startswith("spell_") and key.endswith("_name") and value)
        names = [value for _, value in rows]
        notes = [fields.get(key[:-len("name")] + "notes") or "" for key, _ in rows]
        unprepared = [i for i, note_text in enumerate(notes) if note_text.startswith("Not prepared")]
        prepared = [i for i, name in enumerate(names) if name in data["prepared"]]
        self.assertTrue(unprepared and prepared)
        self.assertLess(max(prepared), min(unprepared))
