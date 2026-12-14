"""Originals in input/ are never changed; generated files are new numbered files in output/."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / ".agents/skills/create-dnd-character-sheets/scripts"
sys.path.insert(0, str(SCRIPTS))

import file_safety  # noqa: E402


class FileSafetyTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "campaign"
        self.root.mkdir()
        self.cwd = os.getcwd()
        os.chdir(self.root)

    def tearDown(self):
        os.chdir(self.cwd)
        self.temp.cleanup()

    def upload(self, name, data):
        source = Path(self.temp.name) / "uploads" / name
        source.parent.mkdir(exist_ok=True)
        source.write_bytes(data)
        return source

    def test_init_creates_input_and_output_in_an_empty_folder(self):
        file_safety.init(self.root)
        for folder in ("input/uploads", "output/character_notes/.json", "output/character_sheets/.fields",
                       "output/templates"):
            self.assertTrue((self.root / folder).is_dir(), folder)

    def test_store_upload_keeps_bytes_and_never_overwrites(self):
        first = self.upload("Bo Sheet.pdf", b"original")
        stored = file_safety.store_upload(first, self.root)
        self.assertEqual(stored, self.root / "input/uploads/Bo Sheet.pdf")
        self.assertEqual(stored.read_bytes(), b"original")
        self.assertEqual(file_safety.store_upload(first, self.root), stored)
        second = self.upload("Bo Sheet.pdf", b"handwritten update")
        again = file_safety.store_upload(second, self.root)
        self.assertEqual(again.name, "Bo Sheet_2.pdf")
        self.assertEqual(stored.read_bytes(), b"original")
        self.assertEqual(again.read_bytes(), b"handwritten update")

    def test_refuses_writes_into_input_or_uploads(self):
        for folder in ("input/character_notes", "input/uploads", "elsewhere/uploads"):
            with self.assertRaises(file_safety.UnsafeWrite):
                file_safety.check_new_output(self.root / folder / "Bo Character Notes_2.md")

    def test_refuses_to_replace_an_existing_file(self):
        target = self.root / "output/character_sheets/Bo Character Sheet - Default Classic_1.pdf"
        target.parent.mkdir(parents=True)
        target.write_bytes(b"v1")
        with self.assertRaises(file_safety.UnsafeWrite):
            file_safety.check_new_output(target)
        file_safety.check_new_output(target, allow_existing=True)

    def test_folder_that_only_contains_the_project_is_not_protected(self):
        nested = Path(self.temp.name) / "input" / "campaign"
        (nested / "output").mkdir(parents=True)
        os.chdir(nested)
        file_safety.check_new_output(nested / "output/Bo Character Notes_1.md")

    def test_versions_count_up_and_latest_is_current(self):
        notes = self.root / "output/character_notes/Bo Character Notes.md"
        notes.parent.mkdir(parents=True)
        self.assertEqual(file_safety.next_version(notes).name, "Bo Character Notes_1.md")
        for number in (1, 2, 10):
            notes.with_name(f"Bo Character Notes_{number}.md").write_text(str(number))
        notes.with_name("Bo Character Notes_3.json").write_text("other extension")
        self.assertEqual(file_safety.next_version(notes).name, "Bo Character Notes_11.md")
        self.assertEqual(file_safety.latest(notes).name, "Bo Character Notes_10.md")
        copy = file_safety.new_version(file_safety.latest(notes), notes)
        self.assertEqual(copy.name, "Bo Character Notes_11.md")
        self.assertEqual(copy.read_text(), "10")
        self.assertEqual(notes.with_name("Bo Character Notes_10.md").read_text(), "10")

    def test_word_file_starts_as_a_copy_of_the_template(self):
        template = SCRIPTS.parent / "assets/templates/Character Notes Template v2.docx"
        target = self.root / "output/character_notes/Bo Character Abilities.docx"
        copy = file_safety.new_version(template, target)
        self.assertEqual(copy.name, "Bo Character Abilities_1.docx")
        self.assertEqual(copy.read_bytes(), template.read_bytes())

    def test_cli_stops_when_upload_is_missing(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "file_safety.py"), "--root", str(self.root), "store-upload", "missing.pdf"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("STOP", result.stderr)

    def test_sheet_scripts_refuse_to_write_into_input(self):
        notes = self.root / "input/character_notes/Bo Character Notes.md"
        notes.parent.mkdir(parents=True)
        notes.write_text("# Bo\n")
        for script, args in (
            ("fill_base_sheet.py", [str(notes), str(notes.with_suffix(".pdf"))]),
            ("layout_appendix.py", ["spec.json", "base.pdf", str(notes.with_suffix(".pdf"))]),
            ("normalize_classic_fields.py", ["base.pdf", str(notes.with_suffix(".pdf"))]),
            ("pdf_spell_names.py", ["base.pdf", str(notes.with_suffix(".pdf"))]),
            ("calculate_character_data.py", [str(notes.with_suffix(".json"))]),
        ):
            result = subprocess.run([sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0, script)
            self.assertIn("originals are read-only", result.stderr, script)
        self.assertEqual(sorted(p.name for p in notes.parent.iterdir()), ["Bo Character Notes.md"])


if __name__ == "__main__":
    unittest.main()
