"""Originals in input/ are never changed; generated files are new numbered drafts in output/<kind>/drafts/."""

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
        for folder in ("input/uploads", "output/character_notes/drafts/.json", "output/character_sheets/drafts/.fields",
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

    def test_init_imports_each_attachment_before_review(self):
        files = [self.upload(name, name.encode()) for name in ("Notes.docx", "Scan.jpg", "DM Rules.pdf")]
        result = subprocess.run([sys.executable, str(SCRIPTS / "file_safety.py"),
                                 "--root", str(self.root), "init", *files],
                                capture_output=True, text=True, check=True)
        stored = [Path(line) for line in result.stdout.splitlines()]
        self.assertEqual(stored, [self.root / "input/uploads" / f.name for f in files])
        for source, copy in zip(files, stored):
            self.assertEqual(source.read_bytes(), copy.read_bytes())
            source.unlink()
            self.assertEqual(copy.read_bytes(), copy.name.encode())

    def test_external_template_is_stored_before_drafting(self):
        source = self.upload("Custom.docx", b"player template")
        draft = file_safety.new_version(source, self.root / "output/templates/Custom.docx")
        draft.write_bytes(b"edited")
        self.assertEqual((self.root / "input/uploads/Custom.docx").read_bytes(), b"player template")
        self.assertEqual(source.read_bytes(), b"player template")

    def test_failed_verification_leaves_no_partial_upload(self):
        from unittest.mock import patch
        source = self.upload("Photo.jpg", b"all bytes")
        with patch("file_safety.shutil.copyfile", side_effect=lambda src, dst: dst.write_bytes(b"partial")):
            with self.assertRaises(OSError):
                file_safety.store_upload(source, self.root)
        self.assertEqual(list((self.root / "input/uploads").iterdir()), [])

    def test_refuses_writes_into_input_or_uploads(self):
        for folder in ("input/character_notes", "input/uploads", "elsewhere/uploads"):
            with self.assertRaises(file_safety.UnsafeWrite):
                file_safety.check_new_output(self.root / folder / "Bo Character Notes_2.md")

    def test_refuses_to_replace_an_existing_file(self):
        target = self.root / "output/character_sheets/drafts/Bo Character Sheet - Default Classic_1.pdf"
        target.parent.mkdir(parents=True)
        target.write_bytes(b"v1")
        with self.assertRaises(file_safety.UnsafeWrite):
            file_safety.check_new_output(target)
        file_safety.check_new_output(target, allow_existing=True)

    def test_folder_that_only_contains_the_project_is_not_protected(self):
        nested = Path(self.temp.name) / "input" / "campaign"
        (nested / "output").mkdir(parents=True)
        os.chdir(nested)
        file_safety.check_new_output(nested / "output/character_notes/drafts/Bo Character Notes_1.md")

    def test_versions_count_up_and_latest_is_current(self):
        notes = self.root / "output/character_notes/drafts/Bo Character Notes.md"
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
        target = self.root / "output/character_notes/drafts/Bo Character Abilities.docx"
        copy = file_safety.new_version(template, target)
        self.assertEqual(copy.name, "Bo Character Abilities_1.docx")
        self.assertEqual(copy.read_bytes(), template.read_bytes())

    def test_notes_use_highest_number_before_legacy_current(self):
        from unittest.mock import patch
        from revise_character_notes import notes_revision_paths
        folder = self.root / "output/character_notes/drafts"
        folder.mkdir(parents=True)
        legacy = folder / "Bo Character Notes.md"
        legacy.write_text("legacy")
        latest = folder / "Bo Character Notes_10.md"
        latest.write_text("latest")
        with patch("revise_character_notes.load_notes", return_value=({"name": "Bo"}, "legacy")):
            self.assertEqual(notes_revision_paths(legacy, folder),
                             (latest, folder / "Bo Character Notes_11.md"))

    def test_accept_only_the_approved_draft_with_player_filename(self):
        file_safety.init(self.root)
        draft = self.root / "output/character_sheets/drafts/Bo_1.pdf"
        draft.write_bytes(b"approved")
        later = draft.with_name("Bo_2.pdf")
        later.write_bytes(b"pending")
        name = "Bo - campaign sheet.pdf"
        saved = self.root / "output/character_sheets" / name
        with self.assertRaises(file_safety.UnsafeWrite):
            file_safety.accept(draft, name, self.root)
        with self.assertRaises(file_safety.UnsafeWrite):
            file_safety.check_new_output(saved)
        self.assertFalse(saved.exists())
        command = [sys.executable, str(SCRIPTS / "file_safety.py"), "--root", str(self.root),
                   "accept", str(draft), name, "--approved", file_safety.review(draft, name, self.root)[0]]
        subprocess.run(command, check=True, capture_output=True)
        self.assertEqual(saved.read_bytes(), b"approved")
        self.assertEqual(file_safety.latest(draft), later)
        file_safety.accept(later, name, self.root, approved=file_safety.review(later, name, self.root)[0])
        self.assertEqual(saved.read_bytes(), b"pending")
        self.assertEqual(draft.read_bytes(), b"approved")
        self.assertEqual(later.read_bytes(), b"pending")

    def test_accept_rejects_invalid_sources_and_destinations(self):
        file_safety.init(self.root)
        draft = self.root / "output/character_sheets/drafts/Sheet_1.pdf"
        draft.write_bytes(b"draft")
        for source, name in [(draft, "../outside.pdf"), (draft, "Sheet.docx"),
                             (self.root / "input/uploads/Sheet_1.pdf", "Sheet.pdf"),
                             (draft.with_name("Sheet.pdf"), "Sheet.pdf")]:
            if source != draft:
                source.write_bytes(b"original")
            with self.assertRaises(file_safety.UnsafeWrite):
                file_safety.accept(source, name, self.root, approved=True)

    def test_rejected_branch_and_player_edit(self):
        file_safety.init()
        base = Path("output/character_notes/drafts/Bo.md")
        a = file_safety.next_version(base)
        a.write_text("approved")
        name = "Bo final.md"
        first = file_safety.review(a, name)[0]
        target = file_safety.accept(a, name, approved=first)
        b = file_safety.new_version(a, base)
        b.write_text("rejected")
        file_safety.reject(b)
        with self.assertRaises(ValueError):
            file_safety.review(b, name)
        c = file_safety.new_version(file_safety.resume(base), base)
        self.assertEqual(c.name, "Bo_3.md")
        self.assertEqual(c.read_text(), "approved")
        c.write_text("approved + correction")
        token = file_safety.review(c, name)[0]
        self.assertEqual(target.read_text(), "approved")
        target.write_text("player edit")
        with self.assertRaisesRegex(ValueError, "Reconcile"):
            file_safety.accept(c, name, approved=token)
        with self.assertRaises(ValueError):
            file_safety.resume(base)
        self.assertEqual((self.root / "input/uploads" / name).read_text(), "player edit")
        with self.assertRaises(ValueError):
            file_safety.review(c, name, reconciled=True)
        revised = file_safety.new_version(target, base)
        revised.write_text("player edit + correction")
        with self.assertRaises(ValueError):
            file_safety.accept(revised, name, approved=token, reconciled=True)
        self.assertEqual(target.read_text(), "player edit")
        current = file_safety.review(revised, name, reconciled=True)[0]
        file_safety.accept(revised, name, approved=current, reconciled=True)
        self.assertEqual(target.read_bytes(), revised.read_bytes())
        with self.assertRaises(ValueError):
            file_safety.publication(revised, name, approved=first)
        def offline(filename, data):
            self.assertEqual(data, revised.read_bytes())
            raise ConnectionError("offline")
        with self.assertRaisesRegex(OSError, "Upload failed"):
            file_safety.publication(revised, name, approved=current, upload=offline)
        self.assertEqual(target.read_bytes(), revised.read_bytes())
        self.assertEqual((a.read_text(), b.read_text()), ("approved", "rejected"))

    def test_unrelated_target_changed_candidate_and_escape(self):
        file_safety.init()
        path = Path("output/character_notes/drafts/A_1.md")
        path.write_text("A")
        token = file_safety.review(path, "A.md")[0]
        path.write_text("changed")
        with self.assertRaises(ValueError):
            file_safety.accept(path, "A.md", approved=token)
        Path("output/character_notes/A.md").write_text("unrelated")
        with self.assertRaises(ValueError):
            file_safety.review(path, "A.md", reconciled=True)
        Path("output/character_notes/drafts/redirect").symlink_to(self.root)
        for location in ("source", "backup/out", "backups/output/character_notes/drafts/old", "output/other/name",
                         "output/character_notes/drafts/redirect/x", "output/character_notes/drafts/../file",
                         "output/character_notes/drafts/backups/file", "output/character_sheets/Sheet.pdf",
                         "output/character_notes/Bo.md", "output/Bo.md"):
            for allow in (True, False):
                with self.assertRaises(ValueError, msg=location):
                    file_safety.check_new_output(location, allow_existing=allow)
        self.assertEqual(Path("output/character_notes/A.md").read_text(), "unrelated")

    def test_citations_in_new_and_updated_notes(self):
        from citations import clean
        self.assertEqual(clean("See page 2. Spell (Guide, pp. 11–13) 2d6."), "See page 2. Spell (Guide) 2d6.")
        from revise_character_notes import save_notes_draft
        from fill_base_sheet import load_notes, sources
        file_safety.init()
        for number in (1, 2):
            path = Path(f"output/character_notes/drafts/Bo_{number}.md")
            save_notes_draft(path, "## Sources\n- Handbook (2024), pp. 21–23\n- Guide (page 8)\n",
                             dict(name="Bo", layout="Default Modern", ac=14, reference="Guide, p. 30"))
            data, note = load_notes(path)
            self.assertEqual(data["reference"], "Guide")
            self.assertEqual(sources(note), ["Handbook (2024)", "Guide"])
            self.assertNotIn("21", path.read_text())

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
