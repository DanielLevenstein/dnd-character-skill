"""Mutation tests for the independent checker. These are never a live skill result."""
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import pymupdf as pdf

from e2e.bob import Failure, State, attachment, edit_gold, edit_hp
from e2e.checks import Journey, check_sheet, check_text, download, trace_gaps


class ResultChecks(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.source = self.root / "incoming/img.pdf"
        attachment(self.source)
        self.project = self.root / "player"
        self.case = Journey(self.project, self.source, "pdf")
        inputs = self.project / "input/uploads"
        inputs.mkdir(parents=True)
        for name in ("img.pdf", "Bob.pdf"):
            shutil.copyfile(self.source, inputs / name)
        self.notes = self.case.notes
        self.notes.parent.mkdir(parents=True)
        self.notes.write_text("# Bob\nHP: 17/20\nGP: 12\nEquipment: shield\n## Questions and Answers\n12 gp")
        (self.notes.parent / "drafts").mkdir()
        self.latest = self.case.latest
        self.latest.parent.mkdir(parents=True)
        self.draft = self.latest.parent / "drafts/Bob_1.pdf"
        (self.draft.parent / ".fields").mkdir(parents=True)
        (self.draft.parent / ".fields/Bob_1.json").write_text(
            '{"layout":"Default Modern","fields":{"hit_points_current":17}}')
        (self.notes.parent / ".json").mkdir()
        (self.notes.parent / ".json/Bob.json").write_text(
            '{"name":"Bob","layout":"Default Modern","current_hp":17,"gp":12}')
        self.snapshot = self.notes.parent / "drafts/Bob_1.md"
        shutil.copyfile(self.notes, self.snapshot)
        for path in (self.draft, self.latest):
            shutil.copyfile(self.source, path)
        self.reply = f"[Your sheet](sandbox:{self.draft})"

    def test_independent_player_edits(self):
        self.assertEqual(self.case.check(self.reply, State()), self.draft)
        edit_hp(self.latest, 9)
        edit_gold(self.notes, 7)
        check_sheet(self.latest, State(9))
        check_text(self.notes.read_text(), State(17, 7), "edited")
        self.assertIn("12 gp", self.notes.read_text())
        self.case.unchanged()
        self.assertEqual(self.draft.read_bytes(), self.source.read_bytes())

    def test_bad_link_cannot_be_repaired_by_finding_a_valid_file(self):
        for wrong in (self.latest, self.source, self.draft.with_name("Bob_9.pdf")):
            with self.subTest(wrong=wrong), self.assertRaises(Failure):
                download(self.project, f"[download]({wrong})", "pdf")
        with self.assertRaises(Failure):
            download(self.project, str(self.draft), "pdf")

    def test_missing_notes_snapshot(self):
        self.snapshot.unlink()
        with self.assertRaisesRegex(Failure, "Bob_1.md"):
            self.case.check(self.reply, State())

    def test_stale_notes_and_pdf_are_checked_separately(self):
        with self.assertRaisesRegex(Failure, "hit_points_current"):
            self.case.check(self.reply, State(9))
        edit_gold(self.notes, 7)
        shutil.copyfile(self.notes, self.snapshot)
        with self.assertRaisesRegex(Failure, "expected 12 gp"):
            self.case.check(self.reply, State())

    def test_invisible_value_with_correct_stored_value(self):
        with pdf.open(self.draft) as doc:
            page = doc[0]
            field = next(w for w in page.widgets() if w.field_name == "hit_points_current")
            doc.xref_set_key(field.xref, "V", "(9)")
            doc.saveIncr()
        with self.assertRaisesRegex(Failure, "visible"):
            check_sheet(self.draft, State(9))

    def test_original_and_history_hashes_are_enforced(self):
        self.case.check(self.reply, State())
        self.snapshot.write_text("unrelated change")
        with self.assertRaisesRegex(Failure, "Earlier file"):
            self.case.unchanged()
        self.source.write_bytes(b"changed")
        with self.assertRaisesRegex(Failure, "Original"):
            self.case.unchanged()

    def test_uploaded_copy_must_match(self):
        (self.project / "input/uploads/Bob.pdf").write_bytes(b"different")
        with self.assertRaisesRegex(Failure, "Upload mismatch"):
            self.case.check(self.reply, State())

    def test_linked_latest_is_not_an_independent_copy(self):
        self.latest.unlink()
        self.latest.hardlink_to(self.draft)
        with self.assertRaisesRegex(Failure, "Linked files"):
            self.case.check(self.reply, State())

    def test_hidden_json_is_rejected(self):
        (self.notes.parent / ".hidden.json").write_text("{}")
        with self.assertRaisesRegex(Failure, "Leaked JSON"):
            self.case.check(self.reply, State())

    def test_repeated_link_fails(self):
        self.case.check(self.reply, State())
        with self.assertRaisesRegex(Failure, "Reused"):
            self.case.check(self.reply, State())

    def test_restart_keeps_new_items_once(self):
        text = "Bob\nHP: 9/20\n7 gp\nEquipment: Shield, 50 ft hempen rope, lantern"
        check_text(text, State(9, 7, True, True), "restart")
        for wrong in (text + ", rope", text.replace("Shield", "Sword"), text.replace("9/20", "17/20")):
            with self.assertRaises(Failure):
                check_text(wrong, State(9, 7, True, True), "restart")

    def test_word_player_edit_preserves_other_parts(self):
        path = self.root / "Bob.docx"
        with ZipFile(path, "w") as z:
            z.writestr("word/document.xml", '<document><p><t>Bob HP: 17/20 GP: 12 Shield</t></p></document>')
            z.writestr("word/styles.xml", "<styles/>")
        edit_hp(path, 9)
        check_sheet(path, State(9))
        with ZipFile(path) as z:
            self.assertEqual(z.read("word/styles.xml"), b"<styles/>")

    def test_review_evidence_requires_ordered_events(self):
        backups = {"input/uploads/img.pdf": "a", "input/uploads/Bob.pdf": "a"}
        staged = {**backups, "output/character_notes/Bob.md": "b",
                  "output/character_sheets/drafts/Bob_1.pdf": "c"}
        shown = {**staged, "output/character_notes/drafts/Bob_1.md": "b",
                 "output/character_sheets/Bob.pdf": "c"}
        events = [{}, backups, staged, shown]
        commands = [{"command": "pdftoppm Bob_1.pdf"},
                    {"command": "python sheet_versions.py show Bob.pdf Bob_1.pdf"}]
        self.assertFalse(trace_gaps(events, commands, self.draft, True))
        self.assertTrue(trace_gaps(events, commands[::-1], self.draft, True))
        self.assertTrue(trace_gaps([{}, shown], commands, self.draft, True))
        with self.assertRaisesRegex(Failure, "before both backups"):
            trace_gaps([{}, {"output/test": "x"}, shown], commands, self.draft, True)
        shown["output/character_notes/drafts/Bob_1.md"] = "wrong"
        with self.assertRaisesRegex(Failure, "Snapshot differs"):
            trace_gaps(events, commands, self.draft, True)

    def test_two_revisions_preserve_actual_old_links(self):
        self.case.check(self.reply, State())
        edit_hp(self.latest, 9)
        edit_gold(self.notes, 7)
        for number, gear in ((2, "Shield, 50 ft hempen rope"), (3, "Shield, 50 ft hempen rope, lantern")):
            with pdf.open(self.latest) as doc:
                page = doc[0]
                for w in page.widgets():
                    if w.field_name in ("coins_gp", "equipment"):
                        w.field_value = "7" if w.field_name == "coins_gp" else gear
                        w.update()
                doc.saveIncr()
            self.notes.write_text(f"# Bob\nHP: 9/20\nGP: 7\nEquipment: {gear}")
            shutil.copyfile(self.notes, self.snapshot.with_name(f"Bob_{number}.md"))
            draft = self.draft.with_name(f"Bob_{number}.pdf")
            (self.notes.parent / ".json/Bob.json").write_text(
                '{"name":"Bob","layout":"Default Modern","current_hp":9,"gp":7}')
            (draft.parent / ".fields" / (draft.stem + ".json")).write_text(
                '{"layout":"Default Modern","fields":{"hit_points_current":9}}')
            shutil.copyfile(self.latest, draft)
            self.case.check(f"[draft]({draft})", State(9, 7, True, number == 3))
        self.assertEqual(self.draft.read_bytes(), self.source.read_bytes())
