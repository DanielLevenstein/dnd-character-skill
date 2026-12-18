"""Generate editable Word fixture documents from the working templates."""
import json
from pathlib import Path
from xml.dom.minidom import parseString
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / ".agents/skills/create-dnd-character-sheets/assets/templates"
FIXTURE = ROOT / "tests/fixtures/word-warrior.json"
OUTPUT = ROOT / "output/test/character_notes"
DOCUMENT = "word/document.xml"


def write(p, value):
    """Keep the template paragraph style, replacing only its inline content."""
    doc = p.ownerDocument
    for node in list(p.childNodes):
        if node.nodeName != "w:pPr":
            p.removeChild(node)
    run = p.appendChild(doc.createElement("w:r"))
    for i, line in enumerate(value.split("\n")):
        if i:
            run.appendChild(doc.createElement("w:br"))
        for j, part in enumerate(line.split("\t")):
            if j:
                run.appendChild(doc.createElement("w:tab"))
            run.appendChild(doc.createElement("w:t")).appendChild(doc.createTextNode(part))


def paragraph(anchor, value, style=None, new_page=False):
    doc = anchor.ownerDocument
    p = doc.createElement("w:p")
    props = p.appendChild(doc.createElement("w:pPr"))
    if style:
        props.appendChild(doc.createElement("w:pStyle")).setAttribute("w:val", style)
    if new_page:
        props.appendChild(doc.createElement("w:pageBreakBefore"))
    write(p, value)
    anchor.parentNode.insertBefore(p, anchor)
    return p


def rows(table, values):
    blank = table.getElementsByTagName("w:tr")[-1]
    # Cloned rows and paragraphs must not reuse the template's Word IDs.
    for node in [blank, *blank.getElementsByTagName("w:p")]:
        for key in ("w14:paraId", "w14:textId"):
            if node.hasAttribute(key):
                node.removeAttribute(key)
    for row in values:
        copy = table.insertBefore(blank.cloneNode(True), blank)
        for cell, value in zip(copy.getElementsByTagName("w:tc"), row, strict=True):
            write(cell.getElementsByTagName("w:p")[0], value)
    table.removeChild(blank)


def notes(doc, data):
    p = list(doc.getElementsByTagName("w:p"))
    summary, weapons, armor, prepared, unprepared = doc.getElementsByTagName("w:tbl")
    write(p[0], f"{data['name']}\tLevel {data['level']}\t{data['class']}")
    paragraph(p[2], "I read every contract twice. I trust a witness who admits to forgetting a detail.")
    base = data["base"]
    scores = [a + b for a, b in zip(base, data["bonuses"], strict=True)]

    def stats(values):
        fields = [f"{key} {n}" for key, n in zip("STR DEX CON INT WIS CHA".split(), values, strict=True)]
        return "   ".join(fields[:3]) + "\n" + "   ".join(fields[3:])

    write(p[3], f"Class: {data['class']} {data['level']}\nRace: {data['species']}\nBackground: {data['background']}\nHit Die: 1d6   •   HP: 8/8\nFinal Ability Scores\n{stats(scores)}")
    write(p[4], f"Ability Score Calculation\nBase Ability Scores\n{stats(base)}\nClass / ancestry bonuses: None\nBackground: +2 INT, +1 WIS")
    paragraph(p[6], "Proficiency +2    •    Initiative +4    •    Passive Perception 13    •    Speed 30 ft.")
    rows(weapons, [("Dagger (2)", "+4", "1d4 + 2", "Piercing", "20/60 ft."),
                   ("Quarterstaff", "+1", "1d6 − 1", "Bludgeoning", "1d8 − 1 (2H)"),
                   ("Fire Bolt", "+5", "1d10", "Fire", "120 ft."),
                   ("Ray of Frost", "+5", "1d8", "Cold", "60 ft.")])
    rows(armor, [("Unarmored", "10 + 2 DEX = 12", "Robe"),
                 ("Mage Armor", "13 + 2 DEX = 15", "8 hours")])
    write(p[25], "Equipment:")
    write(p[26], "Robe, spellbook, two daggers and a quarterstaff (arcane focus)\nPack: Scholar’s pack")
    write(p[27], "CP: 0   |   SP: 0   |   EP: 0   |   GP: 55   |   PP: 0")
    write(p[31], "Medium dwarf   •   Speed 30 ft.   •   Poison resistance   •   Darkvision 120 ft.\nDwarven Toughness (+1 HP included)   •   Stonecunning (2 uses per long rest)")
    write(p[33], "Subclass: Begins at level 3\nSaves: INT +5, WIS +3   •   Skills: Arcana +5, Investigation +5\nSimple weapons   •   Armor training: None\nRitual Adept   •   Arcane Recovery (1 slot per long rest)")
    write(p[35], "Cantrips and Prepared Spells")
    paragraph(p[35], "Intelligence   •   Save DC 13   •   Spell attack +5   •   Level 1 slots: 2/2")
    rows(prepared, [("0" if group == "cantrips" else "1", *spell[:5])
                    for group in ("cantrips", "prepared") for spell in data[group]])
    if data["unprepared"]:
        write(p[48], "Unprepared Spells")
        rows(unprepared, [("1", *spell[:4], "Ritual") for spell in data["unprepared"]])
    else:
        for node in (p[48], unprepared):
            node.parentNode.removeChild(node)
    write(p[62], "Guard   •   Athletics +1, Perception +3   •   Dice set\nLanguages: Common, Dwarvish and Elvish")
    paragraph(p[64], "Alert (+2 initiative included). No magic items.")
    write(p[65], data["appearance"] + "\n\n" + data["story"])
    write(p[67], data["sources"])


def duplicate(template, anchor):
    copy = template.cloneNode(True)
    for node in [copy, *copy.getElementsByTagName("*")]:
        for key in ("w14:paraId", "w14:textId"):
            if node.hasAttribute(key):
                node.removeAttribute(key)
    return anchor.parentNode.insertBefore(copy, anchor)


def spell_block(anchor, templates, spell, group):
    name, time, distance, duration, components, description = spell
    heading, table, source = [duplicate(node, anchor) for node in templates]
    write(heading, name)
    heading.getElementsByTagName("w:pPr")[0].appendChild(anchor.ownerDocument.createElement("w:keepNext"))
    level = "0" if group == "cantrips" else "1"
    if group == "unprepared":
        components += " • Ritual"
    rows(table, [(level, name, time, distance, duration, components)])
    write(source, "Granted By: Wizard")
    paragraph(anchor, description)


def abilities(doc, data):
    body = doc.getElementsByTagName("w:body")[0]
    # Only top-level paragraphs are section anchors. Table cells have their own paragraphs.
    (title, racial, traits, features, proficiencies, spells, cantrips, cantrip_name,
     cantrip_source, prepared, level, spell_name, spell_source, unprepared,
     page_break, background, details, feats, backstory) = [
        node for node in body.childNodes if node.nodeName == "w:p"
    ]
    cantrip_table, level_table = doc.getElementsByTagName("w:tbl")
    cantrip_block = (cantrip_name, cantrip_table, cantrip_source)
    leveled_block = (spell_name, level_table, spell_source)
    write(title, data["name"] + " | Character Abilities")
    write(traits, "Dwarf | Medium, 30 ft.\n" + "\n".join(data["species_features"]))
    write(proficiencies, "Wizard | Level 1 | Subclass at level 3\nSaves: INT, WIS • Skills: Arcana, Investigation"
          "\nWeapons: Simple weapons • Armor training: None")
    for text in data["class_features"]:
        paragraph(spells, text)
    for spell in data["cantrips"]:
        spell_block(prepared, cantrip_block, spell, "cantrips")
    for spell in data["prepared"]:
        spell_block(unprepared, leveled_block, spell, "prepared")
    if data["unprepared"]:
        write(unprepared, "Unprepared Spells")
        duplicate(level, page_break)
        for spell in data["unprepared"]:
            spell_block(page_break, leveled_block, spell, "unprepared")
    else:
        body.removeChild(unprepared)
    for node in (*cantrip_block, *leveled_block):
        body.removeChild(node)
    write(details, "Guard grants +2 Intelligence, +1 Wisdom, Athletics, Perception and dice set proficiency."
          "\nLanguages: Common, Dwarvish and Elvish")
    paragraph(backstory, data["feat"] + " No magic items.")
    end = doc.getElementsByTagName("w:sectPr")[-1]
    paragraph(end, data["appearance"])
    paragraph(end, data["story"])
    paragraph(end, "Sources", "Heading2")
    paragraph(end, data["sources"])


def generate(output=OUTPUT, *, include_unprepared=True):
    data = json.loads(FIXTURE.read_text())
    if not include_unprepared:
        name = "Unprepared Practitioner"
        data["story"] = data["story"].replace(data["name"], name)
        data["name"] = name
        data["unprepared"] = []
    output.mkdir(parents=True, exist_ok=True)
    paths = []
    for kind, template, fill in [
        ("Notes", "Character Notes Template v3.docx", notes),
        ("Abilities", "Appendix Template Extended v2.docx", abilities),
    ]:
        path = output / f"{data['name']} Character {kind}.docx"
        with ZipFile(TEMPLATES / template) as source:
            doc = parseString(source.read(DOCUMENT))
            fill(doc, data)
            with ZipFile(path, "w") as target:
                for entry in source.infolist():
                    content = doc.toxml(encoding="UTF-8") if entry.filename == DOCUMENT else source.read(entry)
                    target.writestr(entry, content)
        paths.append(path)
    return paths


if __name__ == "__main__":
    for path in generate():
        print(path)
