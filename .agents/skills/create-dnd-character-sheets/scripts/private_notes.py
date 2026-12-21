"""Keep the JSON's private_notes off every sheet."""
import json
from pathlib import Path
import re
from zipfile import ZipFile


def plain(text):
    return " ".join(re.findall(r"\w+", str(text).casefold()))


def check_private_notes(data, texts):
    """Raise if a private note, or any full sentence of one, appears in the texts of a sheet.

    Notes under four words are skipped, because a word such as "Dexterity" is on every sheet.
    Saving the character reports them."""
    notes = data.get("private_notes") or []
    if isinstance(notes, str):
        notes = [notes]
    haystack = [f" {plain(text)} " for text in texts if text]
    haystack.append(f" {' '.join(text.strip() for text in haystack)} ")  # A note can wrap across lines or fields.
    for note in notes:
        for part in map(plain, [note, *re.split(r"(?<=[.!?;])\s+|\n", str(note))]):
            if len(part.split()) >= 4 and any(f" {part} " in text for text in haystack):
                raise ValueError(f"A private note is on the sheet: {note!r}. Remove it from the sheet's text and render again.")


def sheet_texts(path):
    """Every field value and visible line of a PDF or Word file."""
    path = Path(path)
    if path.suffix.lower() == ".docx":
        with ZipFile(path) as archive:
            for name in archive.namelist():
                if re.fullmatch(r"word/(?:document|header\d*|footer\d*|footnotes|endnotes|comments)\.xml", name):
                    xml = archive.read(name).decode("utf-8")
                    yield re.sub(r"<[^>]+>", "", re.sub(r"</w:p>|<w:tab/>|<w:br/>", " ", xml))
        return
    import pymupdf as pdf
    with pdf.open(path) as document:
        for page in document:
            yield page.get_text()
            for widget in page.widgets() or []:
                yield str(widget.field_value or "")


def check_sheet(notes, sheet):
    """Check a finished PDF or Word sheet: spells saved and in agreement, and no private notes on it."""
    companion = Path(notes).parent / ".json" / (Path(notes).stem + ".json")
    if companion.is_file():
        from fill_base_sheet import check_spells
        from save_character import check_saved
        data = json.loads(companion.read_text(encoding="utf-8"))
        check_saved(notes)
        check_spells(data, Path(notes).read_text(encoding="utf-8"))
        if data.get("private_notes"):
            check_private_notes(data, sheet_texts(sheet))
