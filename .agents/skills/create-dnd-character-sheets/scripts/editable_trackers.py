"""Prepare editable HP and coin boxes on a reviewed custom PDF working copy."""
import argparse
import json
from pathlib import Path

import pymupdf as pdf

from file_safety import check_new_output, source_for_draft
from fill_base_sheet import template_path

HP = ("hit_points_max", "hit_points_temporary")
COINS = tuple("coins_" + code for code in ("cp", "sp", "ep", "gp", "pp"))


def unique_widget(page, name):
    matches = [w for w in page.widgets() if w.field_name == name]
    if len(matches) != 1 or matches[0].field_type != pdf.PDF_WIDGET_TYPE_TEXT:
        raise ValueError(f"Expected one text box for {name}")
    return matches[0]


def unlock(doc, widget):
    """Clear the read-only flag wherever the field stores it.

    PyMuPDF 2.x keeps /Ff on the parent field and Widget.update() does not
    write it there, so clear it on the widget and every ancestor directly.
    """
    xref = widget.xref
    while xref:
        kind, value = doc.xref_get_key(xref, "Ff")
        if kind == "int":
            doc.xref_set_key(xref, "Ff", str(int(value) & ~pdf.PDF_FIELD_IS_READ_ONLY))
        kind, parent = doc.xref_get_key(xref, "Parent")
        xref = int(parent.split()[0]) if kind == "xref" else 0


def prepare(source, destination, plan):
    """Use inspected field names or unrotated PDF rectangles. Never overwrite a file."""
    check_new_output(destination, allow_existing=True)
    source = source_for_draft(source, destination)
    fields = plan["fields"]
    if not set(HP) <= fields.keys() or fields.keys() - set(HP + COINS):
        raise ValueError("Map both HP boxes and only supported denominations")
    with pdf.open(source) as doc:
        page = doc[plan.get("page", 1) - 1]
        if page.number + 1 != plan.get("page", 1):
            raise ValueError("Use one-based page numbers")
        if "shared_coins" in plan:
            shared = plan["shared_coins"]
            widget = unique_widget(page, shared["name"])
            if (widget.field_value or "") != shared["original"]:
                raise ValueError("Recheck the original shared currency value")
            if sum(key in fields and "value" in fields[key] for key in COINS) < 2:
                raise ValueError("Supply separate confirmed currency values")
            page.delete_widget(widget)
            page = doc.reload_page(page)

        expected = {}
        for key, spec in fields.items():
            name = spec.get("name", key)
            if name in expected:
                raise ValueError("Tracker fields must be independent")
            if "rect" in spec:
                rect = pdf.Rect(spec["rect"])
                if rect.is_empty or not (page.rect * page.derotation_matrix).contains(rect):
                    raise ValueError(f"Invalid rectangle for {key}")
                if any(rect.intersects(w.rect) or name == w.field_name for w in page.widgets()):
                    raise ValueError(f"Existing field conflicts with {key}")
                widget = pdf.Widget()
                widget.field_name = name
                widget.field_type = pdf.PDF_WIDGET_TYPE_TEXT
                widget.rect = rect
                widget.text_fontsize = 0
                widget.border_width = 0
                # For scanned values use a reviewed solid background inside the box.
                if "background" in spec:
                    # Some PDF viewers drop the widget background when cleared.
                    page.draw_rect(rect, color=None, fill=spec["background"], overlay=True)
                    widget.fill_color = spec["background"]
                widget.field_value = str(spec["value"])
                page.add_widget(widget)
            else:
                widget = unique_widget(page, name)
                widget.field_flags &= ~pdf.PDF_FIELD_IS_READ_ONLY
                if "value" in spec:
                    widget.field_value = str(spec["value"])
                widget.update()
                unlock(doc, widget)
            expected[name] = widget.field_value or ""

        if plan.get("append_classic_backstory"):
            with pdf.open(template_path("Classic")) as classic:
                doc.insert_pdf(classic, from_page=1, to_page=1, widgets=True)
        data = doc.tobytes(garbage=2, deflate=True)
    with pdf.open(stream=data, filetype="pdf") as check:
        for name, value in expected.items():
            matches = [w for p in check for w in p.widgets() if w.field_name == name]
            if len(matches) != 1 or matches[0].field_flags & pdf.PDF_FIELD_IS_READ_ONLY:
                raise ValueError(f"Missing, linked or locked field {name}")
            if (matches[0].field_value or "") != value:
                raise ValueError(f"Changed value for {name}")
    with Path(destination).open("xb") as output:
        output.write(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("source", "plan", "destination"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    prepare(args.source, args.destination, json.loads(source_for_draft(args.plan, args.destination).read_text()))
