"""Generate editable Word fixture documents from the working templates."""
import json
from pathlib import Path
from xml.dom.minidom import parseString
from zipfile import ZipFile

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / ".agents/skills/create-dnd-character-sheets/assets/templates"
FIXTURE = ROOT / "tests/fixtures/word-warrior.json"
CAPTIONS = FIXTURE.with_name("complex-captions.json")
OUTPUT = ROOT / "output/test/character_notes"
DOCUMENT = "word/document.xml"


def write(p, value):
    """Carry font settings from placeholder text or an empty cell's paragraph mark."""
    doc = p.ownerDocument
    # Keep the font and size, without copying a label's bold or character style.
    fonts = {}
    for parent in p.childNodes:
        if parent.nodeName not in ("w:pPr", "w:r"):
            continue
        for props in parent.getElementsByTagName("w:rPr"):
            for item in props.childNodes:
                if item.nodeName in ("w:rFonts", "w:sz", "w:szCs"):
                    fonts[item.nodeName] = item.cloneNode(True)
        if parent.nodeName == "w:r" and parent.getElementsByTagName("w:t"):
            break
    for node in list(p.childNodes):
        if node.nodeName != "w:pPr":
            p.removeChild(node)
    run = p.appendChild(doc.createElement("w:r"))
    if fonts:
        props = run.appendChild(doc.createElement("w:rPr"))
        for key in ("w:rFonts", "w:sz", "w:szCs"):
            if key in fonts:
                props.appendChild(fonts[key])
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


def fits_cell(text, width, size):
    """Allow two wrapped lines in a compact row, reserving the cell margins."""
    line = ""
    count = 1
    for word in text.split():
        if pdf.get_text_length(word, fontsize=size) > width:
            return False
        trial = f"{line} {word}" if line else word
        if pdf.get_text_length(trial, fontsize=size) > width:
            count += 1
            line = word
        else:
            line = trial
    return count <= 2 and "\n" not in text


def rows(table, values):
    anchor = table.nextSibling
    headers = ["".join(t.firstChild.data for t in c.getElementsByTagName("w:t") if t.firstChild).strip()
               for c in table.getElementsByTagName("w:tr")[0].getElementsByTagName("w:tc")]
    spell = headers[0] == "Spell Level"
    title = {"Weapon": "Weapon notes", "Armor": "Armor notes"}.get(headers[0], "Table notes")
    details = []

    blank = table.getElementsByTagName("w:tr")[-1]
    # Cloned rows and paragraphs must not reuse the template's Word IDs.
    for node in [blank, *blank.getElementsByTagName("w:p")]:
        for key in ("w14:paraId", "w14:textId"):
            if node.hasAttribute(key):
                node.removeAttribute(key)
    for row in values:
        copy = table.insertBefore(blank.cloneNode(True), blank)
        label = row[1 if spell else 0]
        for cell, header, value in zip(copy.getElementsByTagName("w:tc"), headers, row, strict=True):
            width = int(cell.getElementsByTagName("w:tcW")[0].getAttribute("w:w")) / 20 - 12
            sizes = cell.getElementsByTagName("w:sz")
            size = int(sizes[0].getAttribute("w:val")) / 2 if sizes else 10
            if not fits_cell(value, width, size):
                marker = f"[{len(details) + 1}]"
                details.append(f"{marker} {label} — {header}: {value}")
                lead = value.partition(". ")[0]
                value = f"{lead} {marker}" if fits_cell(f"{lead} {marker}", width, size) else marker
            write(cell.getElementsByTagName("w:p")[0], value)
    table.removeChild(blank)
    if details:
        paragraph(anchor, "Spell notes" if spell else title, "Heading5")
        for text in details:
            paragraph(anchor, text)


def text_of(node):
    return "".join(t.firstChild.data for t in node.getElementsByTagName("w:t") if t.firstChild)


def notes(doc, data):
    p = list(doc.getElementsByTagName("w:p"))
    summary, weapons, armor, cantrips, prepared, unprepared = doc.getElementsByTagName("w:tbl")
    # Look paragraphs up by their template text, so added table columns don't move them.
    labels = [text_of(node).strip().rstrip(":").casefold() for node in p]

    def find(label, offset=0):
        return p[labels.index(label) + offset]

    write(p[0], f"{data['name']}\tLevel {data['level']}\t{data['class']}")
    paragraph(p[2], "I read every contract twice. I trust a witness who admits to forgetting a detail.")
    base = data["base"]
    scores = [a + b for a, b in zip(base, data["bonuses"], strict=True)]

    def stats(values):
        fields = [f"{key} {n}" for key, n in zip("STR DEX CON INT WIS CHA".split(), values, strict=True)]
        return "   ".join(fields[:3]) + "\n" + "   ".join(fields[3:])

    write(p[3], f"Class: {data['class']} {data['level']}\nRace: {data['species']}\nBackground: {data['background']}\nHit Die: 1d6   •   HP: 8/8\nFinal Ability Scores\n{stats(scores)}")
    write(p[4], f"Ability Score Calculation\nBase Ability Scores\n{stats(base)}\nClass / ancestry bonuses: None\nBackground: +2 INT, +1 WIS")
    paragraph(find("attacks & equipment"), "Proficiency +2    •    Initiative +4    •    Passive Perception 13    •    Speed 30 ft.")
    rows(weapons, [("Dagger (2)", "+4", "1d4 + 2", "Piercing", "20/60 ft.", "Finesse, light"),
                   ("Quarterstaff", "+1", "1d6 − 1", "Bludgeoning", "5 ft.", data.get("weapon_notes", "1d8 − 1 (2H)")),
                   ("Fire Bolt", "+5", "1d10", "Fire", "120 ft.", "Cantrip"),
                   ("Ray of Frost", "+5", "1d8", "Cold", "60 ft.", "Cantrip")])
    rows(armor, [("Unarmored", "10 + 2 DEX = 12", "Robe"),
                 ("Mage Armor", "13 + 2 DEX = 15", "8 hours")])
    write(find("equiptment"), "Equipment:")
    write(find("equiptment", 1), "Robe, spellbook, two daggers and a quarterstaff (arcane focus)\nPack: Scholar’s pack")
    write(find("equiptment", 2), "CP: 0   |   SP: 0   |   EP: 0   |   GP: 55   |   PP: 0")
    write(find("racial abilities", 1), "Medium dwarf   •   Speed 30 ft.   •   Poison resistance   •   Darkvision 120 ft.\nDwarven Toughness (+1 HP included)   •   Stonecunning (2 uses per long rest)")
    write(find("class features", 1), "Subclass: Begins at level 3\nSaves: INT +5, WIS +3   •   Skills: Arcana +5, Investigation +5\nSimple weapons   •   Armor training: None\nRitual Adept   •   Arcane Recovery (1 slot per long rest)")
    paragraph(find("cantrips"), "Intelligence   •   Save DC 13   •   Spell attack +5   •   Level 1 slots: 2/2")
    rows(cantrips, [("0", *spell[:5], "Wizard") for spell in data["cantrips"]])
    heading = find("unprepared spells")
    level_heading, = [node for node in p if text_of(node) == "Spell Level" and node.parentNode.nodeName == "w:body"]
    tables = [(level_heading, prepared, "1", data["prepared"])]
    if data.get("prepared_2"):
        # Repeat the blank heading and table for the next spell level.
        tables.append((duplicate(level_heading, heading), duplicate(prepared, heading), "2", data["prepared_2"]))
    for title, table, level, spells in tables:
        write(title, f"Level {level}")
        rows(table, [(level, *spell[:5], "Wizard") for spell in spells])
    if data["unprepared"]:
        write(heading, "Unprepared Spells")
        rows(unprepared, [("1", *spell[:4], "Ritual", "Wizard") for spell in data["unprepared"]])
    else:
        for node in (heading, unprepared):
            node.parentNode.removeChild(node)
    write(find("background features", 1), "Guard   •   Athletics +1, Perception +3   •   Dice set\nLanguages: Common, Dwarvish and Elvish")
    paragraph(find("full backstory"), "Alert (+2 initiative included). No magic items.")
    write(find("full backstory", 1), data["appearance"] + "\n\n" + data["story"])
    write(find("sources", 1), data["sources"])


def duplicate(template, anchor):
    copy = template.cloneNode(True)
    for node in [copy, *copy.getElementsByTagName("*")]:
        for key in ("w14:paraId", "w14:textId"):
            if node.hasAttribute(key):
                node.removeAttribute(key)
    return anchor.parentNode.insertBefore(copy, anchor)


def spell_block(anchor, templates, spell, group, level="1"):
    name, time, distance, duration, components, description = spell
    heading, table, detail, source = [duplicate(node, anchor) for node in templates]
    write(heading, name)
    heading.getElementsByTagName("w:pPr")[0].appendChild(anchor.ownerDocument.createElement("w:keepNext"))
    level = "0" if group == "cantrips" else level
    if group == "unprepared":
        components += " • Ritual"
    rows(table, [(level, name, time, distance, duration, components)])
    write(source, "Granted By: Wizard")
    write(detail, description or "Description:")
    if not description:
        for _ in range(3):
            paragraph(source, "")


def abilities(doc, data):
    body = doc.getElementsByTagName("w:body")[0]
    nodes = [node for node in body.childNodes if node.nodeName in ("w:p", "w:tbl")]
    headings = {"".join(t.firstChild.data for t in node.getElementsByTagName("w:t")
                        if t.firstChild).strip().rstrip(":").casefold(): node
                for node in nodes if node.nodeName == "w:p"}

    def after(heading):
        return nodes[nodes.index(headings[heading]) + 1]

    def spell_template(table):
        i = nodes.index(table)
        return nodes[i - 1], table, nodes[i + 1], nodes[i + 2]

    title = nodes[0]
    traits = after("racial abilities")
    proficiencies = after("class features")
    background = headings["background features"]
    details = after("background features")
    prepared, level = headings["prepared spells"], headings["level 1"]
    unprepared = headings["unprepared spells"]
    backstory = headings["full backstory"]
    cantrip_block, leveled_block, unprepared_block = map(spell_template, doc.getElementsByTagName("w:tbl"))
    write(title, data["name"] + " | Character Abilities")
    write(traits, "Dwarf | Medium, 30 ft.\n" + "\n".join(data["species_features"]))
    write(proficiencies, "Wizard | Level 1 | Subclass at level 3\nSaves: INT, WIS • Skills: Arcana, Investigation"
          "\nWeapons: Simple weapons • Armor training: None")
    for text in data["class_features"]:
        paragraph(background, text)
    for spell in data["cantrips"]:
        spell_block(prepared, cantrip_block, spell, "cantrips")
    for spell in data["prepared"]:
        spell_block(unprepared, leveled_block, spell, "prepared")
    if data.get("prepared_2"):
        write(duplicate(level, unprepared), "Level 2")
        for spell in data["prepared_2"]:
            spell_block(unprepared, leveled_block, spell, "prepared", "2")
    if data["unprepared"]:
        write(unprepared, "Unprepared Spells")
        for spell in data["unprepared"]:
            spell_block(backstory, unprepared_block, spell, "unprepared")
    else:
        for node in nodes[nodes.index(unprepared):nodes.index(backstory)]:
            body.removeChild(node)
    for node in (*cantrip_block, *leveled_block, *unprepared_block):
        if node.parentNode:
            body.removeChild(node)
    write(details, "Guard grants +2 Intelligence, +1 Wisdom, Athletics, Perception and dice set proficiency."
          "\nLanguages: Common, Dwarvish and Elvish")
    write(after("feats"), data["feat"])
    write(after("magic items"), "No magic items.")
    end = doc.getElementsByTagName("w:sectPr")[-1]
    paragraph(end, data["appearance"])
    paragraph(end, data["story"])
    paragraph(end, "Sources", "Heading2")
    paragraph(end, data["sources"])


def generate(output=OUTPUT, *, include_unprepared=True, captions=None, prepared_2=()):
    data = json.loads(FIXTURE.read_text())
    data["prepared_2"] = prepared_2
    if captions:
        data["story"] = data["story"].replace(data["name"], captions["name"])
        data["name"] = captions["name"]
        data["weapon_notes"] = captions["weapon_notes"]
        spell, = [row for row in data["prepared"] if row[0] == captions["spell"]]
        spell[1] = captions["casting_time"]
        spell[4] = captions["spell_notes"]
    if not include_unprepared:
        name = "Unprepared Practitioner"
        data["story"] = data["story"].replace(data["name"], name)
        data["name"] = name
        data["unprepared"] = []
    output.mkdir(parents=True, exist_ok=True)
    paths = []
    for kind, template, fill in [
        ("Notes", "Character Notes Template v4.docx", notes),
        ("Abilities", "Appendix Template Extended v3.docx", abilities),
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
