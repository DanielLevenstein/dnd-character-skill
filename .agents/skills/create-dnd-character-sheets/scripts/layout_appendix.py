"""Lay out model-formatted appendix pages on the bundled Extended or Dynamic template.

The model decides the content and the formatting: which sections go on which page, their
order, column, heading style, and font size. This script starts every page from the
matching template page, clears the template's sample content, draws each section in the
template's own style, and puts the text in one editable multiline field per section.
It never rewrites, shortens, or reorders text. If a section does not fit where the model
placed it, the script stops and names it so the model can split it or start a new page.

Spec JSON:
{
  "name": "Character Name",
  "template": "dynamic" | "extended",
  "base": "modern" | "classic",            # Dynamic spell pages follow the base design
  "auto_paginate": false,                  # also paginate sections without named spells
  "pages": [
    {"kind": "abilities" | "spells" | "text",
     "title": "Character Abilities",
     "stats": {"ability": "Wisdom", "dc": "12", "attack": "+4"},   # spells pages only
     "sections": [
       {"heading": "Rogue 3", "text": "Full text...",
        "box": "racial" | "background" | "class" | "feats",   # dynamic abilities pages only
        "column": "left" | "right" | "full",    # dynamic only; default full
        "style": "band" | "subheading",          # extended only; default band
        "size": 9.5,                             # optional body font size (min 7)
        "slots": {"total": 1, "expended": 0},    # optional editable slot pair
        "spell_names": ["Fire Bolt"]}           # spell heading lines in this text
     ]}
  ]
}

Dynamic "abilities" pages whose sections name a "box" use the Fancy Character Abilities
design in Dynamic's style: Racial Abilities (top left), Background (below it), Class
Abilities (top right, full height of the two), and Feats & Magic Items (full width at the
bottom). All four boxes are drawn, empty ones as editable blanks. The boxes grow toward the
content that needs room. Sections without a box on that page go on a continuation page.
"""

import argparse
import json
from pathlib import Path
import re

import pymupdf as pdf

from normalize_classic_fields import register_widgets
from pdf_spell_names import bold_spell_lines, is_spell_name_field, set_bold_field

TEMPLATES = Path(__file__).resolve().parents[1] / "assets/templates"
DYNAMIC = TEMPLATES / "Appendix Template Dynamic.pdf"
EXTENDED = TEMPLATES / "Appendix Template Extended.pdf"
INK = (0.14, 0.14, 0.14)
BLUE = (0.0824, 0.376, 0.51)
LIGHT_BLUE = (0.757, 0.894, 0.961)
FONT = pdf.Font("helv")
LEADING = 1.22
MIN_SIZE = 7
PLAIN = str.maketrans({"\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"', "\u2014": "-",
                       "\u2013": "-", "\u2212": "-", "\u00a0": " ", "\u2026": "..."})


# Fancy "Character Abilities" boxes, in the order they are drawn.
ABILITY_BOXES = {"racial": "Racial Abilities", "background": "Background",
                 "class": "Class Abilities", "feats": "Feats & Magic Items"}
DYNAMIC_TOP, DYNAMIC_BOTTOM, GAP = 110, 745, 12


class Overflow(ValueError):
    pass


def text_height(text, size, width):
    lines = 0
    for para in text.splitlines() or [""]:
        words, line, count = para.split(" "), "", 1
        for word in words:
            trial = f"{line} {word}" if line else word
            if FONT.text_length(trial, fontsize=size) > width and line:
                count += 1
                line = word
            else:
                line = trial
        lines += count
    return lines * size * LEADING + 4


def appendix_height(text, size, width):
    # Reserve one blank line when an editor redraws the editable body.
    return text_height(text, size, width - 6) + size * LEADING


def pagination_blocks(section, width, room):
    text = section["text"]
    spell_names = section.get("spell_names")
    if spell_names:
        # A spell can contain multiple blank-line-separated paragraphs.
        text = text.strip()
        heading = "|".join(re.escape(name) for name in spell_names)
        matches = list(re.finditer(rf"^(?:{heading})$", text, re.MULTILINE))
        if {match[0] for match in matches} != set(spell_names) or matches[0].start() != 0:
            raise ValueError("List each spell name on its own line at the start of its entry.")
        boundaries = [match.start() for match in matches] + [len(text)]
        return [text[start:end].strip("\n") for start, end in zip(boundaries, boundaries[1:])]

    blocks = []
    for paragraph in text.split("\n\n"):
        blocks.extend(paragraph.split("\n") if appendix_height(paragraph, 9.5, width) > room else [paragraph])
    return blocks


class Writer:
    def __init__(self, document, spec):
        self.doc, self.spec, self.count = document, spec, 0

    def field(self, page, rect, value, size, bold=False, multiline=True, align=0, color=INK,
              label=None, spell_names=()):
        self.count += 1
        widget = pdf.Widget()
        widget.field_type = pdf.PDF_WIDGET_TYPE_TEXT
        widget.field_name = f"appendix_{self.count:03d}"
        widget.rect = rect
        # The built-in Helvetica field font has no curly quotes, dashes, or non-breaking spaces.
        widget.field_value = str(value).translate(PLAIN)
        widget.text_font = "HeBo" if bold else "Helv"
        widget.text_fontsize = size
        widget.text_color = color
        widget.border_width = 0
        widget.text_format = align
        if multiline:
            widget.field_flags = pdf.PDF_TX_FIELD_IS_MULTILINE
        annotation = page.add_widget(widget)
        if label and widget.field_value:
            widget = page.load_widget(annotation.xref)
            expected = "".join(widget.field_value.split())
            while "".join(page.get_textbox(rect).split()) != expected:
                if widget.text_fontsize <= MIN_SIZE:
                    raise Overflow(
                        f"{label!r} on page {page.number + 1} does not render in full. "
                        "Split the section or move it to a larger field."
                    )
                widget.text_fontsize = max(MIN_SIZE, widget.text_fontsize - 0.5)
                widget.update()
            if spell_names:
                bold_spell_lines(page, widget, (name.translate(PLAIN) for name in spell_names))
        return page.load_widget(annotation.xref)

    def fit(self, section, width, room):
        """Return (size, height) for the body text, shrinking toward MIN_SIZE if needed."""
        size = float(section.get("size", 9.5))
        while True:
            height = appendix_height(section["text"], size, width)
            if height <= room or size <= MIN_SIZE:
                break
            size -= 0.5
        if height > room:
            first_line = section["text"].split("\n", 1)[0]
            if first_line in section.get("spell_names", ()):
                raise Overflow(f"Spell {first_line!r} cannot fit on one page at {MIN_SIZE} pt.")
            raise Overflow(f"Section {section.get('heading') or section['text'][:30]!r} on page "
                           f"{section['_page']} needs {height - room:.0f} pt more. Split it or move it to a new page.")
        return size, height

    def template_page(self, source, number, keep):
        """Copy a template page and white out everything except the rectangles in keep."""
        with pdf.open(source) as template:
            self.doc.insert_pdf(template, from_page=number, to_page=number, widgets=False)
        page = self.doc[-1]
        for widget in list(page.widgets()):
            page.delete_widget(widget)
        clear = pdf.Rect(0, 0, page.rect.width, page.rect.height)
        page.add_redact_annot(clear, fill=(1, 1, 1))
        page.apply_redactions(images=pdf.PDF_REDACT_IMAGE_NONE, graphics=pdf.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED,
                              text=pdf.PDF_REDACT_TEXT_REMOVE)
        return page

    # ---------- Dynamic ----------
    def dynamic_frame(self, page, title, subtitle=None):
        self.panel(page, pdf.Rect(36, 29, 576, 91 if subtitle is None else 91))
        if subtitle is None:
            self.center(page, 36, 576, 57, title, bold=True, size=14)
        else:
            self.center(page, 36, 576, 45, title, bold=True, size=11)
            self.center(page, 36, 576, 58, subtitle, size=9)
        page.insert_text((36, 766), "CHARACTER SHEET / APPENDIX", fontname="helv", fontsize=8, color=INK)
        page.insert_text((560, 766), str(len(self.doc)), fontname="helv", fontsize=9, color=INK)
        page.insert_text((42, 103), self.spec["name"], fontname="helv", fontsize=8, color=INK)

    @staticmethod
    def center(page, x0, x1, baseline, text, bold=False, size=9):
        font = "hebo" if bold else "helv"
        width = pdf.get_text_length(text, fontname=font, fontsize=size)
        page.insert_text(((x0 + x1 - width) / 2, baseline), text, fontname=font, fontsize=size, color=INK)

    @staticmethod
    def panel(page, rect):
        page.draw_rect(rect, color=INK, width=0.8, radius=0.03)
        page.draw_rect(rect + (2, 2, -2, -2), color=INK, width=0.5, radius=0.03)

    def dynamic_section(self, page, section, x0, x1, y, bottom, centered=True):
        head_h = 24 if section.get("heading") else 6
        width = x1 - x0 - 16
        size, height = self.fit(section, width, bottom - y - head_h - 10)
        rect = pdf.Rect(x0, y, x1, y + head_h + height + 10)
        self.panel(page, rect)
        if section.get("heading"):
            if centered:
                self.field(page, pdf.Rect(x0 + 8, y + 5, x1 - 8, y + 19), section["heading"].upper(), 9,
                           bold=True, multiline=False, align=1)
                page.draw_line((x0 + 8, y + 21), (x1 - 8, y + 21), color=(.6, .6, .6), width=0.5)
            else:
                page.draw_rect(pdf.Rect(x0 + 5, y + 5, x1 - 5, y + 27), color=INK, width=0.5, radius=0.1)
                self.field(page, pdf.Rect(x0 + 12, y + 8, x0 + 260, y + 24), section["heading"], 11,
                           bold=True, multiline=False)
                head_h = 30
                rect.y1 += 6
        if section.get("slots"):
            slots = section["slots"]
            page.insert_text((x1 - 243, y + 19), "Slots Total", fontname="helv", fontsize=9, color=INK)
            page.draw_rect(pdf.Rect(x1 - 185, y + 9, x1 - 150, y + 25), color=INK, width=0.6, radius=0.2)
            self.field(page, pdf.Rect(x1 - 183, y + 10, x1 - 152, y + 24), str(slots.get("total", "")), 10,
                       multiline=False, align=1)
            page.insert_text((x1 - 139, y + 19), "Slots Expended", fontname="helv", fontsize=9, color=INK)
            page.draw_rect(pdf.Rect(x1 - 52, y + 9, x1 - 17, y + 25), color=INK, width=0.6, radius=0.2)
            expended = slots.get("expended")
            self.field(page, pdf.Rect(x1 - 50, y + 10, x1 - 19, y + 24),
                       "" if expended is None else str(expended), 10, multiline=False, align=1)
        self.field(page, pdf.Rect(x0 + 8, y + head_h, x1 - 8, y + head_h + height), section["text"], size,
                   label=section.get("heading") or "Appendix text", spell_names=section.get("spell_names", ()))
        return rect.y1 + 12

    def ability_box(self, page, rect, heading, text):
        """One Fancy-style ability box in Dynamic's panel and heading style, with an editable body."""
        self.panel(page, rect)
        title = self.field(page, pdf.Rect(rect.x0 + 8, rect.y0 + 5, rect.x1 - 8, rect.y0 + 19), heading.upper(), 9,
                           bold=True, multiline=False, align=1)
        set_bold_field(page, title)
        page.draw_line((rect.x0 + 8, rect.y0 + 21), (rect.x1 - 8, rect.y0 + 21), color=(.6, .6, .6), width=0.5)
        body = pdf.Rect(rect.x0 + 8, rect.y0 + 24, rect.x1 - 8, rect.y1 - 6)
        size = 9.5
        while text and size > MIN_SIZE and appendix_height(text, size, body.width) > body.height:
            size -= 0.5
        if text and appendix_height(text, size, body.width) > body.height:
            raise Overflow(f"{heading!r} does not fit in its box at {MIN_SIZE} pt. Move part of it to a "
                           "section without a box, which goes on the continuation page.")
        self.field(page, body, text, size, label=heading)

    @staticmethod
    def box_heights(needs, total, default_share):
        """Split total between two stacked boxes: default_share for the first unless one needs more."""
        first = total * default_share
        if needs[0] > first:
            first = min(needs[0], total - needs[1])
        elif needs[1] > total - first:
            first = max(needs[0], total - needs[1])
        first = min(max(first, 60), total - 60)
        return first, total - first

    def dynamic_boxes(self, page, boxes):
        """Draw the four Fancy Character Abilities boxes, sized toward the content that needs room."""
        def need(key, width):
            text = boxes.get(key, "")
            return (appendix_height(text, 9.5, width - 16) if text else 40) + 30

        left, right = (36, 300), (312, 576)
        total = DYNAMIC_BOTTOM - DYNAMIC_TOP - GAP
        racial, background = need("racial", 264), need("background", 264)
        top_need = max(racial + background + GAP, need("class", 264))
        top, _ = self.box_heights((top_need, need("feats", 540)), total, 0.63)
        racial_h, _ = self.box_heights((racial, background), top - GAP, 0.66)
        split = DYNAMIC_TOP + racial_h
        top_end = DYNAMIC_TOP + top
        self.ability_box(page, pdf.Rect(left[0], DYNAMIC_TOP, left[1], split), ABILITY_BOXES["racial"],
                         boxes.get("racial", ""))
        self.ability_box(page, pdf.Rect(left[0], split + GAP, left[1], top_end), ABILITY_BOXES["background"],
                         boxes.get("background", ""))
        self.ability_box(page, pdf.Rect(right[0], DYNAMIC_TOP, right[1], top_end), ABILITY_BOXES["class"],
                         boxes.get("class", ""))
        self.ability_box(page, pdf.Rect(36, top_end + GAP, 576, DYNAMIC_BOTTOM), ABILITY_BOXES["feats"],
                         boxes.get("feats", ""))

    def dynamic_page(self, spec_page):
        spells = spec_page.get("kind") == "spells"
        number = (2 if self.spec.get("base") == "classic" else 1) if spells else 0
        page = self.template_page(DYNAMIC, number, [])
        if spells:
            self.dynamic_frame(page, spec_page.get("title", "DETAILED SPELLS").upper(),
                               f'{self.spec.get("base", "modern").title()} base layout')
            stats = spec_page.get("stats", {})
            for (x0, x1), key, label in zip(((44, 216), (220, 392), (396, 568)), ("ability", "dc", "attack"),
                                            ("SPELLCASTING ABILITY", "SPELL SAVE DC", "SPELL ATTACK BONUS")):
                page.draw_rect(pdf.Rect(x0, 63, x1, 85), color=INK, width=0.6, radius=0.2)
                self.field(page, pdf.Rect(x0 + 4, 64, x1 - 4, 75), str(stats.get(key, "")), 9, multiline=False, align=1)
                self.center(page, x0, x1, 82, label, bold=True, size=5.5)
        else:
            self.dynamic_frame(page, spec_page.get("title", "Character Abilities"))
            if "boxes" in spec_page:
                self.dynamic_boxes(page, spec_page["boxes"])
                return
        y = {"left": 110, "right": 110, "full": 110}
        for section in spec_page["sections"]:
            column = section.get("column", "full")
            if column == "full":
                top = max(y.values())
                end = self.dynamic_section(page, section, 36, 576, top, 745, centered=not spells)
                y = dict.fromkeys(y, end)
            else:
                x0, x1 = (36, 300) if column == "left" else (312, 576)
                y[column] = self.dynamic_section(page, section, x0, x1, y[column], 745)
                y["full"] = max(y["left"], y["right"])

    # ---------- Extended ----------
    def extended_page(self, spec_page):
        page = self.template_page(EXTENDED, 0, [])
        page.draw_rect(pdf.Rect(62, 70, 550, 90), color=BLUE, fill=BLUE)
        self.field(page, pdf.Rect(66, 72, 400, 88), spec_page.get("title", "Character Abilities").upper(), 11,
                   bold=True, multiline=False, color=(1, 1, 1))
        page.insert_text((420, 84), self.spec["name"], fontname="helv", fontsize=9, color=(1, 1, 1))
        y = 100
        for section in spec_page["sections"]:
            style = section.get("style", "band")
            if section.get("heading"):
                if style == "band":
                    page.draw_rect(pdf.Rect(62, y, 550, y + 20), color=LIGHT_BLUE, fill=LIGHT_BLUE)
                else:
                    page.draw_line((62, y), (550, y), color=BLUE, width=0.8)
                    page.draw_line((62, y), (62, y + 17), color=BLUE, width=0.8)
                self.field(page, pdf.Rect(66, y + 3, 546, y + 17), section["heading"].upper(), 11,
                           bold=style == "band", multiline=False)
                y += 24
            size, height = self.fit(section, 480, 740 - y)
            self.field(page, pdf.Rect(66, y, 546, y + height), section["text"], size,
                       label=section.get("heading") or "Appendix text", spell_names=section.get("spell_names", ()))
            y += height + 10

    def box_pages(self):
        """Turn Dynamic abilities pages with boxed sections into a box page plus a continuation."""
        pages = []
        for spec_page in self.spec["pages"]:
            boxed = [section for section in spec_page["sections"] if section.get("box")]
            if spec_page.get("kind", "abilities") != "abilities" or not boxed:
                pages.append(spec_page)
                continue
            boxes = {}
            for section in boxed:
                if section["box"] not in ABILITY_BOXES:
                    raise ValueError(f'Unknown box {section["box"]!r}: use one of {", ".join(ABILITY_BOXES)}.')
                text = section["text"].strip()
                if section.get("heading") and section["heading"] != ABILITY_BOXES[section["box"]]:
                    text = f'{section["heading"]}\n{text}'
                boxes[section["box"]] = "\n\n".join(filter(None, (boxes.get(section["box"]), text)))
            pages.append({**spec_page, "boxes": boxes, "sections": boxed})
            rest = [section for section in spec_page["sections"] if not section.get("box")]
            if rest:
                pages.append({**spec_page, "title": f'{spec_page.get("title", "Character Abilities")} (continued)',
                              "sections": rest})
        return pages

    def paginate(self):
        """Keep complete spells together and paginate other content when requested."""
        dynamic = self.spec["template"] == "dynamic"
        width, room, extra = (524, 615, 46) if dynamic else (480, 620, 34)
        pages = []
        for spec_page in self.box_pages() if dynamic else self.spec["pages"]:
            if "boxes" in spec_page:
                pages.append(spec_page)
                continue
            if not self.spec.get("auto_paginate") and not any(
                section.get("spell_names") for section in spec_page["sections"]
            ):
                pages.append(spec_page)
                continue
            current = {**spec_page, "sections": []}
            used = 0
            for section in spec_page["sections"]:
                blocks = pagination_blocks(section, width, room - extra)
                heading = section.get("heading", "")
                while blocks:
                    chunk = []
                    while blocks:
                        trial = chunk + [blocks[0]]
                        if chunk and used + extra + appendix_height("\n\n".join(trial), 9.5, width) > room:
                            break
                        chunk = trial
                        blocks.pop(0)
                    if used + extra + appendix_height("\n\n".join(chunk), 9.5, width) > room and current["sections"]:
                        pages.append(current)
                        current = {**spec_page, "title": f'{spec_page.get("title", "")} (continued)', "sections": []}
                        used = 0
                        blocks = chunk + blocks
                        continue
                    current["sections"].append({**section, "heading": heading, "text": "\n\n".join(chunk),
                                                "column": "full", "size": 9.5})
                    used += extra + appendix_height("\n\n".join(chunk), 9.5, width)
                    if section.get("slots"):
                        section = {**section, "slots": None}
                    heading = f"{section.get('heading')} (continued)" if section.get("heading") else ""
                    if blocks:
                        pages.append(current)
                        current = {**spec_page, "title": f'{spec_page.get("title", "")} (continued)', "sections": []}
                        used = 0
            if current["sections"]:
                pages.append(current)
        self.spec["pages"] = pages

    def render(self):
        self.paginate()
        for index, spec_page in enumerate(self.spec["pages"], 1):
            for section in spec_page["sections"]:
                section["_page"] = index
            if self.spec["template"] == "dynamic":
                self.dynamic_page(spec_page)
            else:
                self.extended_page(spec_page)


def render(spec, base_pdf, output):
    """Append the model-formatted pages in spec to base_pdf and save output."""
    if spec.get("template") not in ("dynamic", "extended"):
        raise ValueError(f'Unknown appendix template {spec.get("template")!r}: use "dynamic" or "extended". '
                         "Fancy layouts use the Fancy v4 fillable appendix, not this script.")
    if spec.get("base", "modern") not in ("classic", "modern"):
        raise ValueError(f'Unknown base {spec.get("base")!r}: use "classic" or "modern".')
    with pdf.open(base_pdf) as document:
        base_spells = {
            widget.field_value for page in document for widget in page.widgets()
            if is_spell_name_field(widget.field_name) and widget.field_value
        }
        for page_spec in spec["pages"]:
            if page_spec.get("kind") == "spells":
                for section in page_spec["sections"]:
                    if "spell_names" not in section:
                        # Older specs already use standalone spell headings in their text.
                        section["spell_names"] = [
                            line for line in section["text"].splitlines() if line.translate(PLAIN) in base_spells
                        ]
        Writer(document, spec).render()
        register_widgets(document)
        document.need_appearances(False)
        document.save(output, garbage=2, deflate=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("spec", type=Path, help="Model-formatted appendix JSON")
    parser.add_argument("base_pdf", type=Path, help="Filled base sheet")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output PDF path.")
    try:
        render(json.loads(args.spec.read_text(encoding="utf-8")), args.base_pdf, args.output)
    except Overflow as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
