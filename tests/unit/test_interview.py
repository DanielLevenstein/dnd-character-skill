from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/skills/create-dnd-character-sheets/scripts"))
from character_interview import GUIDE, HEADINGS, interview_section
from field_questions import model_prompt
from revise_character_notes import review_prompt


class InterviewTests(unittest.TestCase):
    def test_review_prompts_use_only_review_guidance(self):
        notes = ROOT / "tests/fixtures/character_notes/v1/fighting-fred.md"
        for prompt in (model_prompt({}, ""), review_prompt(notes)):
            self.assertIn(interview_section(5), prompt)
            for stage in range(1, 5):
                self.assertNotIn(HEADINGS[stage], prompt)
        self.assertIn("reviewed_pdf_fields", review_prompt(notes))

    def test_exact_sections_and_invalid_headings(self):
        with TemporaryDirectory() as folder:
            guide = Path(folder) / "guide.md"
            for stage, heading in HEADINGS.items():
                section = interview_section(stage)
                self.assertTrue(section.startswith("## " + heading))
                self.assertNotIn("\n## ", section)
                for text in (GUIDE.read_text().replace(section, ""), GUIDE.read_text() + "\n" + section):
                    guide.write_text(text)
                    with self.assertRaisesRegex(ValueError, heading):
                        interview_section(stage, guide)
            guide.write_text(GUIDE.read_text() + "\n## Unrelated\nDo not include this.")
            self.assertEqual(interview_section(5, guide), interview_section(5))
