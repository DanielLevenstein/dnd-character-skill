from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[2] / ".agents/skills/create-dnd-character-sheets"
sys.path.insert(0, str(SKILL / "scripts"))
try:
    import store_upload
finally:
    sys.path.pop(0)


class UploadTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.source = self.root / "My sheet.pdf"
        self.source.write_bytes(b"%PDF\x00\xff\r\n")
        self.folder = self.root / "input/uploads"

    def test_cli_preserves_same_named_files(self):
        command = [sys.executable, store_upload.__file__, self.source]
        subprocess.run(command, cwd=self.root, check=True, capture_output=True)
        self.source.write_bytes(b"second")
        subprocess.run(command, cwd=self.root, check=True, capture_output=True)
        self.assertEqual((self.folder / self.source.name).read_bytes(), b"%PDF\x00\xff\r\n")
        self.assertEqual((self.folder / "My sheet_1.pdf").read_bytes(), b"second")
        self.assertEqual(self.source.read_bytes(), b"second")

    def test_failed_verification_removes_only_new_copy(self):
        previous = store_upload.store_upload(self.source, self.root)
        with patch.object(store_upload.shutil, "copyfileobj", return_value=None):
            with self.assertRaisesRegex(OSError, "verification failed"):
                store_upload.store_upload(self.source, self.root)
        self.assertEqual(list(self.folder.iterdir()), [previous])
        self.assertEqual(previous.read_bytes(), self.source.read_bytes())

    def test_linked_directory_is_rejected(self):
        self.folder.parent.mkdir()
        self.folder.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(OSError):
            store_upload.store_upload(self.source, self.root)

    def test_workflows_agree(self):
        guide = (SKILL / "references/directory_management.md").read_text()
        self.assertIn("input/uploads/", guide)
        self.assertIn("file-management.md#preserve-uploads", guide)
        self.assertNotIn("output/character_notes/sources/", guide)
        for path in ["SKILL.md", "references/file-management.md", "references/chat-workflow.md",
                     "references/sheet-export.md"]:
            instructions = (SKILL / path).read_text()
            self.assertIn("directory_management.md", instructions)
            self.assertNotIn("input/uploads/", instructions)
            self.assertNotIn("output/character_notes/sources/", instructions)
