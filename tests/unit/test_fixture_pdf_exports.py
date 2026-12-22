"""Regression coverage for saved fixture PDFs without a model server."""

from io import StringIO
from pathlib import Path
import json
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import fixture_population as v1


class FixturePDFExports(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def test_summary_counts_each_fixture_once(self):
        def export(args, fixture, workspace, log_path, *, font_warnings):
            if fixture.stem != "fighting-fred":
                font_warnings.extend(["equipment", "appearance"])
            if fixture.stem == "wired-wizard":
                raise ValueError("clipped text")
            return fixture.stem

        argv = ["fixture_population", "--fixture", "fighting-fred", "--fixture", "barbra-bard",
                "--fixture", "wired-wizard"]
        with (patch.object(v1, "OUTPUT", self.root), patch.object(v1, "LOGS", self.root),
              patch.object(v1, "run_fixture", export), patch("sys.argv", argv),
              patch("sys.stdout", new_callable=StringIO) as out, patch("sys.stderr", new_callable=StringIO)):
            self.assertEqual(v1.main(), 1)
            self.assertEqual(out.getvalue().splitlines()[-1], "Results: 1 passed, 1 warnings, 1 failed.")
            self.assertEqual(out.getvalue().count("WARN "), 1)
            del argv[-2:]
            self.assertEqual(v1.main(), 0)
            self.assertEqual(out.getvalue().splitlines()[-1], "Results: 1 passed, 1 warnings, 0 failed.")

    def render(self, slug):
        data, note = v1.load_notes(v1.FIXTURES / f"{slug}.md")
        fields = v1.field_template(data, note)["fields"]
        return v1.render_pdf(data, note, {k: v for k, v in fields.items() if v is not None}, self.root), data, note

    def test_player_facing_weapon_details_from_field_draft(self):
        notes = v1.FIXTURES / "fighting-fred.md"
        draft = self.root / "fields.json"
        sheet = self.root / "Fred.pdf"
        render = [sys.executable, v1.fill_base_sheet.__file__, notes]
        subprocess.run([*render, "--field-template", draft], check=True)
        saved = draft.read_bytes()
        subprocess.run([*render, sheet, "--fields", draft], check=True)
        self.assertEqual(draft.read_bytes(), saved)
        source = json.loads(saved)["fields"]
        with v1.pdf.open(sheet) as doc:
            page = doc[0]
            fields = {w.field_name: w for w in page.widgets()}
            self.assertEqual(fields["class_features"].field_value, source["class_features"])
            self.assertEqual([fields[f"attack_{i}_notes"].field_value for i in (1, 2, 3)],
                             ["Cleave", "Sap", "Sap"])
            visible = " ".join(page.get_textbox(fields["subclass_features"].rect).split())
            self.assertNotIn("Table notes", page.get_text())
            self.assertNotRegex(page.get_text(), r"\[[WS]\d+[A-Z]?\]")
            for row, weapon in enumerate(("Greataxe", "Longsword", "Longsword", "Javelin", "Spear", "Shortbow"), 1):
                self.assertEqual(visible.count(f"{weapon}: " + source[f"attack_{row}_notes"]), 1)

    def test_different_grip_effects_and_existing_subclass_are_preserved(self):
        values = {"attack_1_name": "Longsword (1H)", "attack_2_name": "Longsword (2H)",
                  "attack_1_notes": "Sap. This effect applies to the one-handed grip only.",
                  "attack_2_notes": "Sap. This effect applies to the two-handed grip only.",
                  "subclass_features": "Keep this feature."}
        with v1.pdf.open(v1.template_path("Modern")) as doc:
            result = v1.fill_base_sheet.table_values(doc, values)
        for row in (1, 2):
            self.assertIn(f"Longsword ({row}H): " + values[f"attack_{row}_notes"], result["class_features"])
        self.assertEqual(result["subclass_features"], values["subclass_features"])

    def test_modern_tools_fit_on_one_line_without_changing_notes(self):
        data, note = v1.load_notes(v1.FIXTURES / "saint-nicolas.md")
        data["layout"] = "Default Modern"
        values = v1.fill_base_sheet.values_from_notes(data, note)
        path = self.root / "modern.pdf"
        v1.fill("Modern", values, path)
        self.assertEqual(values["tool_proficiencies"], "Carpenter's tools\nTinker's tools")
        with v1.pdf.open(path) as doc:
            page = doc[0]
            box = next(w for w in page.widgets() if w.field_name == "tool_proficiencies")
            expected = "Carpenter's tools, Tinker's tools"
            self.assertEqual(box.field_value, expected)
            self.assertGreaterEqual(box.text_fontsize, 6)
            self.assertIn(expected, page.get_textbox(box.rect))

    def test_tool_only_updates_respect_line_capacity_and_font_floor(self):
        tools = {"tool_proficiencies": "Carpenter's tools,\r\n\r\nTinker's tools"}
        with v1.pdf.open(v1.template_path("Modern")) as doc:
            self.assertEqual(v1.fill_base_sheet.table_values(doc, tools)["tool_proficiencies"],
                             "Carpenter's tools, Tinker's tools")
        with v1.pdf.open(v1.fill_base_sheet.TEMPLATES / "Character Template Christmas v1.pdf") as doc:
            self.assertEqual(v1.fill_base_sheet.table_values(doc, tools), tools)
        ivo, _ = v1.load_notes(v1.FIXTURES / "ivo-grimsby.md")
        with self.assertRaisesRegex(ValueError, "tool_proficiencies cannot fit at 6 pt"):
            v1.fill("Modern", {"tool_proficiencies": ivo["tools"]}, self.root / "too-long.pdf")

    def test_appendix_fields_never_overlap(self):
        for slug in ("wired-wizard", "barbra-bard", "paige-paladin"):
            path, _, _ = self.render(slug)
            with self.subTest(slug), v1.pdf.open(path) as document:
                for page in document:
                    boxes = [(w.field_name, w.rect) for w in page.widgets()
                             if w.field_name.startswith(("appendix_", "Dynamic_"))]
                    for index, (name, rect) in enumerate(boxes):
                        for other, box in boxes[index + 1:]:
                            shared = v1.pdf.Rect(rect) & box
                            self.assertFalse(shared.width > 0.5 and shared.height > 0.5, f"{name} overlaps {other}")

    def test_saint_nicolas_christmas_population(self):
        fixture = v1.FIXTURES / "saint-nicolas.md"
        data, _ = v1.load_notes(fixture)
        expected = json.loads((v1.ROOT / "tests/fixtures/saint-nicolas.json").read_text())["expected"]
        with patch.object(v1, "ask_ollama", side_effect=AssertionError("Unexpected inference")):
            path = v1.run_fixture(SimpleNamespace(), fixture, self.root, None, output=self.root)
        with v1.pdf.open(path) as document:
            self.assertEqual(document.page_count, 2)
            pages = list(document)
            for number, page in enumerate(pages, 1):
                self.assertIn(f"Page {number} of 2", " ".join(page.get_text(clip=v1.pdf.Rect(0, 52, page.rect.width, 70), sort=True).split()))
            fields = {w.field_name: w.field_value for page in pages for w in page.widgets()}
            for field, value in {
                "character_name": expected["name"], "character_name_2": expected["name"],
                "class_and_level": f'{expected["class"]} {expected["level"]}',
                "subclass": expected["subclass"], "rules_edition": str(expected["edition"]),
                "species": expected["species"], "background": expected["background"],
                "armor_class": str(expected["armor_class"]),
                "proficiency_bonus": f'{expected["proficiency_bonus"]:+d}',
                "hit_points_max": "103", "hit_points_current": "103",
                "attack_1_name": "Unarmed Strike", "attack_1_bonus": "+8",
                "backstory": data["summary"], "equipment": data["gear"],
                "features_and_traits": data["reviewed_pdf_fields"]["Custom"]["features_and_traits"],
            }.items():
                with self.subTest(field=field):
                    self.assertEqual(fields[field], value)
            self.assertIn("Exhaustion 1: Every house on Earth, one night.", fields["conditions"])
            self.assertIn(f'Focus Points): {expected["focus_remaining"]} / 10', fields["conditions"])
            self.assertTrue(pages[0].search_for("10 / 10"))
            self.assertNotIn("Quarterstaff", pages[0].get_text())
            self.assertFalse(any(fields[f"attack_{i}_name"] for i in range(2, 7)))
            self.assertNotEqual(fields["stealth_proficient"], "Off")
            self.assertEqual(fields["athletics_proficient"], "Off")

    def test_barbra_spell_starts_on_a_new_page_and_stays_together(self):
        path, data, note = self.render("barbra-bard")
        v1.validate_pdf(path, data, note)
        with v1.pdf.open(path) as document:
            start = "Phantasmal Force\n"
            tail = "if the phantasm represents a dangerous creature"
            pages = [page for page in document if tail in page.get_text()]
            self.assertEqual(len(pages), 1)
            page = pages[0]
            # The name has its own bold field, directly above its description field.
            names = [w for w in page.widgets() if w.field_value == start.strip()]
            self.assertEqual(len(names), 1)
            self.assertIn("/HeBo", document.xref_get_key(names[0].xref, "DA")[1])
            spell_fields = [w for w in page.widgets() if w.field_name == names[0].field_name + "_text"
                            or (w.field_name == names[0].field_name.rsplit("_spell_", 1)[0]
                                and names[0].field_name.endswith("_spell_1"))]
            self.assertEqual(len(spell_fields), 1)
            widget = spell_fields[0]
            self.assertIn(tail, v1.shown_text(page, widget))
            self.assertTrue(v1.displays_bold_spell(page, widget, start.strip()))
            previous = document[page.number - 1]
            self.assertIn("Tasha's Hideous Laughter", previous.get_text())
            self.assertNotIn(start, previous.get_text())
            page.delete_widget(widget)
            page.delete_widget(next(w for w in page.widgets() if w.field_value == start.strip()))
            clipped = self.root / "missing-paragraph.pdf"
            document.save(clipped)
        with self.assertRaisesRegex(ValueError, "Phantasmal Force"):
            v1.validate_pdf(clipped, data, note)

    def test_wired_background_has_clearance_and_spell_names_are_bold(self):
        path, _, _ = self.render("wired-wizard")
        with v1.pdf.open(path) as document:
            page = document[2]
            background = next(w for w in page.widgets() if "Observatory apprentice" in str(w.field_value))
            self.assertGreaterEqual(background.rect.height, 2 * background.text_fontsize * 1.22)
            # get_textbox drops blank lines between paragraphs; every printed line must still fit.
            self.assertEqual(re.sub(r"\n\s*\n", "\n", background.field_value), page.get_textbox(background.rect))
            for page_number in (1, 3):
                self.assertTrue(any(
                    span["text"].strip() == "Fire Bolt" and span["flags"] & v1.pdf.TEXT_FONT_BOLD
                    for block in document[page_number].get_text("dict")["blocks"]
                    for line in block.get("lines", ())
                    for span in line["spans"]
                ), f"Page {page_number + 1} has no bold Fire Bolt spell name")

    def test_dynamic_borrows_fancy_character_abilities_boxes(self):
        path, data, note = self.render("ivo-grimsby")
        v1.validate_pdf(path, data, note)
        with v1.pdf.open(path) as document:
            page = next(page for page in document if "Character Abilities" in page.get_text())
            headings = {w.field_value for w in page.widgets()}
            for heading in ("RACIAL ABILITIES", "BACKGROUND", "CLASS ABILITIES", "FEATS & MAGIC ITEMS"):
                self.assertIn(heading, headings)
            text = page.get_text()
            self.assertIn("Resourceful", text)
            self.assertIn("Pact Magic", text)
            self.assertIn("Stage-act forger", text)
            self.assertIn("Crafter (Human)", text)

    def test_sources_print_on_every_appendix_layout(self):
        for slug, expected in (("granite-guard", "Savage Attacker and Tough"),
                               ("wired-wizard", "Creative Commons Attribution"),
                               ("ivo-grimsby", "Archfey Patron")):
            path, _, _ = self.render(slug)
            with v1.pdf.open(path) as document:
                self.assertIn(expected, " ".join(document[-1].get_text().split()), slug)

    def test_checkbox_appearances_follow_printed_shapes(self):
        for base, fields in (
            ("Modern", {
                "shield_equipped": ("u", True),
                "death_save_success_1": ("u", True),
                "armor_training_light": ("u", True),
                "spell_slots_1_expended_1": ("u", False),
                "spell_01_material": ("u", True),
                "attuned_item_1_active": ("u", False),
                "strength_save_proficient": ("l", True),
            }),
            ("Classic", {"death_save_success_1": ("l", True), "strength_save_proficient": ("l", True)}),
        ):
            path = self.root / f"{base}.pdf"
            v1.fill(base, {name: value for name, (_, value) in fields.items()}, path)
            with v1.pdf.open(path) as document:
                pages = list(document)
                widgets = {widget.field_name: widget for page in pages for widget in page.widgets()}
                for name, (caption, selected) in fields.items():
                    with self.subTest(base=base, field=name):
                        widget = widgets[name]
                        on_state = widget.on_state()
                        state = on_state if selected else "Off"
                        self.assertEqual(widget.field_value, state)
                        self.assertEqual(document.xref_get_key(widget.xref, "V"), ("name", f"/{state}"))
                        self.assertEqual(document.xref_get_key(widget.xref, "AS"), ("name", f"/{state}"))
                        self.assertEqual(document.xref_get_key(widget.xref, "MK/CA"), ("string", caption))
                        _, on_ref = document.xref_get_key(widget.xref, f"AP/N/{on_state}")
                        _, off_ref = document.xref_get_key(widget.xref, "AP/N/Off")
                        self.assertTrue(document.xref_stream(int(on_ref.split()[0])))
                        self.assertEqual(document.xref_stream(int(off_ref.split()[0])), b"")

    def test_live_summary_uses_only_story_and_round_trips_through_pdf(self):
        fixture = v1.FIXTURES / "barbra-bard.md"
        data, note = v1.load_notes(fixture)
        template = v1.field_template(data, note)
        saved = template["fields"]["backstory"]
        story = v1.section(note, "Full Backstory")
        answer = story.split(". ")[0] + "."
        self.assertNotEqual(saved, answer)
        response = {"done": True, "message": {"content": json.dumps({"fields": {"backstory": answer}})}}
        args = SimpleNamespace(live_summary=True, ollama_url=v1.OLLAMA_URL, model="test", timeout=1, num_ctx=4096)
        with patch.object(v1, "ask_ollama", return_value=response) as request, \
                patch.object(v1, "field_template", return_value=template):
            pdf = v1.run_fixture(args, fixture, self.root, self.root / "test.log", output=self.root)
        request.assert_called_once()
        messages = request.call_args.args[1]["messages"]
        guide = (v1.ROOT / ".agents/skills/create-dnd-character-sheets" / "references/sheet-export.md").read_bytes()
        self.assertEqual(messages[0]["content"].encode().count(guide), 1)
        self.assertEqual(json.loads(messages[-1]["content"].rsplit("\n", 1)[1]), {"backstory": story})
        self.assertEqual(template["fields"]["backstory"], saved)
        v1.verify_summary(pdf, answer)
        with self.assertRaises(ValueError):
            v1.verify_summary(pdf, saved)

    def test_live_summary_cannot_pass_without_source_or_change_stats(self):
        with patch.object(v1, "ask_ollama") as request:
            with self.assertRaisesRegex(ValueError, "Full Backstory"):
                v1.run_fixture(SimpleNamespace(live_summary=True), v1.FIXTURES / "fighting-fred.md",
                               self.root, self.root / "test.log", output=self.root)
            request.assert_not_called()
        with self.assertRaises(ValueError):
            v1._validate_model_fields({"fields": {"backstory": "Story", "armor_class": 20}},
                                      {"backstory": "Source"})

    def test_v1_preserves_failed_candidate_and_keeps_normal_numbering(self):
        output = self.root / "v1"
        output.mkdir()
        fixture = v1.FIXTURES / "fighting-fred.md"
        args = SimpleNamespace(ollama_url="", model="", timeout=0, num_ctx=0)
        with patch.object(v1, "run_ollama", return_value={}):
            with TemporaryDirectory(dir=output) as workspace:
                with patch.object(v1, "assert_populated_fields", side_effect=ValueError("bad field")):
                    with self.assertRaisesRegex(ValueError, "bad field"):
                        v1.run_fixture(args, fixture, Path(workspace), self.root / "test.log", output=output)
            with TemporaryDirectory(dir=output) as workspace:
                valid = v1.run_fixture(args, fixture, Path(workspace), self.root / "test.log", output=output)
        self.assertEqual([valid], list(output.glob("*.pdf")))
        with v1.pdf.open(output / "failed" / valid.name) as document:
            self.assertTrue(any(w.field_name == "character_name" for w in document[0].widgets()))

    def test_modern_and_fancy_show_only_prepared_spells(self):
        for slug in ("wired-wizard", "fancy-feather"):
            data, note = v1.load_notes(v1.FIXTURES / f"{slug}.md")
            fields = v1.field_template({**data, "layout": "Default Modern"}, note)["fields"]
            names = [value for key, value in sorted(fields.items())
                     if re.fullmatch(r"spell_\d\d_name", key) and value]
            self.assertEqual(names, data["cantrips"] + data["prepared"], slug)
        data, note = v1.load_notes(v1.FIXTURES / "wired-wizard.md")
        prepared = [name for name, level, _, _ in v1.appendix_spells({**data, "layout": "Fancy Modern"}, note) if level]
        self.assertEqual(prepared, data["prepared"])
        self.assertEqual(len(set(prepared) - set(data["always_prepared"])), data["prepared_limit"])

    def test_extended_shows_prepared_then_unprepared_sections(self):
        data, note = v1.load_notes(v1.FIXTURES / "wired-wizard.md")
        spec = v1.appendix_spec(data, note)
        sections = next(page for page in spec["pages"] if page["kind"] == "spells")["sections"]
        headings = [section["heading"] for section in sections]
        self.assertEqual(headings, ["Cantrips", "Level 1 Spells", "Level 2 Spells", "Level 3 Spells", "Unprepared Spells"])
        listed = [name for section in sections[1:4] for name in section["spell_names"]]
        unlisted = [name for section in sections[4:] for name in section["spell_names"]]
        self.assertEqual(sorted(listed), sorted(data["prepared"]))
        self.assertEqual(sorted(unlisted), sorted(data["unprepared"]))

    def test_wired_extended_modern_render_keeps_unprepared_off_the_base_page(self):
        path, data, note = self.render("wired-wizard")
        v1.validate_pdf(path, data, note)
        with v1.pdf.open(path) as document:
            base = {w.field_value for page in range(2) for w in document[page].widgets()
                    if re.fullmatch(r"spell_\d\d_name", w.field_name) and w.field_value}
            appendix = " ".join(page.get_text() for page in document.pages(2))
            groups = {"cantrips": [], "prepared": [], "unprepared": []}
            for page in document.pages(2):
                group = None
                for widget in sorted(page.widgets(), key=lambda w: (w.rect.y0, w.rect.x0)):
                    value = widget.field_value or ""
                    if re.fullmatch(r"appendix_\d+_spell_\d+", widget.field_name):
                        self.assertIsNotNone(group, (page.number + 1, value))
                        groups[group].append(value)
                    elif value == "CANTRIPS":
                        group = "cantrips"
                    elif re.fullmatch(r"LEVEL \d+ SPELLS", value):
                        group = "prepared"
                    elif value == "UNPREPARED SPELLS":
                        group = "unprepared"
                    elif value.startswith(("DETAILED SPELLS", "LEVEL ", "UNPREPARED SPELLS", "CANTRIPS")):
                        self.assertEqual(value, "DETAILED SPELLS")
            for group, names in groups.items():
                self.assertCountEqual(names, data[group], group)
        self.assertEqual(base, set(data["cantrips"]) | set(data["prepared"]))
        for name in data["unprepared"]:
            self.assertIn(name, appendix)
