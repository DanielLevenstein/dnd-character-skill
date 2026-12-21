"""Replay the New Light UAT export in a disposable player project."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

import fixture_population as export
import sheet_versions as versions


class NewYearUAT(unittest.TestCase):
    def test_menu_replies(self):
        for prior, reply, expected in [
            ("", "Fancy", "Fancy Modern"),
            ("", "Dynamic", "Dynamic Modern"),
            ("New Year New Life", "Fancy", "Fancy Modern"),
            ("New Year New Life", "Dynamic", "Dynamic Modern"),
            ("Default Modern", "Fancy Classic", "Fancy Classic"),
            ("Default Modern", "Dynamic Classic", "Dynamic Classic"),
            ("Default Classic", "Dynamic", "Dynamic Classic"),
            ("Dynamic Modern", "Fancy", "Fancy Modern"),
            ("Fancy Classic", "Dynamic Modern", "Dynamic Modern"),
        ]:
            with self.subTest(prior=prior, reply=reply):
                data = {"name": "New Light", "edition": 2014, "layout": prior}
                line = export.fill_base_sheet.record_appendix_choice(data, reply)
                self.assertEqual(line, f"Recorded: {expected} (PDF)")
                self.assertEqual(data, {"name": "New Light", "edition": 2014, "layout": expected})

    def test_failed_continuation_then_corrected_export(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        root = Path(work.name).resolve()
        evidence = export.ROOT / "docs/bugs/evidence/new-light-fancy"
        data, note = export.load_notes(evidence / "new-light.md")
        fields = export.field_template(data, note)["fields"]
        base = root / "base.pdf"
        export.fill("Modern", {k: v for k, v in fields.items() if v is not None}, base, casting=True)
        inputs = (evidence / "appendix.json").read_text()
        data.update(json.loads(inputs))
        character = "New Light"
        name = "New Light - Fancy Modern.pdf"
        folder = root / "output/character_sheets/drafts"
        folder.mkdir(parents=True)
        earlier = folder / "New Light - New Life.pdf"
        earlier.write_bytes(b"prior layout")
        current = folder.parent / name
        current.write_bytes(base.read_bytes())
        notes = root / "output/character_notes/New Light.md"
        notes.parent.mkdir()
        notes.write_text(note)

        def attempt(render):
            state = versions.inspect(root, name, character)
            return versions.render_draft(root, name, state["baseline"], render,
                                         lambda saved: export.validate_pdf(saved, data, note),
                                         inputs=inputs, character=character,
                                         field_map={"layout": data["layout"], "fields": fields,
                                                    "appendix": json.loads(inputs)})

        def correct(path):
            self.assertEqual(current.read_bytes(), base.read_bytes())
            export.render_fancy(data, note, base, path)

        def broken(path):
            correct(path)
            with export.pdf.open(path) as doc:
                page = doc[5]
                column = next(w for w in page.widgets() if export.is_fancy_column(w.field_name))
                column.field_value = " "
                column.update()
                doc.saveIncr()

        with self.assertRaisesRegex(ValueError, "Longstrider"):
            attempt(broken)
        first = folder / "New Light - Fancy Modern_1.pdf"
        original = first.read_bytes()
        report = (notes.parent / "drafts/failed" / (first.stem + ".md")).read_text()
        first_map = folder / ".fields" / (first.stem + ".json")
        original_map = first_map.read_bytes()
        self.assertEqual(json.loads(original_map)["fields"], fields)
        self.assertFalse((notes.parent / "drafts" / (first.stem + ".md")).exists())
        for value in (note, inputs, "Longstrider", first_map.name):
            self.assertIn(value, report)
        self.assertEqual(current.read_bytes(), base.read_bytes())
        # Without the backstory page the broken continuation is last. Removing
        # that continuation entirely must also fail even though the base lists all spells.
        no_story = note.split("## Full Backstory")[0] + "## Full Backstory\nNo backstory\n"
        for count in (6, 5):
            truncated = root / f"missing-spells-{count}.pdf"
            with export.pdf.open(first) as doc:
                doc.select(list(range(count)))
                doc.save(truncated)
            with self.subTest(pages=count), self.assertRaisesRegex(ValueError, "Longstrider"):
                export.validate_pdf(truncated, data, no_story)
        result = attempt(correct)
        second = Path(result["draft"])
        self.assertEqual(second.name, "New Light - Fancy Modern_2.pdf")
        self.assertEqual(current.read_bytes(), base.read_bytes())
        with export.pdf.open(second) as doc:
            self.assertEqual(len(doc), 7)
            names = set()
            columns = []
            for page in list(doc)[2:]:
                footer = page.get_text(clip=export.pdf.Rect(0, page.rect.height-48, page.rect.width, page.rect.height))
                self.assertEqual(footer.split()[-1], str(page.number+1))
                if page.number not in (3, 4, 5):
                    continue
                for w in page.widgets():
                    self.assertNotIn(w.field_name, names)
                    names.add(w.field_name)
                    key = export.fancy_template_key(w.field_name)
                    if export.is_fancy_column(key):
                        columns.append(w.field_value or "")
                    else:
                        value = (w.field_value or "").strip()
                        self.assertEqual(export.normalized(value), export.normalized(page.get_textbox(w.rect)))
                        if page.number == 5:
                            expected = {"Left_Title": "Level 1", "Right_Title": "",
                                        "Heading": "Detailed Spells (continued)",
                                        "CastingSummary": "New Light  |  Druid 2",
                                        "CastingAbility": "Wisdom", "CastingDC": "13",
                                        "CastingAttack": "+5", "CastingSlots": "L1: 3"}
                            self.assertEqual(value, expected[key.removeprefix("Appendix_SpellContinuation_")])
            spells = export.appendix_spells(data, note)
            self.assertEqual(len(spells), 13)
            for spell, *_ in spells:
                self.assertEqual("\n".join(columns).splitlines().count(spell), 1, spell)
        versions.show(root, name, second.name, result["baseline"], character)
        self.assertEqual(current.read_bytes(), second.read_bytes())
        self.assertEqual(first_map.read_bytes(), original_map)
        self.assertTrue(Path(result["fields"]).is_file())
        self.assertEqual(earlier.read_bytes(), b"prior layout")
        self.assertEqual(first.read_bytes(), original)
        with export.pdf.open(first) as doc:
            self.assertEqual(len(doc), 7)
        with export.pdf.open(second) as doc:
            page = doc[5]
            column = next(w for w in page.widgets() if export.is_fancy_column(w.field_name))
            column.field_value = "Edited independently"
            column.update()
            doc.save(root / "edit.pdf")
        with export.pdf.open(root / "edit.pdf") as doc:
            self.assertEqual([w.field_value for p in list(doc)[3:6] for w in p.widgets()
                              if export.is_fancy_column(w.field_name)][:5],
                             columns[:4] + ["Edited independently"])
