"""Compare editable base fields with the blank layout, allowing documented auto-fit."""
import argparse
from pathlib import Path

import pymupdf as pdf

from font_limits import MIN_SIZE, PREFERRED_SIZE
from fill_base_sheet import TEMPLATES, fitted_size, template_path
from pdf_spell_names import is_spell_name_field


def family(font):
    return {"Helv": "Helvetica", "HeBo": "Helvetica-Bold"}.get(font, font)


def check_pdf_fonts(template, output):
    small = []
    with pdf.open(template) as source, pdf.open(output) as filled:
        original = {w.field_name: w for page in source for w in page.widgets(types=[pdf.PDF_WIDGET_TYPE_TEXT])}
        seen = set()
        for page in filled:
            for widget in page.widgets(types=[pdf.PDF_WIDGET_TYPE_TEXT]):
                name = widget.field_name
                if widget.field_value and widget.text_fontsize < MIN_SIZE:
                    raise ValueError(f"{name}: {widget.text_fontsize:g} pt is below the {MIN_SIZE} pt minimum")
                if widget.field_value and widget.text_fontsize < PREFERRED_SIZE:
                    small.append(f"{name} ({widget.text_fontsize:.2f} pt)")
                if name not in original:  # Generated appendices have layout-specific fields.
                    continue
                seen.add(name)
                blank = original[name]
                text = widget.field_value or ""
                expected = fitted_size(blank, text) if text else blank.text_fontsize
                font = "Helvetica-Bold" if text and is_spell_name_field(name) else family(blank.text_font)
                if family(widget.text_font) != font or abs(widget.text_fontsize - expected) > 0.02:
                    raise ValueError(f"{output.name} page {page.number + 1}, {name}: expected {font} "
                                     f"{expected:.2f} pt, found {widget.text_font} {widget.text_fontsize:.2f} pt")
        # The Classic background and spell pages can be omitted.
        required = {w.field_name for w in source[0].widgets(types=[pdf.PDF_WIDGET_TYPE_TEXT])}
        if not seen or required - seen:
            raise ValueError(f"{output.name}: missing base fields {sorted(required - seen)}")
    return small


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    holidays = {
        "Christmas": "Character Template Christmas v1.pdf",
        "Midnight Chimes": "Character Template New Year Midnight-Chimes.pdf",
        "New Year Festivals": "Character Template New Year New-Year-Festivals.pdf",
        "New Year New Life": "Character Template New Year New-Year-New-Life.pdf",
    }
    parser.add_argument("layout", choices=("Classic", "Modern", *holidays))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source = TEMPLATES / holidays[args.layout] if args.layout in holidays else template_path(args.layout)
    small = check_pdf_fonts(source, args.output)
    if small:
        print(f"WARN below preferred {PREFERRED_SIZE} pt:", ", ".join(small))
    print("PASS", args.output)
