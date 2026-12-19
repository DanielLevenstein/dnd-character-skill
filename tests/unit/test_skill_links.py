"""Validate local Markdown destinations against the installable skill tree."""
from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit

SKILL = Path(__file__).resolve().parents[2] / ".agents/skills/create-dnd-character-sheets"


def markdown(path):
    return re.sub(r"^ *```.*?^ *``` *$", "", path.read_text(), flags=re.M | re.S)


def anchors(path):
    for title in re.findall(r"^#{1,6} +(.+)$", markdown(path), re.M):
        yield re.sub(r"[^\w -]", "", title.lower().strip()).replace(" ", "-")


class SkillLinks(unittest.TestCase):
    def test_relative_links(self):
        for source in SKILL.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)|^ *\[[^\]]+\]: +(.+)$", markdown(source), re.M):
                url = urlsplit((link[0] or link[1]).split(' "', 1)[0].strip("<>"))
                if url.scheme or url.netloc:
                    continue
                with self.subTest(source=source.name, link=url.geturl()):
                    target = (source.parent / unquote(url.path)).resolve() if url.path else source
                    self.assertTrue(target.is_relative_to(SKILL) and target.exists(), target)
                    if url.fragment:
                        self.assertIn(unquote(url.fragment), set(anchors(target)))

    def test_read_budgets_and_layouts(self):
        refs = SKILL / "references"
        self.assertLessEqual((SKILL / "SKILL.md").stat().st_size, 8000)
        modern = ["export/core.md", "layouts/modern.md", "file-management.md", "pdf-field-draft.md"]
        self.assertLess(sum((refs / name).stat().st_size for name in modern), 20000)
        for layout in ("modern", "fancy", "dynamic", "extended", "word", "custom"):
            headings = re.findall(r"^## (.+)$", markdown(refs / f"layouts/{layout}.md"), re.M)
            self.assertEqual(headings, ["Template", "Fields and pages", "Spells", "Trackers", "Checks"], layout)

    def test_backstory_and_appendix_routing(self):
        refs = SKILL / "references"
        core = markdown(refs / "export/core.md")
        self.assertIn("include the full backstory if it fits", core)
        self.assertIn("concise, faithful summary", core)
        self.assertIn("(appendix.md)", core)
        for layout in ("word", "fancy", "extended", "dynamic"):
            self.assertIn("(../export/appendix.md)", markdown(refs / f"layouts/{layout}.md"))
        appendix = markdown(refs / "export/appendix.md")
        for instruction in ("## Shared appendix instructions", "Full Backstory is optional",
                            "## Detailed spells", "including cantrips", "complete spell rules text",
                            "future-level scaling text", "continuation page"):
            self.assertIn(instruction, appendix)
