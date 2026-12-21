"""Keep the packaged instructions in sync with the renderer."""
from pathlib import Path
import re
import subprocess
import sys
import unittest

from fixture_population import fill_base_sheet as renderer

SKILL = renderer.TEMPLATES.parents[1]


class ExportReferences(unittest.TestCase):
    def test_directory_guide_links(self):
        guide = SKILL / "references/directory_management.md"
        self.assertTrue(guide.is_file())
        self.assertIn("(references/directory_management.md)", (SKILL / "SKILL.md").read_text())
        for path in SKILL.rglob("*.md"):
            text = path.read_text()
            self.assertNotIn("file-versioning.md", text, str(path))
            for link in re.findall(r"\]\(([^)]+directory_management\.md|directory_management\.md)\)", text):
                self.assertEqual((path.parent / link).resolve(), guide, str(path))

    def test_file_workflow_links_to_each_tool(self):
        refs = SKILL / "references"
        workflow = (refs / "directory_management.md").read_text()
        tools = (refs / "file-management.md").read_text()
        for section in ("Preserve uploads", "Inspect", "Render a draft", "Publish",
                        "Multiple layouts", "Temporary files"):
            anchor = section.lower().replace(" ", "-")
            self.assertIn(f"(file-management.md#{anchor})", workflow)
            self.assertRegex(tools, rf"(?m)^##?# {section}$")
        self.assertIn("output/character_notes/drafts/failed/", workflow)
        self.assertNotIn("scripts/sheet_versions.py", workflow)
        self.assertIn("(directory_management.md#failed-drafts)", tools)
        self.assertIn("sheet_versions.render_draft(", tools)

    def test_stage_four_and_export_share_one_selection_guide(self):
        guide = "template-selection-prompt.md"
        for path in (SKILL / "SKILL.md", SKILL / "assets/templates/question_template.md",
                     SKILL / "references/chat-workflow.md", SKILL / "references/sheet-export.md"):
            text = path.read_text()
            self.assertIn(guide, text, path)
            self.assertNotIn("Use Default Modern if", text, path)
            self.assertNotIn("sheet-export.md#template-selection", text, path)
        export = (SKILL / "references/sheet-export.md").read_text()
        self.assertNotIn("## Template selection", export)
        self.assertNotIn("ask which format", export)
        selection = (SKILL / "references" / guide).read_text()
        self.assertIn("## Fancy and Dynamic", selection)
        self.assertIn("Proceed directly to export.", selection)

    def test_holiday_export_names_and_templates(self):
        export = (SKILL / "references/sheet-export.md").read_text()
        catalog = (renderer.TEMPLATES / "README.md").read_text()
        rows = re.findall(r"^\| (?:Christmas|New Year – [^|]+) \| `([^`]+)` \|$", export, re.M)
        self.assertCountEqual(rows, renderer.EXTRA_BASES)
        for name in rows:
            with self.subTest(layout=name):
                renderer.check_layout(name)
                base = renderer.base_for({"layout": name})
                self.assertEqual(base, name)
                template = renderer.template_path(base)
                self.assertIn(f"| {name} | `{template.name}` |", catalog)
                self.assertRegex(export, rf"(?m)^\| \*\*{name}\*\* \| [^|]+\| `{re.escape(template.name)}`")
                subprocess.run([sys.executable, SKILL / "scripts/check_pdf_fonts.py", name, template],
                               check=True, stdout=subprocess.PIPE)
