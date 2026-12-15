"""Apply reviewed edits to individual Word text runs without rebuilding the document."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from xml.dom import minidom
from zipfile import ZipFile

from citations import clean
from file_safety import check_new_output, source_for_draft

WORD = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def edit(source, destination, changes):
    """Each change names a part, zero-based text index, expected text and replacement."""
    check_new_output(destination)
    source = source_for_draft(source, destination)
    parts = {}
    for change in changes:
        part = change.get("part", "word/document.xml")
        if not part.startswith(("word/document.", "word/header", "word/footer")) or not part.endswith(".xml"):
            raise ValueError("Choose a document, header or footer part.")
        index = change["index"]
        if type(index) is not int or index < 0 or index in parts.setdefault(part, {}):
            raise ValueError("Use one edit per reviewed text run.")
        parts[part][index] = change
    result = BytesIO()
    with ZipFile(source) as original, ZipFile(result, "w") as output:
        if not parts or not parts.keys() <= set(original.namelist()):
            raise ValueError("Check the Word part names.")
        for info in original.infolist():
            data = original.read(info)
            if info.filename in parts:
                doc = minidom.parseString(data)
                nodes = doc.getElementsByTagNameNS(WORD, "t")
                for index, change in parts[info.filename].items():
                    if index >= len(nodes) or not nodes[index].firstChild or nodes[index].firstChild.data != change["old"]:
                        raise ValueError(f"Recheck Word text at {index}.")
                    node = nodes[index]
                    text = change["new"]
                    if change.get("citation"):
                        text = clean(text)
                    node.firstChild.data = text
                    if text != text.strip():
                        node.setAttribute("xml:space", "preserve")
                data = doc.toxml(encoding="UTF-8")
            output.writestr(info, data)
    with ZipFile(result) as check:
        if check.testzip():
            raise ValueError("Invalid Word archive.")
        for part in parts:
            minidom.parseString(check.read(part))
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as stream:
        stream.write(result.getvalue())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("source", "plan", "destination"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    edit(args.source, args.destination, json.loads(source_for_draft(args.plan, args.destination).read_text()))
