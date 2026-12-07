"""Render base-matched detailed spell sections for Dynamic exports."""

import argparse
import json
from pathlib import Path

import pymupdf as pdf

from editable_appendix_fields import AppendixFields
from normalize_classic_fields import register_widgets


MARGIN = 36
WIDTH = 612
BOTTOM = 738
BODY_SIZE = 10
LINE_HEIGHT = 13
INK = (0.14, 0.14, 0.14)


def wrapped_lines(text):
    """Measure each line with the same font used to render the body."""
    for paragraph in text.splitlines():
        line = ""
        for word in paragraph.split():
            candidate = f"{line} {word}".strip()
            if line and pdf.get_text_length(candidate, fontname="helv", fontsize=BODY_SIZE) > WIDTH - 2 * MARGIN - 20:
                yield line
                line = word
            else:
                line = candidate
        yield line


def panel(page, rect, cut, fill=None, inset=2.4):
    """Draw a double-rule panel with clipped corners."""
    def outline(bounds, corner, width, color):
        x0, y0, x1, y1 = bounds
        points = [
            (x0 + corner, y0), (x1 - corner, y0), (x1, y0 + corner),
            (x1, y1 - corner), (x1 - corner, y1), (x0 + corner, y1),
            (x0, y1 - corner), (x0, y0 + corner), (x0 + corner, y0),
        ]
        page.draw_polyline(points, color=INK, fill=color, width=width)

    outline(rect, cut, 0.9, fill)
    outline(rect + (inset, inset, -inset, -inset), max(1, cut - inset), 0.35, None)


def centered(page, rect, baseline, text, size, font="hebo"):
    width = pdf.get_text_length(text, fontname=font, fontsize=size)
    page.insert_text(((rect.x0 + rect.x1 - width) / 2, baseline), text,
                     fontsize=size, fontname=font, color=INK)


def slot_field(page, name, x, y, value):
    widget = pdf.Widget()
    widget.field_type = pdf.PDF_WIDGET_TYPE_TEXT
    widget.field_name = name
    widget.rect = pdf.Rect(x, y, x + 35, y + 16)
    widget.field_value = "" if value is None else str(value)
    widget.text_fontsize = 10
    panel(page, widget.rect, 3, (1, 1, 1), inset=1.2)
    widget.border_width = 0
    page.add_widget(widget)


def render(document, data, first_page=1, base="modern", *, editable=False):
    """Append spell pages using complete, verified entries supplied by the caller."""
    fields = AppendixFields("dynamic_spell")
    levels = sorted(data["levels"], key=lambda group: group["level"])
    if len({group["level"] for group in levels}) != len(levels):
        raise ValueError("Provide each spell level once.")
    for group in levels:
        level = group["level"]
        total, expended = group.get("total", 0), group.get("expended")
        if not 0 <= level <= 9 or total < 0 or (expended is not None and not 0 <= expended <= total):
            raise ValueError(f"Invalid spell level or slot counts for level {level}.")
        pact = group.get("pact_slots")
        if pact and (pact["total"] <= 0 or not 0 <= (pact.get("expended") or 0) <= pact["total"]):
            raise ValueError(f"Invalid Pact Magic slot counts for level {level}.")
        if level == 0 and (total or pact):
            raise ValueError("Cantrips do not have spell slots.")
        if any(not spell["name"].strip() or not spell["text"].strip() for spell in group["spells"]):
            raise ValueError(f"Every level {level} entry needs a name and complete rules text.")

    cut = 6 if base == "modern" else 9
    header_fill = (1, 1, 1) if base == "modern" else (0.91, 0.91, 0.91)

    def new_page():
        page = document.new_page(width=WIDTH, height=792)
        title = pdf.Rect(MARGIN, 29, WIDTH - MARGIN, 91)
        panel(page, title, cut, header_fill)
        if base == "modern":
            for x in (MARGIN, WIDTH - MARGIN):
                page.draw_circle((x, 29), 2.3, fill=INK, color=INK)
        centered(page, title, 45, "DETAILED SPELLS", 11)
        centered(page, title, 58, data["character"], 9, "helv")
        for index, (label, key) in enumerate((
            ("SPELLCASTING ABILITY", "ability"),
            ("SPELL SAVE DC", "save_dc"),
            ("SPELL ATTACK BONUS", "attack_bonus"),
        )):
            left = MARGIN + 8 + index * 176
            cell = pdf.Rect(left, 63, left + 172, 85)
            panel(page, cell, 4, (1, 1, 1), inset=1.2)
            if editable:
                fields.add(page, cell.x0 + 5, 73, cell.width - 10, str(data[key]), size=9, bold=True)
            else:
                centered(page, cell, 73, str(data[key]), 9)
            centered(page, cell, 81, label, 5.5)
        page.draw_line((MARGIN, 750), (WIDTH - MARGIN, 750), color=INK, width=0.45)
        page.insert_text((MARGIN, 766), "CHARACTER SHEET / APPENDIX", fontsize=8, color=INK)
        page.insert_text((WIDTH - MARGIN - 16, 766), str(first_page + page.number), fontsize=9, color=INK)
        return page, 104

    page = None
    y = BOTTOM
    for group in levels:
        level, spells = group["level"], group["spells"]
        total = group.get("total", 0)
        pact = group.get("pact_slots")
        if not spells and not total and not pact:
            continue
        pending = [(spell["name"], list(wrapped_lines(spell["text"]))) for spell in spells]
        section_continued = False
        while pending or not section_continued:
            if BOTTOM - y < (110 if pact and not section_continued else 85):
                page, y = new_page()
            top = y
            title = "Cantrips" if level == 0 else f"Level {level} Spells"
            if section_continued:
                title += " (continued)"
            band = pdf.Rect(MARGIN + 5, top + 5, WIDTH - MARGIN - 5, top + 31)
            panel(page, band, cut - 2, header_fill)
            if editable:
                fields.add(page, MARGIN + 14, top + 21, 270, title, size=11, bold=True)
            else:
                page.insert_text((MARGIN + 14, top + 21), title, fontsize=11, fontname="hebo", color=INK)
            y = top + 47
            if not section_continued:
                if total:
                    page.insert_text((333, top + 20), "Slots Total", fontsize=9, color=INK)
                    page.insert_text((437, top + 20), "Slots Expended", fontsize=9, color=INK)
                    slot_field(page, f"Dynamic_Level{level}_SlotsTotal", 391, top + 10, total)
                    slot_field(page, f"Dynamic_Level{level}_SlotsExpended", 524, top + 10, group.get("expended"))
                if pact:
                    page.insert_text((MARGIN + 12, y), "Pact Magic", fontsize=10, fontname="hebo", color=INK)
                    page.insert_text((333, y), "Slots Total", fontsize=9, color=INK)
                    page.insert_text((437, y), "Slots Expended", fontsize=9, color=INK)
                    slot_field(page, f"Dynamic_Level{level}_PactSlotsTotal", 391, y - 11, pact["total"])
                    slot_field(page, f"Dynamic_Level{level}_PactSlotsExpended", 524, y - 11, pact.get("expended"))
                    y += 24
            first_entry_y = y
            while pending and y + 2 * LINE_HEIGHT <= BOTTOM:
                name, lines = pending[0]
                capacity = int((BOTTOM - y) // LINE_HEIGHT) - 1
                if len(lines) > capacity and y > first_entry_y:
                    break
                if editable:
                    fields.add(page, MARGIN + 12, y, 525, name, size=11, bold=True)
                    chunk = lines[:capacity]
                    fields.add(page, MARGIN + 12, y + LINE_HEIGHT, 525, "\n".join(chunk), lines=len(chunk))
                    y += len(chunk) * LINE_HEIGHT
                else:
                    page.insert_text((MARGIN + 12, y), name, fontsize=11, fontname="hebo", color=INK)
                    for line in lines[:capacity]:
                        y += LINE_HEIGHT
                        page.insert_text((MARGIN + 12, y), line, fontsize=BODY_SIZE, color=INK)
                y += LINE_HEIGHT + 4
                if len(lines) > capacity:
                    pending[0] = (name if name.endswith(" (continued)") else f"{name} (continued)", lines[capacity:])
                    break
                pending.pop(0)
            edge = min(y - 4, BOTTOM + 3)
            panel(page, pdf.Rect(MARGIN, top, WIDTH - MARGIN, edge), cut)
            y = edge + 12 if not pending else BOTTOM
            section_continued = True

    fields.apply(document)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="JSON with character, ability, save_dc, attack_bonus, and levels.")
    parser.add_argument("destination", type=Path)
    parser.add_argument("--first-page", type=int, default=1, help="Printed page number for the first spell page.")
    parser.add_argument("--base", choices=("classic", "modern"), default="modern", help="Match the selected base sheet.")
    args = parser.parse_args()
    if args.destination.exists():
        parser.error("Choose a new destination PDF.")
    with pdf.open() as document:
        render(document, json.loads(args.source.read_text(encoding="utf-8")), args.first_page, base=args.base, editable=True)
        if not len(document):
            parser.error("Provide at least one spell or slot pool to render.")
        register_widgets(document)
        document.need_appearances(False)
        document.save(args.destination, garbage=2, deflate=True)


if __name__ == "__main__":
    main()
