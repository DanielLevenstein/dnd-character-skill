"""Verify spell pagination, editable slot pools, and Classic page omission."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import pymupdf as pdf

from e2e_pdf_layouts import validate_form_index

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agents/skills/create-dnd-character-sheets/scripts"
sys.path.insert(0, str(SCRIPTS))

from normalize_classic_fields import TEMPLATE, normalize, register_widgets
from render_dynamic_spells import render


class DynamicSpellsTests(unittest.TestCase):
    def test_spell_pages_keep_full_text_and_independent_slot_pools(self):
        lines = [f"Spell rule paragraph {index}." for index in range(80)]
        data = {
            "character": "Test Wizard | 2024 fifth edition",
            "ability": "Intelligence",
            "save_dc": 15,
            "attack_bonus": "+7",
            "levels": [
                {"level": 0, "spells": [{"name": "Cantrip", "text": "A cantrip rule."}]},
                {"level": 1, "total": 4, "expended": 2, "spells": [{"name": "Long Spell", "text": "\n".join(lines)}]},
                {"level": 2, "total": 2, "expended": 1, "spells": [], "pact_slots": {"total": 2, "expended": 0}},
            ],
        }
        with TemporaryDirectory(prefix=".pdf-test-") as directory, pdf.open() as document:
            render(document, data)
            register_widgets(document)
            path = Path(directory) / "spells.pdf"
            document.save(path, garbage=2)
            with pdf.open(path) as saved:
                validate_form_index(saved)
                text = "\n".join(page.get_text() for page in saved)
                self.assertIn("Level 1 Spells (continued)", text)
                for line in lines:
                    self.assertEqual(text.count(line), 1)
                self.assertLess(text.index("Cantrips"), text.index("Level 1 Spells"))
                self.assertLess(text.index(lines[-1]), text.index("Level 2 Spells"))
                fields = {
                    widget.field_name: (widget.field_value, page.get_textbox(widget.rect))
                    for page in saved
                    for widget in page.widgets()
                }
                self.assertEqual(len(fields), 6)
                self.assertEqual(fields["Dynamic_Level1_SlotsTotal"], ("4", "4"))
                self.assertEqual(fields["Dynamic_Level1_SlotsExpended"], ("2", "2"))
                self.assertEqual(fields["Dynamic_Level2_PactSlotsExpended"], ("0", "0"))
                for page in saved:
                    for widget in page.widgets():
                        if widget.field_name == "Dynamic_Level1_SlotsExpended":
                            widget.field_value = "3"
                            widget.update()
                edited = saved.tobytes(garbage=2)
            with pdf.open(stream=edited) as changed:
                values = {w.field_name: w.field_value for page in changed for w in page.widgets()}
                self.assertEqual(values["Dynamic_Level1_SlotsExpended"], "3")
                self.assertEqual(values["Dynamic_Level1_SlotsTotal"], "4")
                self.assertEqual(values["Dynamic_Level2_PactSlotsExpended"], "0")

    def test_classic_optional_pages_leave_the_remaining_form_intact(self):
        for pages in ([0], [0, 1], [0, 2]):
            with self.subTest(pages=pages), pdf.open(TEMPLATE) as template, pdf.open(TEMPLATE) as filled:
                page = filled[0]
                field = next(w for w in page.widgets() if w.field_name == "character_name")
                field.field_value = "Test Classic"
                field.update()
                filled.select(pages)
                normalize(filled, template)
                with pdf.open(stream=filled.tobytes(garbage=2)) as saved:
                    self.assertFalse(saved.is_repaired)
                    self.assertEqual(len(saved), len(pages))
                    self.assertIn("Test Classic", saved[0].get_text())
                    validate_form_index(saved)
                    for index, original in enumerate(pages):
                        self.assertEqual(
                            {w.field_name for w in saved[index].widgets()},
                            {w.field_name for w in template[original].widgets()},
                        )
