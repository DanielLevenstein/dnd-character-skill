#!/usr/bin/env python3
"""Turn an uploaded character sheet into a reusable template the first time it is seen.

Usage (from the skill folder):
  python3 scripts/sheet_templates.py --root WORKING_FOLDER intake STORED_UPLOAD
  python3 scripts/sheet_templates.py --root WORKING_FOLDER lookup STORED_UPLOAD
  python3 scripts/sheet_templates.py --root WORKING_FOLDER fill TEMPLATE FIELDS.json OUTPUT.pdf [--bold FIELD ...]

STORED_UPLOAD must be the verified copy in input/uploads/ (file_safety.py store-upload).
The original is never changed. `intake` prints one JSON object:

  kind      fillable_pdf | flat_pdf | scanned_pdf | word | image | other
  layout    "Default Classic", "Default Modern" or "Default Christmas" when the upload is a bundled sheet,
            "Custom" when a template was made from it, or the fallback layout
  template  numbered template under output/templates/, or null
  record    the template's sidecar JSON (source hash, kind, field map), or null
  status    reused | ready | needs_blanking | needs_fields | no_template
  next      what the model must still do before using the template

Rules (Daniel, 2026-12-16):
- An uploaded PDF or Word sheet gets a custom template the first time it is seen.
  The same upload seen again reuses that template (matched by SHA-256 of the original).
- An image, or a PDF with no text and no form fields (a scan), gets no template.
  Fall back to Default Modern, never Default Classic.
- A custom template is a whole sheet: never append an Extended, Fancy or Dynamic appendix to it.
- An upload whose form fields match a bundled sheet (Classic, Modern, Christmas) is that sheet, not a custom one.

`fill` fills a fillable custom PDF template by field name (FIELDS.json: {"field name": text or true/false})
with the bundled sheets' presentation rules (references/template-style.md): a ticked checkbox is filled in
completely, multi-line boxes get one entry per line and short paragraphs, text shrinks to fit its box,
and the model's internal notes never reach the sheet. Pass each single-line spell-name field with
--bold so it prints in Helvetica-Bold, as on the bundled sheets. OUTPUT must be a new numbered draft under
output/character_sheets/drafts/.
"""

import argparse
import json
import sys
from pathlib import Path

import pymupdf as pdf

from checkbox_appearances import apply_checkbox_appearances
from citations import clean
from file_safety import check_new_output, digest, next_version, write_text
from fill_base_sheet import EXTRA_BASES, field_names
from pdf_spell_names import set_bold_field
from sheet_text import break_text, check_sheet, clean_values

FALLBACK_LAYOUT = "Default Modern"
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".heic", ".heif", ".webp", ".gif", ".bmp", ".tif", ".tiff"}
WORD_SUFFIXES = {".docx", ".docm", ".dotx"}
BASE_MATCH = 0.9  # field-name overlap (shared / combined) an upload needs to count as a bundled base
TEMPLATE_DIR = Path("output/templates")


def stored_upload(path, root):
    path = Path(path).resolve()
    uploads = (Path(root) / "input/uploads").resolve()
    if uploads not in path.parents or not path.is_file():
        raise ValueError(f"Store the upload first (file_safety.py store-upload) and pass the stored path: {path}")
    return path


def records(root):
    folder = Path(root) / TEMPLATE_DIR
    if not folder.is_dir():
        return []
    found = []
    for sidecar in sorted(folder.glob("*.template.json")):
        try:
            found.append((sidecar, json.loads(sidecar.read_text())))
        except (OSError, ValueError):
            continue
    return found


def lookup(upload, root):
    """Return (sidecar, record) of a template already made from these exact bytes, or None."""
    sha = digest(upload)
    for sidecar, record in records(root):
        template = Path(root) / record.get("template", "")
        if record.get("source_sha256") == sha and template.is_file():
            return sidecar, record
    return None


def widgets(doc):
    return [(number, w) for number, page in enumerate(doc) for w in page.widgets()]


def classify(upload):
    suffix = upload.suffix.lower()
    if suffix in IMAGE_SUFFIXES:
        return "image"
    if suffix in WORD_SUFFIXES:
        return "word"
    if suffix != ".pdf":
        return "other"
    with pdf.open(upload) as doc:
        if widgets(doc):
            return "fillable_pdf"
        if any(page.get_text().strip() for page in doc):
            return "flat_pdf"
    return "scanned_pdf"


def bundled_base(upload):
    """Return the bundled base ("Classic", "Modern" or "Christmas") whose fields the PDF matches, or None."""
    with pdf.open(upload) as doc:
        names = {w.field_name for _, w in widgets(doc)}
    best, score = None, 0.0
    for base in ("Classic", "Modern", *EXTRA_BASES):
        expected = field_names(base)
        overlap = len(names & expected) / len(names | expected) if expected else 0
        if overlap > score:
            best, score = base, overlap
    return best if score >= BASE_MATCH else None


def clear_inherited_value(doc, widget):
    """Clear /V on the widget and its parent fields (PyMuPDF 2.x keeps it on the parent)."""
    empty = "/Off" if widget.field_type in (pdf.PDF_WIDGET_TYPE_CHECKBOX, pdf.PDF_WIDGET_TYPE_RADIOBUTTON) else "()"
    xref = widget.xref
    while xref:
        if doc.xref_get_key(xref, "V")[0] != "null":
            doc.xref_set_key(xref, "V", empty)
        kind, parent = doc.xref_get_key(xref, "Parent")
        xref = int(parent.split()[0]) if kind == "xref" else 0


def blank_pdf(upload, destination):
    """Copy a fillable PDF with every field value cleared; return the field map."""
    fields = []
    with pdf.open(upload) as doc:
        pages = list(doc)  # keep each page alive while its widgets are edited
        for number, widget in ((page.number, w) for page in pages for w in page.widgets()):
            if widget.field_type in (pdf.PDF_WIDGET_TYPE_CHECKBOX, pdf.PDF_WIDGET_TYPE_RADIOBUTTON):
                widget.field_value = "Off"
            elif widget.field_type in (pdf.PDF_WIDGET_TYPE_TEXT, pdf.PDF_WIDGET_TYPE_COMBOBOX,
                                       pdf.PDF_WIDGET_TYPE_LISTBOX):
                widget.field_value = ""
            else:
                continue
            widget.update()
            clear_inherited_value(doc, widget)
            fields.append({"name": widget.field_name, "type": widget.field_type_string,
                           "page": number + 1, "rect": [round(v, 2) for v in widget.rect],
                           "read_only": bool(widget.field_flags & pdf.PDF_FIELD_IS_READ_ONLY)})
        data = doc.tobytes(garbage=2, deflate=True)
    with destination.open("xb") as stream:
        stream.write(data)
    with pdf.open(destination) as check:
        left = [w.field_name for _, w in widgets(check)
                if w.field_type == pdf.PDF_WIDGET_TYPE_TEXT and (w.field_value or "").strip()]
    if left:
        raise ValueError(f"Could not clear fields: {', '.join(left)}")
    return fields


def copy_bytes(upload, destination):
    with upload.open("rb") as reader, destination.open("xb") as writer:
        writer.write(reader.read())


def intake(upload, root="."):
    root = Path(root)
    upload = stored_upload(upload, root)
    found = lookup(upload, root)
    if found:
        sidecar, record = found
        return {**record, "record": str(sidecar.relative_to(root)), "status": "reused",
                "next": "Use this template. Do not make another one."}
    kind = classify(upload)
    result = {"source": str(upload.relative_to(root.resolve())), "source_sha256": digest(upload),
              "kind": kind, "layout": FALLBACK_LAYOUT, "template": None, "record": None}
    if kind in ("image", "scanned_pdf", "other"):
        return {**result, "status": "no_template",
                "next": "No custom template can be made from this file. Read it as character content only "
                        f"and use {FALLBACK_LAYOUT} unless the player chooses another bundled layout. "
                        "Never fall back to Default Classic."}
    if kind == "fillable_pdf":
        base = bundled_base(upload)
        if base:
            return {**result, "layout": f"Default {base}", "status": "ready",
                    "next": f"This is the bundled {base} sheet. Keep it as the player's base and fill the "
                            "bundled template; read values from the upload as character content."}
    stem = upload.stem
    suffix = ".pdf" if kind.endswith("pdf") else upload.suffix.lower()
    destination = next_version(root / TEMPLATE_DIR / f"{stem} Template{suffix}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    record = {**result, "layout": "Custom", "template": str(destination.relative_to(root)), "appendix": None}
    if kind == "fillable_pdf":
        record["fields"] = blank_pdf(upload, destination)
        status, todo = "ready", ("Check the blank template visually, then fill a numbered copy by field name. "
                                 "Run editable_trackers.py for HP and coin boxes.")
    elif kind == "flat_pdf":
        copy_bytes(upload, destination)
        record["fields"] = []
        status, todo = "needs_fields", ("The PDF has no form fields. Clear printed character entries and add "
                                        "fields at reviewed rectangles (editable_trackers.py plan) in a new "
                                        "numbered copy before filling.")
    else:
        copy_bytes(upload, destination)
        status, todo = "needs_blanking", ("Clear the character's details in a new numbered copy as described in "
                                          "file-management.md#word-templates, keeping every style and table.")
    sidecar = destination.with_name(destination.stem + ".template.json")
    write_text(sidecar, json.dumps({k: v for k, v in record.items() if k != "record"}, indent=2) + "\n")
    return {**record, "record": str(sidecar.relative_to(root)), "status": status, "next": todo}


def fit_text(widget):
    """Shrink a filled text widget's font until its text fits the box."""
    size = widget.text_fontsize or 10
    width = max(1, widget.rect.width - 5)
    if not widget.field_flags & pdf.PDF_TX_FIELD_IS_MULTILINE:
        length = pdf.get_text_length(widget.field_value, fontname="helv", fontsize=size)
        widget.text_fontsize = min(size, size * width / max(length, 1))
        return
    font = pdf.Font("helv")
    while size > 6 and (sum(max(1, int(font.text_length(line, fontsize=size) / width) + 1)
                            for line in widget.field_value.splitlines()) * size * 1.22 > widget.rect.height - 4):
        size -= 0.5
    widget.text_fontsize = size


def fill_template(template, values, destination, bold=()):
    """Fill a fillable custom template by field name, applying the bundled sheets' style rules.

    bold names single-line fields (spell names) to print in Helvetica-Bold."""
    destination = check_new_output(destination)
    texts = {k: v for k, v in values.items() if not isinstance(v, bool)}
    texts = clean_values({k: clean(str(v)) for k, v in texts.items() if v is not None})[0]
    values = {**{k: v for k, v in values.items() if isinstance(v, bool)},
              **{k: v for k, v in texts.items() if v != ""}}
    with pdf.open(template) as doc:
        pages = list(doc)
        found = {w.field_name for page in pages for w in page.widgets()}
        unknown = (values.keys() | set(bold)) - found
        if unknown:
            raise ValueError(f"Unknown template fields: {', '.join(sorted(unknown))}")
        for page in pages:
            for widget in page.widgets():
                if widget.field_name not in values:
                    continue
                value = values[widget.field_name]
                if widget.field_type == pdf.PDF_WIDGET_TYPE_CHECKBOX:
                    if not isinstance(value, bool):
                        raise ValueError(f"{widget.field_name} requires true or false.")
                    widget.field_value = widget.on_state() if value else "Off"
                elif widget.field_type == pdf.PDF_WIDGET_TYPE_TEXT:
                    if isinstance(value, bool):
                        raise ValueError(f"{widget.field_name} requires text or a number.")
                    text = value.translate(str.maketrans({"−": "-", "’": "'", "“": '"', "”": '"'}))
                    if widget.field_flags & pdf.PDF_TX_FIELD_IS_MULTILINE:
                        text = break_text(text)  # one entry per line, no walls of text
                    widget.field_value = text
                    fit_text(widget)
                    if widget.field_name in bold and not widget.field_flags & pdf.PDF_TX_FIELD_IS_MULTILINE:
                        set_bold_field(page, widget)  # updates the widget itself
                        continue
                else:
                    widget.field_value = value if isinstance(value, str) else ("Yes" if value else "Off")
                widget.update()
        apply_checkbox_appearances(doc, printed_shapes=True, keep_look=True)
        data = doc.tobytes(garbage=2, deflate=True)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as stream:
        stream.write(data)
    left = check_sheet(destination)
    if left:
        raise ValueError(f"Internal notes are still on the sheet: {left}")
    return destination


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=".", type=Path)
    parser.add_argument("command", choices=("intake", "lookup", "fill"))
    parser.add_argument("upload", type=Path, help="stored upload (intake, lookup) or custom template (fill)")
    parser.add_argument("fields", type=Path, nargs="?", help="fill: JSON object of field values")
    parser.add_argument("output", type=Path, nargs="?", help="fill: new numbered PDF draft")
    parser.add_argument("--bold", action="append", default=[], metavar="FIELD",
                        help="fill: a single-line field to print bold (spell names); repeatable")
    args = parser.parse_args(argv)
    try:
        if args.command == "fill":
            if not (args.fields and args.output):
                parser.error("fill needs TEMPLATE FIELDS.json OUTPUT.pdf")
            values = json.loads(args.fields.read_text(encoding="utf-8"))
            print(fill_template(args.upload, values, args.output, bold=args.bold))
            return 0
        if args.command == "intake":
            result = intake(args.upload, args.root)
        else:
            found = lookup(stored_upload(args.upload, args.root), args.root)
            result = ({**found[1], "record": str(found[0].relative_to(args.root))} if found
                      else {"template": None})
    except (ValueError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(json.dumps({k: v for k, v in result.items() if k != "fields"}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
