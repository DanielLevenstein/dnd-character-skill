from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[2] / ".agents/skills/create-dnd-character-sheets/scripts"
sys.path.insert(0, str(SCRIPTS))
try:
    import sheet_versions as sheets
    import store_upload
    from file_safety import check_output
finally:
    sys.path.pop(0)


class SheetVersions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.folder = self.root / "output/character_sheets"
        self.name = "Bob Sheet.pdf"
        self.drafts = self.folder / "drafts"
        self.current = self.folder / self.name
        self.notes = self.root / "output/character_notes/Bob Sheet.md"

    def prepare(self, content, **options):
        self.notes.parent.mkdir(parents=True, exist_ok=True)
        if not self.notes.exists():
            self.notes.write_text("17 HP")
        source = self.root / self.name
        source.write_bytes(content)
        return sheets.draft(self.root, self.name, source, self.state()["baseline"], field_map={"layout": "Default Modern", "fields": {"text": content.decode()}}, **options)

    def state(self):
        return sheets.inspect(self.root, self.name)

    def show(self, content, **options):
        data = self.prepare(content, **options)
        return sheets.show(self.root, self.name, Path(data["draft"]).name, data["baseline"])

    def test_unshown_drafts_and_paired_notes(self):
        data = self.prepare(b"needs work")
        self.assertFalse(self.current.exists())
        self.assertFalse((self.notes.parent / "drafts").exists())
        self.notes.write_text("9 HP")
        with self.assertRaisesRegex(ValueError, "Reload"):
            sheets.show(self.root, self.name, Path(data["draft"]).name, data["baseline"])
        second = self.show(b"9 HP")
        self.assertEqual(second.name, "Bob Sheet_2.pdf")
        self.notes.write_text("new turn")
        self.assertEqual((self.notes.parent / "drafts/Bob Sheet_2.md").read_text(), "9 HP")
        self.assertFalse((self.notes.parent / "drafts/Bob Sheet_1.md").exists())

    def test_reserve_failures_maps_and_matching_extensions(self):
        self.drafts.mkdir(parents=True)
        (self.drafts / "Bob Sheet_12.docx").touch()
        self.assertEqual(self.state()["next"], "Bob Sheet_1.pdf")
        failed = self.notes.parent / "drafts/failed/Bob Sheet_2.md"
        failed.parent.mkdir(parents=True)
        failed.touch()
        self.assertEqual(self.state()["next"], "Bob Sheet_3.pdf")
        orphan = self.drafts / ".fields/Bob Sheet_3.json"
        orphan.parent.mkdir()
        orphan.write_text("reserved")
        result = self.prepare(b"values")
        frozen = Path(result["fields"])
        self.assertEqual(frozen.name, "Bob Sheet_4.json")
        self.assertIn("values", frozen.read_text())
        self.assertEqual(orphan.read_text(), "reserved")
        self.assertFalse(frozen.stat().st_mode & 0o222)
        self.assertFalse(self.current.exists())

    def test_review_rejects_late_sheet_change(self):
        first = self.show(b"A")
        data = self.prepare(b"B")
        self.assertEqual(self.current.read_bytes(), first.read_bytes())
        self.current.write_bytes(b"player")
        with self.assertRaisesRegex(ValueError, "Reload"):
            sheets.show(self.root, self.name, Path(data["draft"]).name, data["baseline"])
        self.assertEqual(self.current.read_bytes(), b"player")

    def test_two_uploads_named_after_character(self):
        path = self.root / "img.jpg"
        path.write_bytes(b"exact")
        original = store_upload.store_upload(path, self.root)
        named = store_upload.store_upload(original, self.root, character="Bob")
        other = store_upload.store_upload(original, self.root, character="Bob")
        self.assertEqual((original.name, named.name, other.name), ("img.jpg", "Bob.jpg", "Bob_1.jpg"))
        self.assertFalse(named.samefile(original))
        self.assertEqual(named.read_bytes(), original.read_bytes())
        for bad in ("../Bob", "", "/tmp/Bob"):
            with self.assertRaises(ValueError):
                store_upload.store_upload(original, self.root, character=bad)

    def test_chat_download_is_stable_and_latest_is_separate(self):
        first = self.show(b"A")
        self.assertEqual(first, self.drafts / "Bob Sheet_1.pdf")
        self.current.write_bytes(b"9 HP")
        second = self.show(b"9 HP + rope")
        self.assertEqual(first.read_bytes(), b"A")
        self.assertEqual(second.read_bytes(), self.current.read_bytes())
        self.assertEqual(list(self.folder.glob("*.pdf")), [self.current])
        saved = list((self.drafts / ".saved").rglob("*.pdf"))
        self.assertEqual(saved[0].read_bytes(), b"9 HP")
        self.assertEqual(len(list((self.drafts / ".fields").glob("*.json"))), 2)
        self.assertFalse((self.root / "input").exists())

    def test_all_output_edits_invalidate_baseline(self):
        first = self.show(b"A")
        notes = self.root / "output/character_notes/Bob.md"
        notes.parent.mkdir(exist_ok=True)
        for path in (notes, first, self.current):
            before = self.state()
            path.write_bytes(b"edit")
            with self.assertRaisesRegex(ValueError, "Reload"):
                sheets.draft(self.root, self.name, self.root / self.name, before["baseline"], field_map={})
            self.assertEqual(path.read_bytes(), b"edit")
            self.assertEqual(self.state()["next"], "Bob Sheet_2.pdf")

    def test_labeled_sheet_uses_one_working_notes_file(self):
        self.notes.parent.mkdir(parents=True)
        self.notes.write_text("one set of notes")
        name = "Bob Sheet - Fancy.pdf"
        source = self.root / name
        source.write_bytes(b"fancy")
        state = sheets.inspect(self.root, name, "Bob Sheet")
        draft = sheets.draft(self.root, name, source, state["baseline"], character="Bob Sheet", field_map={"layout": "Fancy Modern", "fields": {"name": "Bob Sheet"}})
        version = Path(draft["draft"]).name
        sheets.show(self.root, name, version, draft["baseline"], character="Bob Sheet")
        self.assertEqual((self.notes.parent / "drafts/Bob Sheet - Fancy_1.md").read_text(),
                         self.notes.read_text())

    def test_word_legacy_and_extended_numbers(self):
        self.name = "Bob Sheet.docx"
        self.assertEqual(self.show(b"word").name, "Bob Sheet_1.docx")
        old = self.root / "output/character_notes/drafts"
        old.mkdir(parents=True, exist_ok=True)
        (old / "Bob Sheet_5.pdf").write_bytes(b"old")
        self.name = "Bob Sheet.pdf"
        self.assertEqual(self.state()["next"], "Bob Sheet_6.pdf")
        self.assertEqual(self.show(b"extended", number=8).name, "Bob Sheet_8.pdf")
        with self.assertRaises(ValueError):
            self.show(b"collision", number=8)

    def test_change_during_copy_keeps_player_file(self):
        self.show(b"A")
        copy = sheets.shutil.copyfile

        def edit(source, target):
            copy(source, target)
            self.current.write_bytes(b"player")

        with patch.object(sheets.shutil, "copyfile", edit):
            with self.assertRaisesRegex(ValueError, "Reload"):
                self.show(b"proposal")
        self.assertEqual(self.current.read_bytes(), b"player")
        self.assertEqual(self.state()["next"], "Bob Sheet_2.pdf")

    def test_refuse_redirected_folders_and_linked_outputs(self):
        source = self.root / "input/uploads"
        source.mkdir(parents=True)
        original = source / self.name
        original.write_bytes(b"player")
        (self.root / "output").symlink_to(source, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.state()
        alias = self.root / "copy.pdf"
        alias.hardlink_to(original)
        for path in (alias, original, self.root / "output/new.pdf"):
            with self.assertRaises(ValueError):
                check_output(path)
        self.assertEqual(list(source.iterdir()), [original])

    def test_upload_changed_during_copy(self):
        incoming = self.root / "upload.docx"
        incoming.write_bytes(b"first")

        def change_source(reader, writer):
            incoming.write_bytes(b"second")
            writer.write(b"second")

        with patch.object(store_upload.shutil, "copyfileobj", change_source):
            with self.assertRaisesRegex(OSError, "verification failed"):
                store_upload.store_upload(incoming, self.root)
        self.assertEqual(list((self.root / "input/uploads").iterdir()), [])
