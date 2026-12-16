"""Line breaks survive from the Markdown notes to the sheets (Daniel, 2026-12-16).

Markdown joins two lines that have no blank line between them, so the notes put a blank line between
paragraphs and entries (spaced_markdown). Exports drop the blank lines again, and every multi-line
text box gets one named entry per line and short paragraphs instead of a wall of text (break_text)."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/create-dnd-character-sheets/scripts"))
sys.path.insert(0, str(ROOT / "tests"))

from fill_base_sheet import load_notes, sources, spell_entries, values_from_notes  # noqa: E402
from sheet_text import PARAGRAPH, break_text, spaced_markdown  # noqa: E402
from test_sheet_text import GASTON_8, render  # noqa: E402

NOTES = sorted((ROOT / "tests/fixtures/character_notes/v1").glob("*.md")) + [
    ROOT / "tests/fixtures/existing_sheets/gaston-level-9-expected.md"]


class SpacedMarkdownTests(unittest.TestCase):
    def test_plain_lines_get_a_blank_line_and_structure_is_left_alone(self):
        text = ("# Gaston\n\nClass: Warlock 8\nRace: Lizardfolk\n- Bite\n- Swim\n| a | b |\n| - | - |\n"
                "```json\n{\"a\": 1,\n\"b\": 2}\n```\nLine one  \nhard break kept")
        self.assertEqual(spaced_markdown(text),
                         "# Gaston\n\nClass: Warlock 8\n\nRace: Lizardfolk\n- Bite\n- Swim\n| a | b |\n| - | - |\n"
                         "```json\n{\"a\": 1,\n\"b\": 2}\n```\nLine one  \nhard break kept")

    def test_twice_changes_nothing(self):
        for notes in NOTES:
            spaced = spaced_markdown(load_notes(notes)[1])
            self.assertEqual(spaced_markdown(spaced), spaced, notes.stem)

    def test_spaced_notes_give_the_same_sheet(self):
        for notes in NOTES:
            with self.subTest(fixture=notes.stem):
                data, note = load_notes(notes)
                spaced = spaced_markdown(note)
                self.assertEqual(values_from_notes(data, spaced), values_from_notes(data, note))
                self.assertEqual(list(spell_entries(spaced)), list(spell_entries(note)))
                self.assertEqual(sources(spaced), sources(note))


class BreakTextTests(unittest.TestCase):
    def test_entries_start_their_own_lines(self):
        text = ("Lizardfolk: Bite (1d6 plus Strength piercing). Hold Breath for up to 15 minutes. Hungry Jaws: "
                "a bite that grants Temporary HP. Nature's Intuition: Perception and Survival.")
        self.assertEqual(break_text(text).splitlines(), [
            "Lizardfolk: Bite (1d6 plus Strength piercing). Hold Breath for up to 15 minutes.",
            "Hungry Jaws: a bite that grants Temporary HP.", "Nature's Intuition: Perception and Survival."])

    def test_long_prose_becomes_paragraphs_and_blank_lines_go(self):
        story = " ".join(f"Sentence number {i} tells a little more of the story." for i in range(12))
        broken = break_text(story + "\n\n" + "A second paragraph.")
        lines = broken.splitlines()
        self.assertGreater(len(lines), 2)
        self.assertNotIn("", lines)
        self.assertTrue(all(len(line) <= PARAGRAPH for line in lines))
        self.assertEqual(broken.split(), (story + " A second paragraph.").split())  # no word lost or moved

    def test_existing_breaks_and_short_text_are_kept(self):
        self.assertEqual(break_text("Armor: Light\nLongsword, shield"), "Armor: Light\nLongsword, shield")
        self.assertEqual(break_text("Test Player"), "Test Player")


class GastonSheetTests(unittest.TestCase):
    def test_every_text_box_is_broken_up(self):
        for layout in ("Default Modern", "Default Classic", "Default Christmas"):
            with self.subTest(layout=layout), TemporaryDirectory() as tmp:
                out, values = render(GASTON_8, tmp, layout)
                with pdf.open(out) as doc:
                    boxes = {w.field_name: w.field_value for page in doc for w in page.widgets()
                             if w.field_type == pdf.PDF_WIDGET_TYPE_TEXT and w.field_value
                             and w.field_flags & pdf.PDF_TX_FIELD_IS_MULTILINE}
                for name, text in boxes.items():
                    self.assertNotIn("\n\n", text, name)
                    for line in text.splitlines():
                        # A line runs past a paragraph only when it is one long sentence.
                        self.assertTrue(len(line) <= PARAGRAPH or ". " not in line.rstrip("."), (name, line))
                feats = boxes.get("feats") or boxes["features_and_traits"]
                self.assertIn("\nAbility Score Improvement (level 4): Charisma +1, Dexterity +1.\n", feats)


if __name__ == "__main__":
    unittest.main()
