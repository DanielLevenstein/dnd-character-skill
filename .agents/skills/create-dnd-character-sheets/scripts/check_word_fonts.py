"""Check the bundled Word layouts and compare completed documents by text role."""
import argparse
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from font_limits import MIN_SIZE

TEMPLATES = Path(__file__).resolve().parents[1] / "assets/templates"
NOTES = TEMPLATES / "Character Notes Template v4.docx"
ABILITIES = TEMPLATES / "Appendix Template Extended v3.docx"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def value(node, tag, default=None):
    child = node.find(W + tag)
    return child.get(W + "val", default) if child is not None else default


def formatting(props):
    result = {}
    if props is not None:
        fonts = props.find(W + "rFonts")
        if fonts is not None:
            for key in ("ascii", "hAnsi", "eastAsia"):
                font = fonts.get(W + key + "Theme") or fonts.get(W + key)
                if font:
                    result[key] = font
        for key in ("sz", "szCs"):
            if value(props, key):
                result[key] = int(value(props, key)) / 2
    return result


def word_profile(path, notes):
    with ZipFile(path) as archive:
        doc = ET.fromstring(archive.read("word/document.xml"))
        styles = ET.fromstring(archive.read("word/styles.xml"))
    definitions = {s.get(W + "styleId"): s for s in styles.findall(W + "style")}

    def inherited(name, seen=()):
        if not name:
            return {}
        if name in seen or name not in definitions:
            raise ValueError(f"{path.name}: invalid style {name}")
        style = definitions[name]
        return inherited(value(style, "basedOn"), (*seen, name)) | formatting(style.find(W + "rPr"))

    defaults = formatting(styles.find(".//{*}rPrDefault/{*}rPr"))
    profile = {}
    body = doc.find(W + "body")
    if body is None:
        raise ValueError(f"{path.name}: missing body")
    tables = {}
    for table in body.iter(W + "tbl"):
        row = table.find(W + "tr")
        if row is None:
            raise ValueError(f"{path.name}: empty table")
        spells = "".join(t.text or "" for t in row.iter(W + "t")).startswith("Spell Level")
        role = "spell table" if spells or not notes else "summary or equipment table"
        tables.update((p, role) for p in table.iter(W + "p"))
    for index, p in enumerate(body.iter(W + "p"), 1):
        props = p.find(W + "pPr")
        style = value(props, "pStyle", "Normal") if props is not None else "Normal"
        paragraph = defaults | inherited(style)
        role = tables.get(p, "heading" if style.startswith("Heading") else "body")
        # Paragraph-mark formatting controls typing in blank cells, not existing text runs.
        runs = [r for r in p.iter(W + "r") if any(t.text for t in r.iter(W + "t"))]
        if not runs and p not in tables:
            continue
        if props is not None and props.find(W + "rPr") is not None:
            runs.append(props)
        for run in runs or [None]:
            rpr = run.find(W + "rPr") if run is not None else None
            char_style = value(rpr, "rStyle") if rpr is not None else None
            direct = formatting(rpr)
            fmt = paragraph | inherited(char_style) | direct
            font, size = fmt.get("ascii"), fmt.get("sz")
            where = f"{path.name}, {role}, paragraph {index} ({''.join(p.itertext())[:32] or 'blank'})"
            for key in ("hAnsi", "eastAsia"):
                if fmt.get(key) not in (None, font, "minorEastAsia", "majorEastAsia"):
                    raise ValueError(f"{where}: {key} font {fmt[key]} conflicts with {font}")
            if not font or not size or size < MIN_SIZE or (fmt.get("szCs", size) != size and "szCs" in direct):
                raise ValueError(f"{where}: inconsistent font settings {fmt}")
            actual = (font, size)
            expected = profile.setdefault(role, actual)
            if actual != expected:
                raise ValueError(f"{where}: expected {expected}, found {actual}")
    if not {"heading", "body"} <= profile.keys():
        raise ValueError(f"{path.name}: missing heading or body text")
    return profile


def check_word_fonts(template, output=None):
    notes = template == NOTES
    expected = word_profile(template, notes)
    if output is None:
        return expected
    actual = word_profile(output, notes)
    for role, font in actual.items():
        if font != expected.get(role):
            raise ValueError(f"{output.name}: {role} expected {expected.get(role)}, found {font}")
    if notes and "summary or equipment table" not in actual:
        raise ValueError(f"{output.name}: missing notes tables")
    return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notes", type=Path)
    parser.add_argument("--abilities", type=Path)
    args = parser.parse_args()
    for template, output in ((NOTES, args.notes), (ABILITIES, args.abilities)):
        if output or not (args.notes or args.abilities):
            try:
                print("PASS", (output or template).name, check_word_fonts(template, output))
            except ValueError as error:
                parser.exit(1, f"FAIL {error}\n")
