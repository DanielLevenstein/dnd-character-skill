"""Guard the Christmas save locations in the checkout and extracted releases."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / ".agents/skills/create-dnd-character-sheets"
ARCHIVE = ROOT / "dist/create-dnd-character-sheets.zip"
sys.path.insert(0, str(SKILL / "scripts"))

from fill_base_sheet import load_notes, notes_companion
from revise_character_notes import notes_revision_paths, save_notes_draft


class OutputDirectories(unittest.TestCase):
    def test_fresh_project_writes_only_to_christmas_directories(self):
        seed = ROOT / "tests/fixtures/character_notes/v1/barbra-bard.md"
        data, text = load_notes(seed)
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / "output"
            current = output / "character_notes/Barbra Bard Character Notes.md"
            save_notes_draft(current, text, data)
            self.assertEqual(notes_companion(current),
                             output / "character_notes/.json/Barbra Bard Character Notes.json")
            baseline, revision = notes_revision_paths(seed, output)
            self.assertEqual(baseline, current)
            save_notes_draft(revision, text, data)
            actual = {p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()}
            self.assertSetEqual(actual, {
                "character_notes/Barbra Bard Character Notes.md",
                "character_notes/.json/Barbra Bard Character Notes.json",
                "character_notes/drafts/Barbra Bard Character Notes_1.md",
                "character_notes/drafts/.json/Barbra Bard Character Notes_1.json",
                "character_notes/drafts/Barbra Bard Character Notes_2.md",
                "character_notes/drafts/.json/Barbra Bard Character Notes_2.json",
            })
            self.assertEqual(load_notes(revision), (data, text))

    def test_export_path_table(self):
        # PDF and Word exporters receive caller-selected paths. Check the actual
        # destination table, excluding read-only fallback paths in the prose.
        guide = "references/file-management.md"
        guides = {"source": (SKILL / guide).read_text(encoding="utf-8")}
        if ARCHIVE.is_file():
            with ZipFile(ARCHIVE) as archive:
                guides["dist"] = archive.read(f"{SKILL.name}/{guide}").decode("utf-8")
        expected = {
            "$CHARACTER_NAME Character Notes.md": "output/character_notes",
            "$CHARACTER_NAME Character Notes.docx": "output/character_notes",
            "$CHARACTER_NAME Character Abilities.docx": "output/character_notes",
            "$FILE_STEM_$VERSION_NUMBER.$EXTENSION": "output/character_notes/drafts",
            "$CHARACTER_NAME Character Sheet - $LAYOUT.pdf": "output/character_sheets",
            "*.docx": "output/character_sheets",
            "*_N.docx": "output/character_sheets/drafts",
            "$CHARACTER_NAME Character Sheet - $LAYOUT_$VERSION_NUMBER.pdf": "output/character_sheets/drafts",
            "$CHARACTER_NAME Character Sheet - $LAYOUT Fields_$VERSION_NUMBER.json":
                "output/character_sheets/drafts/.fields",
        }
        for source, content in guides.items():
            rows = re.findall(r"^\|[ \t]*`(output/[^`\n]+)`[ \t]*\|", content, re.M)
            for filename, directory in expected.items():
                with self.subTest(source=source, filename=filename):
                    paths = [row for row in rows if Path(row).name == filename]
                    self.assertEqual(paths, [f"{directory}/{filename}"])
