"""Restore the bundled Classic first-page widget styling after filling a PDF."""

import argparse
from collections import defaultdict
from pathlib import Path

import pymupdf as pdf

from checkbox_appearances import apply_checkbox_appearances
from file_safety import UnsafeWrite, check_new_output, save_pdf, source_for_draft

TEMPLATE = Path(__file__).resolve().parents[1] / "assets/templates/dnd-5e-2014-character-sheet-fillable.pdf"


def register_widgets(document):
    """Rebuild the form index from the annotations actually present on pages."""
    roots = set()
    children = defaultdict(set)
    for page in document:
        for widget in page.widgets():
            field = widget.xref
            ancestors = set()
            while True:
                if field in ancestors:
                    raise ValueError("Cycle in PDF field parents.")
                ancestors.add(field)
                kind, parent = document.xref_get_key(field, "Parent")
                if kind != "xref":
                    break
                parent_field = int(parent.split()[0])
                children[parent_field].add(field)
                field = parent_field
            roots.add(field)

    for parent, widgets in children.items():
        entries = "[" + " ".join(f"{xref} 0 R" for xref in sorted(widgets)) + "]"
        document.xref_set_key(parent, "Kids", entries)

    catalog = document.pdf_catalog()
    kind, form = document.xref_get_key(catalog, "AcroForm")
    entries = "[" + " ".join(f"{xref} 0 R" for xref in sorted(roots)) + "]"
    if kind == "xref":
        document.xref_set_key(int(form.split()[0]), "Fields", entries)
    else:
        document.xref_set_key(catalog, "AcroForm/Fields", entries)


def normalize(document, template):
    page = document[0]
    template_page = template[0]
    styles = {widget.field_name: widget for widget in template_page.widgets()}
    fields = {widget.field_name: widget for widget in page.widgets()}
    if styles.keys() != fields.keys():
        styles = {template.xref_get_key(widget.xref, "TM")[1]: widget
                  for widget in template_page.widgets()}
    if styles.keys() != fields.keys():
        raise ValueError("Expected the bundled Classic character sheet on page 1.")

    for name, widget in fields.items():
        style = styles[name]
        if widget.field_type == pdf.PDF_WIDGET_TYPE_TEXT and widget.field_value:
            widget.rect = style.rect
            # Preserve extra shrinking applied to a long value by the exporter.
            widget.text_fontsize = min(widget.text_fontsize or style.text_fontsize, style.text_fontsize)
            widget.border_width = 0
            widget.border_color = None
            widget.update()
        # Some form editors add a one-point border when setting a field value.
        document.xref_set_key(widget.xref, "BS", "<</S/S/W 0>>")
        document.xref_set_key(widget.xref, "Border", "[0 0 0]")
    apply_checkbox_appearances(document, classic=True)
    register_widgets(document)
    document.need_appearances(False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        check_new_output(args.destination)
    except UnsafeWrite as error:
        parser.error(str(error))
    with pdf.open(source_for_draft(args.source, args.destination)) as document, pdf.open(TEMPLATE) as template:
        normalize(document, template)
        save_pdf(document, args.destination)


if __name__ == "__main__":
    main()
