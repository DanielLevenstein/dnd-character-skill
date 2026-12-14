#!/usr/bin/env python3
"""Build the standalone appendix page templates in assets/templates.

Each page is cut from the full template it belongs to, so the full sheets stay the
source of truth. Re-run this after editing a full template. Equipment & Session
Notes has no full template, so it is drawn here. Fancy v5 is Fancy v4 plus a\nFancy-style Equipment & Session Notes page, built here so v4 stays untouched.

Run: python3 build_page_templates.py [--output-dir DIR]
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import pymupdf as pdf

ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / '.agents/skills/create-dnd-character-sheets/assets/templates'

# Standalone page -> (full template, page indexes). Indexes count from 0.
CUT_PAGES = {
    'Page Classic Backstory v1.pdf': ('dnd-5e-2014-character-sheet-fillable.pdf', [1]),
    'Page Spell List Dynamic v1.pdf': ('Appendix Template Dynamic v1.pdf', [1, 2, 3, 4]),
    'Page Spell List Fancy v1.pdf': ('Character Template Fancy.v4.pdf', [1, 2]),
    'Page Character Abilities v1.pdf': ('Appendix Template Dynamic v1.pdf', [0]),
    'Page Full Backstory v1.pdf': ('Appendix Template Dynamic v1.pdf', [5]),
}
EQUIPMENT_NOTES = 'Page Equipment and Session Notes v1.pdf'
FANCY_V4 = 'Character Template Fancy.v4.pdf'
FANCY_V5 = 'Character Template Fancy.v5.pdf'

INK = (0.14, 0.14, 0.14)
RULE = (0.6, 0.6, 0.6)


def cut_pages(source: Path, indexes: list[int], target: Path) -> None:
    # select() keeps the page's form fields; insert_pdf into an empty document drops them.
    doc = pdf.open(source)
    catalog = doc.pdf_catalog()
    kind, acroform = doc.xref_get_key(catalog, 'AcroForm')
    if kind == 'xref':
        acroform = doc.xref_object(int(acroform.split()[0]), compressed=True)
    doc.select(indexes)
    # select() drops the catalog's AcroForm, so viewers stop treating the page as a form.
    # Put it back with Fields listing only the kept pages' fields (top-level parents).
    fields = []
    for widget in (w for page in doc for w in page.widgets()):
        xref = widget.xref
        while doc.xref_get_key(xref, 'Parent')[0] == 'xref':
            xref = int(doc.xref_get_key(xref, 'Parent')[1].split()[0])
        if xref not in fields:
            fields.append(xref)
    acroform = re.sub(r'/Fields\s*\[[^\]]*\]', '', acroform)
    acroform = acroform.rstrip().removesuffix('>>') + '/Fields[' + ' '.join(f'{x} 0 R' for x in fields) + ']>>'
    new = doc.get_new_xref()
    doc.update_object(new, acroform)
    doc.xref_set_key(doc.pdf_catalog(), 'AcroForm', f'{new} 0 R')
    doc.save(target, garbage=3, deflate=True)


def box(page, rect, radius=0.035):
    rect = pdf.Rect(rect)
    page.draw_rect(rect, color=INK, width=0.8, radius=radius)
    page.draw_rect(rect + (2, 2, -2, -2), color=INK, width=0.5, radius=radius)


def label(page, text, x0, y0, x1, center=False, size=9, bold=False):
    font = 'hebo' if bold else 'helv'
    width = pdf.get_text_length(text, fontname=font, fontsize=size)
    x = (x0 + x1 - width) / 2 if center else x0
    page.insert_text((x, y0 + size), text, fontname=font, fontsize=size, color=INK)


def field(page, name, rect, size=10, multiline=True, align=0, tooltip=None):
    widget = pdf.Widget()
    widget.field_type = pdf.PDF_WIDGET_TYPE_TEXT
    widget.field_name = name
    widget.rect = pdf.Rect(rect)
    widget.text_font = 'Helvetica'
    widget.text_fontsize = size
    widget.text_color = INK
    widget.border_width = 0
    widget.field_value = ''
    widget.field_flags = pdf.PDF_TX_FIELD_IS_MULTILINE if multiline else 0
    if tooltip:
        widget.field_label = tooltip
    page.add_widget(widget)
    if align:
        page.parent.xref_set_key(widget.xref, 'Q', str(align))


def section(page, title, rect, name):
    x0, y0, x1, y1 = rect
    box(page, rect)
    label(page, title, x0 + 10, y0 + 5, x1)
    page.draw_line((x0 + 8, y0 + 21), (x1 - 8, y0 + 21), color=RULE, width=0.5)
    field(page, name, (x0 + 8, y0 + 24, x1 - 8, y1 - 6))


def draw_equipment_notes(target: Path) -> None:
    """Session notes on the left, additional equipment on the right, magic items at the bottom.
    No coin boxes: currency stays on the base sheet so it is never recorded twice."""
    doc = pdf.open()
    page = doc.new_page(width=612, height=792)
    box(page, (36, 29, 576, 91), radius=0.12)
    label(page, 'Equipment & Session Notes', 36, 40, 576, center=True, size=14, bold=True)
    field(page, 'EquipmentNotes_Character', (150, 62, 462, 78), size=9, multiline=False,
          align=1, tooltip='Character name')
    section(page, 'SESSION NOTES, LORE & ALLIES', (36, 104, 300, 486), 'EquipmentNotes_SessionNotes')
    section(page, 'ADDITIONAL EQUIPMENT', (312, 104, 576, 486), 'EquipmentNotes_AdditionalEquipment')
    section(page, 'MAGIC ITEMS', (36, 498, 576, 745), 'EquipmentNotes_MagicItems')
    label(page, 'CHARACTER SHEET / APPENDIX', 36, 752, 300, size=8)
    doc.set_metadata({'title': 'Equipment & Session Notes', 'creator': 'create-dnd-character-sheets'})
    doc.save(target, garbage=3, deflate=True)


def replay(page, drawings) -> None:
    """Redraw vector paths captured with page.get_drawings()."""
    for path in drawings:
        shape = page.new_shape()
        for item in path['items']:
            kind = item[0]
            if kind == 'l':
                shape.draw_line(item[1], item[2])
            elif kind == 'c':
                shape.draw_bezier(item[1], item[2], item[3], item[4])
            elif kind == 're':
                shape.draw_rect(item[1])
            elif kind == 'qu':
                shape.draw_quad(item[1])
        shape.finish(color=path.get('color'), fill=path.get('fill'),
                     width=path.get('width') or 1, closePath=path.get('closePath', False),
                     lineCap=max(path.get('lineCap') or (0,)), lineJoin=path.get('lineJoin') or 0)
        shape.commit()


def build_fancy_v5(target: Path) -> None:
    """Fancy v4 plus an Equipment & Session Notes page before Full Backstory, drawn from
    Fancy's own Character Abilities artwork: session notes left, additional equipment right,
    magic items across the bottom. v4 stays unchanged; only the blank Fancy downloads use v5."""
    doc = pdf.open(TEMPLATES / FANCY_V4)
    source = doc[0]
    rect = source.rect
    # Drop the Background divider and its white gap so the left box is one area,
    # and redraw the left tint as one block.
    skip = {(41, 360, 286, 388), (41, 383, 286, 383), (41, 106, 286, 360), (41, 388, 286, 493)}
    drawings = [d for d in source.get_drawings()
                if tuple(round(v) for v in d['rect']) not in skip]
    tint = next(d['fill'] for d in source.get_drawings()
                if tuple(round(v) for v in d['rect']) == (41, 106, 286, 360))
    # Draw the page in a scratch document and insert it, because adding widgets directly to
    # v4 makes PyMuPDF refresh the appearances of v4's existing fields.
    scratch = pdf.open()
    page = scratch.new_page(width=rect.width, height=rect.height)
    replay(page, drawings)
    page.draw_rect(pdf.Rect(41, 106, 286, 493), color=None, fill=tint, width=0)
    maroon = (0x63 / 255, 0x21 / 255, 0x30 / 255)
    dark = (0x29 / 255, 0x1f / 255, 0x1f / 255)
    page.insert_text((32, 54.5), 'Equipment & Session Notes', fontname='tibo', fontsize=21, color=dark)
    for text, x, y in (('Session Notes, Lore & Allies', 41, 94), ('Additional Equipment', 318, 94),
                       ('Magic Items', 41, 528)):
        page.insert_text((x, y), text, fontname='hebo', fontsize=10, color=maroon)
    page.insert_text((32, 747.5), 'CHARACTER SHEET  /  APPENDIX', fontname='hebo', fontsize=8, color=maroon)
    page.insert_text((566, 747.5), '6', fontname='hebo', fontsize=8, color=maroon)
    for name, box, tip in (
        ('Appendix_SessionNotes', (41, 106, 286, 493), 'Session notes, lore and allies'),
        ('Appendix_AdditionalEquipment', (318, 106, 562, 493), 'Additional equipment'),
        ('Appendix_MagicItems', (41, 540, 562, 717), 'Magic items'),
    ):
        widget = pdf.Widget()
        widget.field_type = pdf.PDF_WIDGET_TYPE_TEXT
        widget.field_name = name
        widget.field_label = tip
        widget.rect = pdf.Rect(box)
        widget.text_font = 'Helvetica'
        widget.text_fontsize = 10
        widget.text_color = (0.16, 0.12, 0.12)
        widget.fill_color = tint
        widget.border_width = 0
        widget.field_flags = pdf.PDF_TX_FIELD_IS_MULTILINE
        widget.field_value = ''
        page.add_widget(widget)
    # Full Backstory stays the last page, as the blank-sheet builder requires, so the new
    # page goes before it and the Full Backstory footer number moves from 6 to 7.
    backstory = len(doc) - 1
    doc.insert_pdf(scratch, start_at=backstory)
    last = doc[-1]
    for block in last.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            for span in line['spans']:
                if span['text'] == '6' and span['bbox'][1] > last.rect.height - 48:
                    last.add_redact_annot(span['bbox'], fill=False)
    last.apply_redactions(images=pdf.PDF_REDACT_IMAGE_NONE, graphics=pdf.PDF_REDACT_LINE_ART_NONE)
    last.insert_text((566, 747.5), '7', fontname='hebo', fontsize=8, color=maroon)
    doc.set_metadata({**doc.metadata, 'title': 'Character Template Fancy v5'})
    doc.save(target, garbage=3, deflate=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=TEMPLATES)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, (source, indexes) in CUT_PAGES.items():
        cut_pages(TEMPLATES / source, indexes, args.output_dir / name)
        print(args.output_dir / name)
    draw_equipment_notes(args.output_dir / EQUIPMENT_NOTES)
    print(args.output_dir / EQUIPMENT_NOTES)
    build_fancy_v5(args.output_dir / FANCY_V5)
    print(args.output_dir / FANCY_V5)


if __name__ == '__main__':
    main()
