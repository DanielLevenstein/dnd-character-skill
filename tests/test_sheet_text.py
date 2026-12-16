"""The model's internal notes never reach the final sheet (Daniel, 2026-12-16).

Gaston's fixtures deliberately keep notes such as "(level 8, handwritten)" and "kept as recorded"
in the record. These tests render them unchanged and check that the sheet text has none of it,
while the entries the notes were about are still there."""

import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/create-dnd-character-sheets/scripts"))

from fill_base_sheet import base_for, fill, load_notes, values_from_notes  # noqa: E402
from sheet_text import (check_model_notes, check_sheet, clean_sheet_text, clean_values,  # noqa: E402
                        find_internal_notes, main, model_notes)

FIXTURES = ROOT / "tests/fixtures/character_notes/v1"
GASTON_8 = FIXTURES / "gaston.md"
GASTON_9 = ROOT / "tests/fixtures/existing_sheets/gaston-level-9-expected.md"
TEMPLATES = ROOT / ".agents/skills/create-dnd-character-sheets/assets/templates"
GASTON_MODEL_NOTES = [
    {"about": "Love Bites", "note": "Added by hand at level 8; source, permission and mechanics unconfirmed."},
    {"about": "Psyonic whips", "note": "Written under Languages; source unknown to the player, kept as written."},
    {"about": "Hunger of Hadar", "note": "A pencil correction near the damage line is partly rubbed out."},
]


def render(notes, tmp, layout=None):
    notes = Path(notes)
    data, note = load_notes(notes)
    if layout:
        data["layout"] = layout
    out = Path(tmp) / "output/character_sheets/drafts" / f"{notes.stem}-{data['layout']}_1.pdf"
    fill(base_for(data), values_from_notes(data, note), out, casting=bool(data.get("casting")))
    with pdf.open(out) as doc:
        values = {w.field_name: w.field_value for page in doc for w in page.widgets()
                  if w.field_type == pdf.PDF_WIDGET_TYPE_TEXT and w.field_value}
    return out, values


class CleanTextTests(unittest.TestCase):
    def test_feat_keeps_the_feat_and_drops_the_note(self):
        text = ("Alert (Criminal): add the proficiency bonus to initiative. Love Bites (level 8, handwritten): "
                "a third-party feat; source, permission and mechanics are unconfirmed, so it is kept as "
                "recorded and has no effect on the numbers yet.")
        cleaned, removed = clean_sheet_text(text)
        self.assertEqual(cleaned, "Alert (Criminal): add the proficiency bonus to initiative. "
                                  "Love Bites: a third-party feat.")
        self.assertEqual(len(removed), 2)

    def test_nested_parentheses_and_note_sentences(self):
        text = ("Eldritch Invocations (7): Eldritch Mind, Gift of the Depths (handwritten at level 9; its text "
                "from the Player's Handbook (2024) is still to be confirmed). Hunger of Hadar note: a pencil "
                "correction is partly rubbed out and needs confirming.")
        self.assertEqual(clean_sheet_text(text)[0], "Eldritch Invocations (7): Eldritch Mind, Gift of the Depths.")

    def test_ordinary_text_is_untouched(self):
        for text in ("The sentient blade that speaks to him in his sleep. The DM still knows where he wrote "
                     "down Love Bites.", "Test Player", "Versatile 1d10; Charisma (Hex Warrior)",
                     "Concentration, up to 1 minute"):
            self.assertEqual(clean_sheet_text(text), (text, []))

    def test_note_only_value_is_emptied(self):
        self.assertEqual(clean_sheet_text("Text pending: no original source was reachable. Ask the player.")[0], "")


class FinalSheetTests(unittest.TestCase):
    def assert_clean(self, values):
        self.assertEqual(find_internal_notes(values), {})

    def test_gaston_level_8_fixture_has_notes_but_sheet_does_not(self):
        data, note = load_notes(GASTON_8)
        self.assertIn("handwritten", data["feat"])  # the record keeps its provenance notes
        for layout in ("Default Modern", "Default Christmas"):
            with self.subTest(layout=layout), TemporaryDirectory() as tmp:
                out, values = render(GASTON_8, tmp, layout)
                self.assert_clean(values)
                self.assertEqual(check_sheet(out), {})
                text = "\n".join(values.values())
                for kept in ("Love Bites: a third-party feat.", "Alert (Criminal)", "Staggering Smite"):
                    self.assertIn(kept, text)
                self.assertIn("Psyonic whips", text)  # Modern has no Additional Features box (Daniel)

    def test_gaston_level_9_record(self):
        with TemporaryDirectory() as tmp:
            _, values = render(GASTON_9, tmp)
        self.assert_clean(values)
        self.assertIn("Gift of the Depths", values["class_features"])
        self.assertIn("Contact Patron: cast Contact Other Plane", values["class_features"])

    def test_every_fixture_sheet_is_clean(self):
        for notes in sorted(FIXTURES.glob("*.md")):
            with self.subTest(fixture=notes.stem), TemporaryDirectory() as tmp:
                self.assert_clean(render(notes, tmp)[1])

    def test_check_command_flags_a_leaked_note(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "leaky.pdf"
            with pdf.open() as doc:
                page = doc.new_page()
                widget = pdf.Widget()
                widget.field_name, widget.field_type = "feats", pdf.PDF_WIDGET_TYPE_TEXT
                widget.rect = pdf.Rect(20, 20, 300, 40)
                widget.field_value = "Love Bites (level 8, handwritten)"
                page.add_widget(widget)
                doc.save(path)
            self.assertEqual(main(["check", str(path)]), 1)


def gaston_with_model_notes(tmp):
    """A copy of Gaston written the intended way: the notes are in Model Notes and model_notes, and
    the sheet text holds only the entries. The fixture itself is left unchanged (Daniel)."""
    data, note = load_notes(GASTON_8)
    data["feat"] = clean_sheet_text(data["feat"])[0]
    data["extra_features"] = clean_sheet_text(data["extra_features"])[0]
    data["model_notes"] = GASTON_MODEL_NOTES
    lines = "\n".join(f"- {n['about']}: {n['note']}" for n in GASTON_MODEL_NOTES)
    note = note.replace("## Questions and answers", f"## Model Notes\n\n{lines}\n\n## Questions and answers", 1)
    path = Path(tmp) / "input/gaston.md"
    (path.parent / ".json").mkdir(parents=True)
    path.write_text(note, encoding="utf-8")
    (path.parent / ".json/gaston.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path


class ModelNotesTests(unittest.TestCase):
    def test_template_has_the_section_and_key(self):
        md = (TEMPLATES / "Character Notes Template.md").read_text(encoding="utf-8")
        self.assertLess(md.index("\n## Model Notes\n"), md.index("\n## Questions and Answers\n"))
        self.assertEqual(json.loads((TEMPLATES / "Character Notes Template.json").read_text())["model_notes"], [])

    def test_notes_are_read_from_section_and_json_once(self):
        note = "## Model Notes\n\n- Love Bites: source unconfirmed.\n- **Ember Coil**: unidentified, margin of page 2.\n\n## Questions and answers\n- x: y\n"
        data = {"model_notes": [{"about": "Love Bites", "note": "source unconfirmed."}]}
        self.assertEqual(model_notes(data, note), [("Love Bites", "source unconfirmed."),
                                                    ("Ember Coil", "unidentified, margin of page 2.")])
        self.assertEqual(model_notes({}, "## Model Notes\n\nNone.\n"), [])

    def test_leaked_note_and_lost_entry_are_reported(self):
        notes = [("Love Bites", "Added by hand at level 8; source, permission and mechanics unconfirmed.")]
        self.assertEqual(check_model_notes({"feats": "Love Bites: a third-party feat."}, notes), {})
        leaky = {"feats": "Love Bites: a third-party feat. Source, permission and mechanics unconfirmed."}
        self.assertEqual(check_model_notes(leaky, notes)["leaked"], [notes[0][1]])
        self.assertEqual(check_model_notes({"feats": "Alert"}, notes), {"missing": ["Love Bites"]})

    def test_record_using_model_notes_renders_clean_without_the_safety_net(self):
        for layout in ("Default Modern", "Default Christmas"):
            abouts = ("Love Bites", "Hunger of Hadar", "Psyonic whips")  # Modern: in the Equipment box
            with self.subTest(layout=layout), TemporaryDirectory() as tmp:
                notes = gaston_with_model_notes(tmp)
                data, note = load_notes(notes)
                data["layout"] = layout
                self.assertEqual(clean_values(values_from_notes(data, note))[1], {})  # nothing left to clean
                out, values = render(notes, tmp, layout)
                self.assertEqual(find_internal_notes(values), {})
                self.assertNotIn("model notes", "\n".join(values.values()).casefold())
                wanted = [pair for pair in model_notes(data, note) if pair[0] in abouts]
                self.assertEqual(len(wanted), len(abouts))
                self.assertEqual(check_model_notes(values, wanted), {})

    def test_check_command_reads_model_notes(self):
        with TemporaryDirectory() as tmp:
            notes = gaston_with_model_notes(tmp)
            out, _ = render(notes, tmp, "Default Christmas")
            self.assertEqual(main(["check", str(out), "--notes", str(notes)]), 0)
            leaky = Path(tmp) / "leaky.pdf"
            with pdf.open(out) as doc:
                pages = list(doc)  # keep pages alive while their widgets change
                for widget in (w for page in pages for w in page.widgets()):
                    if "Love Bites" in (widget.field_value or ""):
                        widget.field_value = widget.field_value.replace("Love Bites", "Lovely Bits")
                        widget.update()
                doc.save(leaky)
            self.assertEqual(main(["check", str(leaky), "--notes", str(notes)]), 1)


if __name__ == "__main__":
    unittest.main()
