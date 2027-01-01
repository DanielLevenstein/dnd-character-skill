"""Keep every holiday sheet in the menu a player chooses from, in the checkout and the release ZIP."""
from pathlib import Path
import re
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / ".agents/skills/create-dnd-character-sheets"
ARCHIVE = ROOT / "dist/create-dnd-character-sheets.zip"
GUIDE = "references/sheet-export.md"
NEW_YEAR = {
    "Midnight Chimes": ("Midnight Chimes", "Character Template New Year Midnight-Chimes.pdf"),
    "Festivals": ("New Year Festivals", "Character Template New Year New-Year-Festivals.pdf"),
    "New Life": ("New Year New Life", "Character Template New Year New-Year-New-Life.pdf"),
}


class TemplateMenu(unittest.TestCase):
    def packages(self):
        files = {p.relative_to(SKILL).as_posix() for p in SKILL.rglob("*") if p.is_file()}
        yield "source", (SKILL / GUIDE).read_text(encoding="utf-8"), files
        if ARCHIVE.is_file():
            with ZipFile(ARCHIVE) as archive:
                prefix = f"{SKILL.name}/"
                yield ("dist", archive.read(prefix + GUIDE).decode("utf-8"),
                       {name.removeprefix(prefix) for name in archive.namelist()})

    def test_new_year_sheets_are_offered_and_bundled(self):
        for source, text, files in self.packages():
            section = text.split("\n## Template selection\n", 1)[1].split("\n## ", 1)[0]
            rows = re.findall(r"^\| *\*\*(.+?)\*\* *\|([^|]*)\|", section, re.M)
            menu = {name: variants for name, variants in rows}
            for variant, (layout, template) in NEW_YEAR.items():
                with self.subTest(source=source, variant=variant):
                    self.assertIn(variant, menu.get("New Year", ""))
                    row = next((line for line in text.splitlines() if line.startswith(f"| **{layout}**")), "")
                    self.assertIn(f"`{template}`", row)
                    self.assertIn(f"assets/templates/{template}", files)

    def test_menu_shows_every_row(self):
        # A count such as "the five layouts" goes stale when a layout is added.
        for source, text, _ in self.packages():
            with self.subTest(source=source):
                section = text.split("\n## Template selection\n", 1)[1].split("\n## ", 1)[0]
                instruction = section.split("\n|", 1)[0]
                self.assertIn("every layout", instruction)
                # Live runs dropped the holiday sheets until the instruction named them.
                for name in ("Christmas", "New Year", *NEW_YEAR):
                    self.assertIn(name, instruction)
                self.assertNotRegex(instruction, r"(?i)\b(\d+|two|three|four|five|six|seven|eight|nine|ten)\b[^.]*\blayout")


if __name__ == "__main__":
    unittest.main()
