"""Save the notes once: the JSON, totals, names, manual edits and private notes follow."""
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / ".agents/skills/create-dnd-character-sheets/scripts"
sys.path.insert(0, str(SCRIPTS))
import save_character as save  # noqa: E402
import sheet_versions as sheets  # noqa: E402
from private_notes import check_private_notes, check_sheet  # noqa: E402

SPELL = """##### {name}
Spell level: {level}
Source: Test source
Granted by: {granted}

Evocation | Action | 60 feet | V, S | Instantaneous
Placeholder rules text for {name}.

"""


def spell(name, level="1", granted="Wizard"):
    return SPELL.format(name=name, level=level, granted=granted)


class SaveCharacterTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "output/character_notes"

    def run_script(self, script, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)], capture_output=True, text=True)

    def save(self, *args, code=0):
        result = self.run_script("save_character.py", *args)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def new(self, name=None):
        self.save("--new", self.root)
        path = self.folder / "Unnamed Character.md"
        if name:
            self.save(path, "--rename", name)
            path = self.folder / f"{name}.md"
        return path

    def edit(self, path, **lines):
        text = path.read_text()
        for label, value in lines.items():
            label = label.replace("_", " ")
            text, count = re.subn(rf"^{label}:.*", f"{label}: {value}", text, flags=re.M)
            self.assertEqual(count, 1, label)
        path.write_text(text)

    def under(self, path, heading, text):
        note = path.read_text()
        self.assertEqual(note.count(heading + "\n"), 1)
        path.write_text(note.replace(heading + "\n", f"{heading}\n{text}\n"))

    def data(self, path):
        return json.loads((path.parent / ".json" / f"{path.stem}.json").read_text())

    def wizard(self):
        path = self.new("Wizard")
        self.edit(path, Class="Wizard 3 (Evoker)", Race="Human", Background="Sage", Hit_Die="d6", Current_layout="Default Modern")
        self.under(path, "#### Cantrips", spell("Fire Bolt", "Cantrip"))
        self.under(path, "### Prepared Spells", "#### Level 1\n\n" + spell("Magic Missile")
                   + spell("Shield", granted="Magic Initiate, always prepared"))
        self.under(path, "### Unprepared Spells", "#### Level 1\n\n" + spell("Mage Armor"))
        return path

    def test_template_examples_are_not_choices(self):
        data = self.data(self.new())
        self.assertIsNone(data["name"])
        for key in ("gear", "gp", "attacks", "cls", "species"):
            self.assertIsNone(data[key], key)
        self.assertEqual(data["cantrips"] + data["prepared"] + data["unprepared"], [])

    def test_unnamed_character_keeps_choices_when_named(self):
        path = self.new()
        self.edit(path, Class="Ranger 5")
        self.save(path)
        path.write_text(path.read_text().replace("# Unnamed Character", "# Rowan", 1))
        self.save(path)
        rowan = self.folder / "Rowan.md"
        self.assertEqual([self.data(rowan)[key] for key in ("name", "cls", "level", "pb")], ["Rowan", "Ranger", 5, 3])
        self.assertTrue(path.read_text().startswith("# Unnamed Character\n"))
        for notes in (path, rowan):
            self.assertIn("- **Recorded** Unnamed Character was named Rowan.", notes.read_text())
        # The placeholder that was named is not offered again.
        self.assertNotIn("Other unnamed", self.save("--new", self.root))
        self.assertIn("Unnamed Character 2.md", self.save("--new", self.root))

    def test_rename_keeps_the_original_and_refuses_a_collision(self):
        rowan = self.new("Rowan")
        before = (rowan.parent / ".json/Rowan.json").read_bytes()
        self.save(rowan, "--rename", "Robin")
        robin = self.folder / "Robin.md"
        self.edit(robin, Background="Guide")
        self.save(robin)
        self.assertEqual((rowan.parent / ".json/Rowan.json").read_bytes(), before)
        for notes in (rowan, robin):
            self.assertEqual(notes.read_text().count("Rowan was renamed to Robin."), 1)
        self.assertIn("already exists", self.save(rowan, "--rename", "Robin", code=1))
        self.assertIn("filename", self.save(rowan, "--rename", "../Robin", code=1))

    def test_level_change_recalculates(self):
        path = self.new("Rowan")
        self.edit(path, Class="Ranger 5", Hit_Die="d10")
        self.save(path)
        self.assertEqual(self.data(path)["hit_dice_total"], "5d10")
        self.edit(path, Class="Ranger 3 (Hunter)")
        self.save(path)
        data = self.data(path)
        self.assertEqual([data["pb"], data["hit_dice_total"], data["sub"]], [2, "3d10", "Hunter"])

    def test_weapon_reaches_the_attacks_and_follows_the_scores(self):
        path = self.new("Robin")
        self.edit(path, Class="Ranger 3")
        self.under(path, "#### Weapons", "##### Longbow\nRanged | Pending | 1d8 Piercing | 150/600 ft. | Heavy\n")
        self.save(path)
        self.assertEqual(self.data(path)["attacks"][0][0], "Longbow")
        self.edit(path, Base_Ability_Scores="Str 10, Dex 15, Con 13, Int 8, Wis 14, Cha 12", Class_Bonuses="None",
                  Ancestry_Bonuses="None", Background_Bonuses="Dex +2 (Guide background); Wis +1 (Guide background)")
        self.assertIn("calculates as +5", self.save(path, code=1))
        self.assertEqual(self.data(path)["scores"], [10, 17, 13, 8, 15, 12])
        self.assertEqual(self.data(path)["attacks"][0][:3], ["Longbow", "+5", "1d8+3 piercing"])
        path.write_text(path.read_text().replace("| Pending | 1d8", "| +5 to hit | 1d8"))
        self.save(path)
        path.write_text(re.sub(r"##### Longbow\n.*\n", "", path.read_text()))
        self.save(path)
        self.assertIsNone(self.data(path)["attacks"])

    def test_finesse_weapon_uses_the_better_ability(self):
        scores = {"Base_Ability_Scores": "Str 8, Dex 14, Con 13, Int 15, Wis 12, Cha 10", "Class_Bonuses": "None",
                  "Ancestry_Bonuses": "None", "Background_Bonuses": "None"}
        for name, saves in (("Together", [scores]), ("Later", [{}, scores])):
            with self.subTest(name):
                path = self.new(name)
                self.edit(path, Class="Wizard 1")
                self.under(path, "#### Weapons", "##### Dagger\nMelee | +4 to hit | 1d4+2 Piercing | 20/60 ft. | Finesse\n")
                for lines in saves:
                    self.edit(path, **lines)
                    self.save(path)
                self.assertEqual(self.data(path)["attacks"][0][:3], ["Dagger", "+4", "1d4+2 piercing"])

    def test_weapon_without_damage_is_kept_and_reported(self):
        path = self.new("Robin")
        self.under(path, "#### Weapons", "##### Longbow\n")
        self.assertIn("Longbow needs its damage", self.save(path, code=1))
        self.assertEqual(self.data(path)["attacks"][0][0], "Longbow")

    def test_manual_json_edits_survive(self):
        path = self.new("Robin")
        self.edit(path, Class="Ranger 3")
        self.save(path)
        file = path.parent / ".json/Robin.json"
        data = self.data(path)
        data.update(current_hp=9, langs="Common, Elvish", level=4)
        file.write_text(json.dumps(data))
        self.assertIn("level is 4 in the JSON but 3 in the notes", self.save(path, code=1))
        self.assertEqual([self.data(path)[key] for key in ("current_hp", "langs", "level")], [9, "Common, Elvish", 4])
        self.edit(path, Class="Ranger 4")
        self.save(path)

    def test_manual_notes_edits_include_zero_and_cleared_values(self):
        path = self.new("Robin")
        self.edit(path, Race="Human")
        path.write_text(path.read_text().replace("GP: |", "GP: 12 |"))
        self.save(path)
        self.assertEqual(self.data(path)["gp"], 12)
        self.edit(path, Race="")
        path.write_text(path.read_text().replace("GP: 12 |", "GP: 0 |"))
        self.save(path)
        self.assertEqual([self.data(path)["gp"], self.data(path)["species"]], [0, None])

    def test_special_weapon_rule_is_kept(self):
        path = self.new("Robin")
        self.under(path, "#### Weapons", "##### Longbow\nRanged | Pending | 1d8 Piercing | 150/600 ft.\n")
        self.save(path)
        data = self.data(path)
        data["calculation_inputs"]["attack_profiles"][0]["ability"] = "wisdom"
        (path.parent / ".json/Robin.json").write_text(json.dumps(data))
        self.save(path)
        self.assertEqual(self.data(path)["calculation_inputs"]["attack_profiles"][0]["ability"], "wisdom")

    def test_older_character_keeps_recorded_totals(self):
        source = ROOT / "tests/fixtures/character_notes/v1"
        (self.folder / ".json").mkdir(parents=True)
        path = self.folder / "wired-wizard.md"
        path.write_text((source / "wired-wizard.md").read_text())
        original = json.loads((source / ".json/wired-wizard.json").read_text())
        (self.folder / ".json/wired-wizard.json").write_text(json.dumps(original))
        self.save(path)
        saved = self.data(path)
        saved.pop(save.SNAPSHOT)
        self.assertEqual(saved, original)

    def test_spells_come_from_the_notes_and_reach_the_sheet(self):
        path = self.wizard()
        self.save(path)
        data = self.data(path)
        self.assertEqual([data[key] for key in ("cantrips", "prepared", "always_prepared", "unprepared")],
                         [["Fire Bolt"], ["Magic Missile", "Shield"], ["Shield"], ["Mage Armor"]])
        # Swap a spell in the notes only. Exporting before saving stops, and saving fixes it.
        note = path.read_text()
        path.write_text(note.replace("##### Magic Missile", "##### X").replace("##### Mage Armor", "##### Magic Missile")
                        .replace("##### X", "##### Mage Armor"))
        fields, sheet = self.root / "fields.json", self.root / "sheet.pdf"
        stopped = self.run_script("fill_base_sheet.py", path, "--field-template", fields)
        self.assertNotEqual(stopped.returncode, 0)
        self.assertIn("Run save_character.py", stopped.stderr)
        self.save(path)
        for args in (("--field-template", fields), (sheet, "--fields", fields)):
            result = self.run_script("fill_base_sheet.py", path, *args)
            self.assertEqual(result.returncode, 0, result.stderr)
        with pdf.open(sheet) as document:
            shown = {widget.field_value for page in document for widget in page.widgets()}
        self.assertIn("Mage Armor", shown)
        self.assertNotIn("Magic Missile", shown)

    def test_missing_casting_ability_cannot_drop_every_spell(self):
        path = self.wizard()
        self.edit(path, Class="Fighter 3 (Eldritch Knight)")
        self.assertIn("no casting ability", self.save(path, code=1))
        stopped = self.run_script("fill_base_sheet.py", path, "--check-spells")
        self.assertIn("leaves out every spell", stopped.stderr)

    def test_private_note_never_reaches_a_sheet(self):
        secret = "Uses Wisdom because the DM approved the heirloom. Ask about the curse later on."
        path = self.wizard()
        self.save(path, "--private-note", secret)
        self.assertEqual(self.data(path)["private_notes"], [secret])
        self.assertNotIn("heirloom", path.read_text())
        fields, sheet = self.root / "fields.json", self.root / "sheet.pdf"
        self.run_script("fill_base_sheet.py", path, "--field-template", fields)
        clean = self.run_script("fill_base_sheet.py", path, sheet, "--fields", fields)
        self.assertEqual(clean.returncode, 0, clean.stderr)
        check_sheet(path, sheet)
        draft = json.loads(fields.read_text())
        draft["fields"]["backstory"] = "Ask about the CURSE\nlater on"
        fields.write_text(json.dumps(draft))
        leaked = self.run_script("fill_base_sheet.py", path, self.root / "leak.pdf", "--fields", fields)
        self.assertIn("private note", leaked.stderr)
        self.assertFalse((self.root / "leak.pdf").exists())

    def test_private_note_blocks_review_and_publication(self):
        path = self.new("Bob")
        self.save(path, "--private-note", "The DM will reveal the patron soon")

        def render(text):
            def write(target):
                with ZipFile(target, "w") as archive:
                    archive.writestr("word/document.xml", f"<w:p><w:t>{text}</w:t></w:p>")
            return write

        maps = {"layout": "Custom", "fields": {}}
        leak = render("The DM will </w:t><w:t>reveal the patron soon")
        with self.assertRaisesRegex(ValueError, "private note"):
            sheets.render_draft(self.root, "Bob.docx", sheets.inspect(self.root, "Bob.docx")["baseline"], leak,
                                lambda _: True, inputs="x", field_map=maps)
        source = self.root / "manual.docx"
        leak(source)
        saved = sheets.draft(self.root, "Bob.docx", source, sheets.inspect(self.root, "Bob.docx")["baseline"], field_map=maps)
        with self.assertRaisesRegex(ValueError, "private note"):
            sheets.show(self.root, "Bob.docx", Path(saved["draft"]).name, saved["baseline"])
        self.assertFalse((self.root / "output/character_sheets/Bob.docx").exists())
        clean = sheets.render_draft(self.root, "Bob.docx", sheets.inspect(self.root, "Bob.docx")["baseline"],
                                    render("Bob the Bard"), lambda _: True, inputs="x", field_map=maps)
        sheets.show(self.root, "Bob.docx", Path(clean["draft"]).name, clean["baseline"])

    def test_multiclass_levels_add_up(self):
        path = self.new("Mix")
        for line, expected in (
            ("Fighter 5 / Wizard 3", ["Fighter / Wizard", None, 8, 3, [5, 3]]),
            ("Fighter 5 (Champion), Wizard 4 (Evoker)", ["Fighter / Wizard", "Champion / Evoker", 9, 4, [5, 4]]),
            ("Fighter 5 (Champion)", ["Fighter", "Champion", 5, 3, None]),
            ("Ranger 5 (Subclass pending)", ["Ranger", None, 5, 3, None]),
        ):
            self.edit(path, Class=line)
            self.save(path)
            data = self.data(path)
            self.assertEqual([data["cls"], data["sub"], data["level"], data["pb"], data["calculation_inputs"]["class_levels"]],
                             expected)
        for line in ("Ranger, level 3, Hunter", "Ranger 3 Hunter"):
            self.edit(path, Class=line)
            self.save(path)
            self.assertEqual([self.data(path)[key] for key in ("cls", "level", "sub")], ["Ranger", 3, "Hunter"])
        self.edit(path, Class="Ranger")
        self.save(path)
        self.assertEqual([self.data(path)[key] for key in ("cls", "level", "sub")], ["Ranger", None, None])
        self.edit(path, Class="three levels of Ranger")
        self.assertIn("should look like", self.save(path, code=1))

    def test_weapon_edits_in_the_notes_reach_the_attack(self):
        path = self.new("Robin")
        self.edit(path, Class="Ranger 3", Base_Ability_Scores="Str 10, Dex 16, Con 13, Int 8, Wis 14, Cha 12",
                  Class_Bonuses="None", Ancestry_Bonuses="None", Background_Bonuses="None")
        row = "Ranged | +5 to hit | 1d8+3 Piercing | 150/600 ft. | Heavy"
        self.under(path, "#### Weapons", f"##### Longbow\n{row}\n")
        self.save(path)
        for new, attack in (
            ("Ranged | +5 to hit | 1d10+3 Piercing | 150/600 ft. | Heavy", ["Longbow", "+5", "1d10+3 piercing", "150/600 ft.; Heavy"]),
            ("Ranged | +5 to hit | 1d10+3 Fire | 150/600 ft. | Heavy", ["Longbow", "+5", "1d10+3 fire", "150/600 ft.; Heavy"]),
            ("Ranged | +5 to hit | 1d10+3 Fire | 80/320 ft. | Heavy", ["Longbow", "+5", "1d10+3 fire", "80/320 ft.; Heavy"]),
        ):
            path.write_text(path.read_text().replace(row, new))
            row = new
            stopped = self.run_script("fill_base_sheet.py", path, "--check-spells")
            self.assertIn("Run save_character.py", stopped.stderr)
            self.save(path)
            self.assertEqual(self.data(path)["attacks"], [attack])
        path.write_text(path.read_text().replace("1d10+3 Fire", "1d10+5 Fire"))
        self.assertIn("calculates as +5, 1d10+3 fire", self.save(path, code=1))
        # Damage edited by hand in the JSON and then in the notes: neither is dropped silently.
        data = self.data(path)
        data["calculation_inputs"]["attack_profiles"][0]["dice"] = "2d6"
        (path.parent / ".json/Robin.json").write_text(json.dumps(data))
        path.write_text(path.read_text().replace("1d10+5 Fire", "1d12+3 Fire"))
        for _ in range(2):
            self.assertIn("2d6 fire in the JSON", self.save(path, code=1))

    def test_no_ability_increases_is_a_confirmed_answer(self):
        path = self.new("Robin")
        self.edit(path, Base_Ability_Scores="Str 10, Dex 16, Con 13, Int 8, Wis 14, Cha 12")
        self.save(path)
        self.assertEqual(self.data(path)["scores"], [None] * 6)
        self.edit(path, Class_Bonuses="None", Ancestry_Bonuses="None", Background_Bonuses="None (custom)")
        self.save(path)
        self.assertEqual(self.data(path)["scores"], [10, 16, 13, 8, 14, 12])

    def test_pending_with_a_reason_is_still_pending(self):
        path = self.new("Robin")
        self.edit(path, Race="Pending (asked player)", Class="Pending, choosing between two")
        self.save(path)
        self.assertEqual([self.data(path)[key] for key in ("species", "cls")], [None, None])

    def test_older_spellbook_heading_is_the_unprepared_group(self):
        path = self.wizard()
        path.write_text(path.read_text().replace("### Unprepared Spells", "### Spellbook (not prepared)"))
        self.save(path)
        self.assertEqual(self.data(path)["unprepared"], ["Mage Armor"])

    def test_existing_characters_can_save_and_export(self):
        source = ROOT / "tests/fixtures/character_notes/v1"
        for name in ("barbra-bard", "fighting-fred", "new-light"):
            with self.subTest(name):
                (self.folder / ".json").mkdir(parents=True, exist_ok=True)
                path = self.folder / f"{name}.md"
                path.write_text((source / f"{name}.md").read_text())
                (self.folder / f".json/{name}.json").write_text((source / f".json/{name}.json").read_text())
                before = self.data(path)
                self.save(path)
                self.assertEqual(self.data(path)["gear"], before["gear"])
                result = self.run_script("fill_base_sheet.py", path, "--field-template", self.root / f"{name}.json")
                self.assertEqual(result.returncode, 0, result.stderr)
        # A later edit to the notes still wins over the older JSON wording.
        path.write_text(re.sub(r"^Leather armor, shield, sickle.*", "Leather armor", path.read_text(), flags=re.M))
        self.save(path)
        self.assertEqual(self.data(path)["gear"], "Leather armor")

    def test_word_publication_enforces_the_spell_check(self):
        path = self.wizard()
        self.save(path)
        data = self.data(path)
        data["prepared"].remove("Magic Missile")
        (path.parent / ".json/Wizard.json").write_text(json.dumps(data))

        def write(target):
            with ZipFile(target, "w") as archive:
                archive.writestr("word/document.xml", "<w:p>Wizard</w:p>")

        with self.assertRaisesRegex(ValueError, "notes and JSON differ"):
            sheets.render_draft(self.root, "Wizard.docx", sheets.inspect(self.root, "Wizard.docx")["baseline"], write,
                                lambda _: True, inputs="x", field_map={"layout": "Custom", "fields": {}})

    def test_short_private_note_is_reported_and_does_not_block(self):
        path = self.new("Bob")
        self.assertIn("too short", self.save(path, "--private-note", "Dexterity", code=1))
        check_private_notes(self.data(path), ["Dexterity 17"])

    def test_weapon_that_differs_at_the_first_save_stays_reported(self):
        path = self.new("Robin")
        self.edit(path, Class="Ranger 3", Base_Ability_Scores="Str 10, Dex 16, Con 13, Int 8, Wis 14, Cha 12",
                  Class_Bonuses="None", Ancestry_Bonuses="None", Background_Bonuses="None")
        row = "Ranged | +5 to hit | 1d8+3 Piercing | 150/600 ft."
        self.under(path, "#### Weapons", f"##### Longbow\n{row}\n")
        self.save(path)
        file, new = path.parent / ".json/Robin.json", "Ranged | +5 to hit | 1d10+3 Slashing | 80/320 ft."
        first = self.data(path)
        first.pop(save.SNAPSHOT)
        file.write_text(json.dumps(first))
        original = path.read_text()
        path.write_text(original.replace("150/600", "80/320"))
        self.assertIn("details differ", self.save(path))  # Only wording: said once, then settled.
        self.assertNotIn("details differ", self.save(path))
        file.write_text(json.dumps(first))
        path.write_text(original.replace(row, new))
        for _ in range(3):
            self.assertIn("1d8 piercing in the JSON", self.save(path, code=1))
            self.assertIn("Run save_character.py", self.run_script("fill_base_sheet.py", path, "--check-spells").stderr)
        data = self.data(path)
        data["calculation_inputs"]["attack_profiles"][0].update(dice="1d10", damage_type="slashing", notes="80/320 ft.")
        file.write_text(json.dumps(data))
        self.save(path)
        self.assertEqual(self.data(path)["attacks"], [["Longbow", "+5", "1d10+3 slashing", "80/320 ft."]])
        path.write_text(path.read_text().replace("1d10+3 Slashing", "Pending"))
        self.assertIn("needs its damage", self.save(path, code=1))
        self.assertIsNone(self.data(path)["attacks"][0][2])

    def test_every_older_sample_saves(self):
        source = ROOT / "tests/fixtures/character_notes/v1"
        (self.folder / ".json").mkdir(parents=True)
        for notes in sorted(source.glob("*.md")):
            with self.subTest(notes.stem):
                path = self.folder / notes.name
                path.write_text(notes.read_text())
                companion = source / f".json/{notes.stem}.json"
                (self.folder / ".json" / companion.name).write_text(companion.read_text())
                attacks = self.data(path).get("attacks")
                self.save(path)
                self.save(path)
                self.assertEqual(self.data(path).get("attacks"), attacks)

    def test_saving_works_without_pymupdf(self):
        path = self.new("Bob")
        self.edit(path, Class="Bard 2")
        result = subprocess.run([sys.executable, "-S", str(SCRIPTS / "save_character.py"), str(path)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.data(path)["pb"], 2)

    def test_private_note_check_ignores_unrelated_text(self):
        check_private_notes({"private_notes": ["Longbow uses Dexterity here"]}, ["Longbow", "Dexterity 17"])
        check_private_notes({}, ["anything"])


if __name__ == "__main__":
    unittest.main()
