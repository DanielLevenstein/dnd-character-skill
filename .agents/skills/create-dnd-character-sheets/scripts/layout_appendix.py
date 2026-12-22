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
        "size": 9.5,                             # optional body font size (prefer 8 or larger, min 6)
        "slots": {"total": 1, "expended": 0},    # optional editable slot pair
        "spell_names": ["Fire Bolt"]}           # spell heading lines in this text
     ]}
  ]
}

Dynamic spell pages use the v2 flowing layout by default ("spell_layout": "flow"): each spell
level starts with its full "DETAILED SPELLS - LEVEL N" header directly below the previous
level's last spell, drawn from Appendix Template Dynamic v2.pdf, and a level that does not fit
continues under a "(CONTINUED)" header on the next page. "spell_layout": "pages" fills the v1
template below instead, one page per level.

Dynamic is a fillable template, Appendix Template Dynamic v1.pdf: Character Abilities, Cantrips,
Level 1, Level 2, Level 3, then Backstory and Sources. The spell pages serve both bases; their
subtitle field names the base. The blank spell pages have one Spells field each; filling it splits the
text into a bold name field and a description field per spell. "spells" pages give every spell
level (one section per level, headed "Cantrips" or "Level N Spells") its own template page or
pages, under the full header "DETAILED SPELLS - CANTRIPS" or "DETAILED SPELLS - LEVEL N" with
the casting statistics, and "(CONTINUED)" on a level's later pages. Levels above 3 reuse the
Level 3 page with their own titles. The first page of each leveled spell level has editable
Slots Total and Slots Expended fields, left blank when the section gives no "slots". A spell
that does not fit on the rest of a page moves whole to the next page. A "text" page holding
only "Full Backstory" and "Sources" sections fills the Backstory and Sources page; a missing
one's box is removed. Other sections are drawn in Dynamic's style.

Dynamic "abilities" pages whose sections name a "box" use the Fancy Character Abilities
design in Dynamic's style: Racial Abilities (top left), Background (below it), Class
Abilities (top right, full height of the two), and Feats & Magic Items (full width at the
bottom). All four boxes are drawn, empty ones as editable blanks. The boxes grow toward the
content that needs room. Sections without a box on that page go on a continuation page.
"""

import argparse
import json
from math import ceil
from pathlib import Path
import re

import pymupdf as pdf

from font_limits import MIN_SIZE
from normalize_classic_fields import register_widgets
from pdf_spell_names import bold_spell_lines, is_spell_name_field, keep_border, set_bold_field

TEMPLATES = Path(__file__).resolve().parents[1] / "assets/templates"
DYNAMIC = TEMPLATES / "Appendix Template Dynamic v1.pdf"
DYNAMIC_FLOW = TEMPLATES / "Appendix Template Dynamic v2.pdf"
EXTENDED = TEMPLATES / "Appendix Template Extended.pdf"
INK = (0.14, 0.14, 0.14)
BLUE = (0.0824, 0.376, 0.51)
LIGHT_BLUE = (0.757, 0.894, 0.961)
FONT = pdf.Font("helv")
LEADING = 1.22
PLAIN = str.maketrans({"\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"', "\u2014": "-",
                       "\u2013": "-", "\u2212": "-", "\u00a0": " ", "\u2026": "..."})


# Fancy "Character Abilities" boxes, in the order they are drawn.
ABILITY_BOXES = {"racial": "Racial Abilities", "background": "Background",
                 "class": "Class Abilities", "feats": "Feats & Magic Items"}
DYNAMIC_TOP, DYNAMIC_BOTTOM, GAP = 110, 745, 12
# Fillable pages of Appendix Template Dynamic v1.pdf: 0 Character Abilities, 1 Cantrips,
# 2-4 Levels 1-3, 5 Backstory and Sources.
DYNAMIC_CANTRIPS_PAGE = 1
DYNAMIC_TEMPLATE_LEVELS = 3
DYNAMIC_BACKSTORY_PAGE = 5
# v2 (flowing) spell blocks: full header (62 pt) and a panel 70 pt below its top. The blocks on
# page 2 of the v2 template are the artwork: Cantrips at y 29, Level 1 at y 208.
FLOW_TOP, FLOW_BOTTOM, FLOW_GAP = 29, 745, 10
FLOW_OVERHEAD = 70 + 36 + 8 + FLOW_GAP  # header, panel title bar, panel padding, gap to the next block
FLOW_LABELS = {"SPELLCASTING ABILITY", "SPELL SAVE DC", "SPELL ATTACK BONUS", "Slots Total", "Slots Expended"}
BACKSTORY_HEADINGS = {"full backstory": "Dynamic_FullBackstory", "sources": "Dynamic_Sources"}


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


def extended_height(entry, size, width):
    # PDFKit redraws fractional font sizes at whole points. Each editable
    # description needs its own wrapping allowance, even in a shared section.
    return appendix_height(entry, ceil(size), width)


def spell_level(heading):
    """The spell level a Dynamic spell section heading names: 0 for Cantrips, else N, else None."""
    if re.match(r"\s*cantrips\b", heading or "", re.IGNORECASE):
        return 0
    match = re.match(r"\s*level\s+(\d+)\b", heading or "", re.IGNORECASE)
    return int(match[1]) if match else None


def spell_page_title(title, level, continued=False):
    """Dynamic spell page title: the page title followed by the spell level."""
    base = re.sub(r"\s*\(continued\)\s*$", "", title or "Detailed Spells", flags=re.IGNORECASE)
    if level is not None:
        base = f"{base} - {'Cantrips' if level == 0 else f'Level {level}'}"
    return f"{base}" if continued else base


BLANK_LINES = 3


def leave_room(entry, spell_names):
    """Add empty lines below a spell name that has no description, for the player to fill in."""
    name, *rest = entry.split("\n")
    rest = [line for line in rest if line.strip()]
    if name not in spell_names or any(not line.casefold().startswith("granted by:") for line in rest):
        return entry
    return "\n".join([name, *[""] * BLANK_LINES, *rest])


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
        return [leave_room(text[start:end].strip("\n"), spell_names)
                for start, end in zip(boundaries, boundaries[1:])]

    blocks = []
    for paragraph in text.split("\n\n"):
        blocks.extend(paragraph.split("\n") if appendix_height(paragraph, 9.5, width) > room else [paragraph])
    return blocks


class Writer:
    def __init__(self, document, spec):
        self.doc, self.spec, self.count = document, spec, 0

    def field(self, page, rect, value, size, bold=False, multiline=True, align=0, color=INK,
              label=None, spell_names=(), name=None):
        if size < MIN_SIZE:
            raise Overflow(f"{label or name or 'Appendix field'} requires at least {MIN_SIZE} pt.")
        self.count += 1
        widget = pdf.Widget()
        widget.field_type = pdf.PDF_WIDGET_TYPE_TEXT
        widget.field_name = name or f"appendix_{self.count:03d}"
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
        return self.fit_widget(page, annotation.xref, label, spell_names)

    def fit_widget(self, page, xref, label=None, spell_names=()):
        """Shrink a filled field's text until it all shows, then bold its spell name lines."""
        widget = page.load_widget(xref)
        rect = widget.rect
        if label and widget.field_value:
            expected = "".join(widget.field_value.split())
            while "".join(page.get_textbox(rect).split()) != expected:
                if widget.text_fontsize <= MIN_SIZE:
                    raise Overflow(
                        f"{label!r} on page {page.number + 1} does not render in full. "
                        "Split the section or move it to a larger field."
                    )
                widget.text_fontsize = max(MIN_SIZE, widget.text_fontsize - 0.5)
                keep_border(widget).update()
            if spell_names:
                bold_spell_lines(page, widget, (name.translate(PLAIN) for name in spell_names))
        return page.load_widget(xref)

    def fit(self, section, width, room):
        """Return (size, height) for the body text, shrinking toward MIN_SIZE if needed."""
        size = float(section.get("size", 9.5))
        while True:
            measure = extended_height if self.spec["template"] == "extended" else appendix_height
            height = measure(section["text"], size, width)
            if height <= room or size <= MIN_SIZE:
                break
            size = max(MIN_SIZE, size - 0.5)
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

    # ---------- Dynamic fillable template pages ----------
    def fillable_page(self, number, rename):
        """Append a fillable Dynamic template page, renaming its fields with rename(old_name)."""
        with pdf.open(DYNAMIC) as template:
            for widget in template[number].widgets():
                template.xref_set_key(widget.xref, "T", pdf.get_pdf_str(rename(widget.field_name)))
            self.doc.insert_pdf(template, from_page=number, to_page=number, widgets=True)
        page = self.doc[-1]
        page.insert_text((560, 766), str(len(self.doc)), fontname="helv", fontsize=9, color=INK)
        return page, {widget.field_name: widget for widget in page.widgets()}

    def set_field(self, page, widget, value, bold=False, center=None):
        """Fill a single-line template field. center=(x0, x1) spans the field across that box and
        centers its text (Q=1 for editors; MuPDF draws saved appearances left-aligned, so the
        saved text is moved to the middle)."""
        widget = keep_border(widget)
        widget.field_value = str(value).translate(PLAIN)
        if center:
            widget.rect = pdf.Rect(center[0], widget.rect.y0, center[1], widget.rect.y1)
        widget.update()
        if bold:
            set_bold_field(page, page.load_widget(widget.xref))
        if center:
            document = page.parent
            document.xref_set_key(widget.xref, "Q", "1")
            width = pdf.get_text_length(widget.field_value, fontname="hebo" if bold else "helv",
                                        fontsize=widget.text_fontsize)
            appearance = int(document.xref_get_key(widget.xref, "AP/N")[1].split()[0])
            stream = re.sub(rb"(BT\n(?:[^\n]*\n)*?)[\d.]+ ([\d.]+ Td)",
                            lambda m: m[1] + b"%.2f " % max(0, (widget.rect.width - width) / 2) + m[2],
                            document.xref_stream(appearance), count=1)
            document.update_stream(appearance, stream)

    def dynamic_spell_page(self, spec_page, section):
        """One spell level page (or a continuation) filled into the Dynamic template."""
        level, start = section["_level"], section.get("_level_start", False)
        base = self.spec.get("base", "modern")
        number = DYNAMIC_CANTRIPS_PAGE + min(level, DYNAMIC_TEMPLATE_LEVELS)
        key = "Cantrips" if level == 0 else f"Level{level}"
        self.level_pages = getattr(self, "level_pages", {})
        self.level_pages[key] = self.level_pages.get(key, 0) + 1
        suffix = "" if self.level_pages[key] == 1 else f"_{self.level_pages[key]}"
        page, fields = self.fillable_page(number, lambda name: f"Dynamic_{key}{suffix}_{name.rsplit('_', 1)[1]}")
        field = lambda part: fields[f"Dynamic_{key}{suffix}_{part}"]
        page.insert_text((42, 100), self.spec["name"], fontname="helv", fontsize=8, color=INK)
        self.set_field(page, field("Heading"), spec_page.get("title", "Detailed Spells").upper(), bold=True,
                       center=(36, 576))
        self.set_field(page, field("Title"), section.get("heading") or "", bold=True)
        self.set_field(page, field("Base"), f"{base.title()} base layout", center=(150, 462))
        stats = spec_page.get("stats", {})
        for part, stat, box in (("CastingAbility", "ability", (48, 212)), ("CastingDC", "dc", (224, 388)),
                                ("CastingAttack", "attack", (400, 564))):
            self.set_field(page, field(part), stats.get(stat, ""), center=box)
        if level:
            if start:
                slots = section.get("slots") or {}
                for part, value, box in (("SlotsTotal", slots.get("total"), (393, 424)),
                                         ("SlotsExpended", slots.get("expended"), (526, 557))):
                    self.set_field(page, field(part), "" if value is None else value, center=box)
            else:
                # A level's continuation page has no second slot pair.
                for part in ("SlotsTotal", "SlotsExpended"):
                    page.delete_widget(field(part))
                bar = next((d.get("fill") for d in page.get_drawings()
                            if d.get("fill") and round(d["rect"].y0) == 109 and d["rect"].width > 500), (1, 1, 1))
                page.draw_rect(pdf.Rect(325, 113, 566, 132), color=None, fill=bar, overlay=True)
        body = keep_border(field("Spells"))
        body.field_value = section["text"].translate(PLAIN)
        body.text_fontsize = float(section.get("size", 9.5))
        body.update()
        self.fit_widget(page, body.xref, label=section.get("heading") or "Spells",
                        spell_names=section.get("spell_names", ()))

    def flow_artwork(self):
        """Drawings and labels of the Cantrips and leveled spell blocks on the v2 template."""
        if not hasattr(self, "_flow_art"):
            with pdf.open(DYNAMIC_FLOW) as template:
                page = template[1]
                drawings = page.get_drawings()
                labels = [s for b in page.get_text("dict")["blocks"] for l in b.get("lines", ())
                          for s in l["spans"] if s["text"].strip() in FLOW_LABELS]
            art = {}
            for kind, top in (("cantrips", 29), ("level", 208)):
                art[kind] = (top, [d for d in drawings if top - 3 <= d["rect"].y0 and d["rect"].y1 <= top + 166],
                             [s for s in labels if top <= s["bbox"][1] <= top + 166])
            self._flow_art = art
        return self._flow_art

    @staticmethod
    def replay(page, drawing, dy, stretch_from, stretch):
        def move(point):
            return pdf.Point(point.x, point.y + dy + (stretch if point.y > stretch_from else 0))
        shape = page.new_shape()
        for item in drawing["items"]:
            if item[0] == "l":
                shape.draw_line(move(item[1]), move(item[2]))
            elif item[0] == "re":
                shape.draw_rect(pdf.Rect(move(item[1].tl), move(item[1].br)))
            elif item[0] == "c":
                shape.draw_bezier(*(move(point) for point in item[1:5]))
            elif item[0] == "qu":
                quad = item[1]
                shape.draw_quad(pdf.Quad(move(quad.ul), move(quad.ur), move(quad.ll), move(quad.lr)))
        shape.finish(fill=drawing.get("fill"), color=drawing.get("color"), width=drawing.get("width") or 0,
                     closePath=drawing.get("closePath", False), even_odd=drawing.get("even_odd", False),
                     lineJoin=drawing.get("lineJoin") or 0, dashes=drawing.get("dashes"))
        shape.commit()

    def flow_spell_page(self, spec_page):
        """One page of v2 flowing spell blocks: each section gets the full header, then its panel."""
        self.doc.new_page(width=612, height=792)
        page = self.doc[-1]
        page.draw_line((36, 750), (576, 750), color=INK, width=0.45)
        page.insert_text((36, 766), "CHARACTER SHEET / APPENDIX", fontname="helv", fontsize=8, color=INK)
        page.insert_text((560, 766), str(len(self.doc)), fontname="helv", fontsize=9, color=INK)
        page.insert_text((42, 22), self.spec["name"], fontname="helv", fontsize=8, color=INK)
        base = self.spec.get("base", "modern")
        stats = spec_page.get("stats", {})
        top = FLOW_TOP
        for section in spec_page["sections"]:
            level, start = section["_level"], section.get("_level_start", False)
            key = "Cantrips" if level == 0 else f"Level{level}"
            self.level_pages = getattr(self, "level_pages", {})
            self.level_pages[key] = self.level_pages.get(key, 0) + 1
            prefix = f"Dynamic_{key}" + ("" if self.level_pages[key] == 1 else f"_{self.level_pages[key]}")
            size, height = self.fit(section, 524, FLOW_BOTTOM - top - FLOW_OVERHEAD + FLOW_GAP)
            source_top, drawings, labels = self.flow_artwork()["cantrips" if level == 0 else "level"]
            stretch = height + 44 - 95  # the template panel is 95 pt tall
            for drawing in drawings:
                if not start and level and drawing["rect"].x0 > 380 and drawing["rect"].height < 20:
                    continue  # a continuation has no second slot pair
                self.replay(page, drawing, top - source_top, source_top + 110, stretch)
            for span in labels:
                if not start and span["text"].startswith("Slots"):
                    continue
                font = "hebo" if "Bold" in span["font"] else "helv"
                page.insert_text((span["origin"][0], span["origin"][1] - source_top + top), span["text"],
                                 fontname=font, fontsize=span["size"], color=INK)
            title = "DETAILED SPELLS - " + ("CANTRIPS" if level == 0 else f"LEVEL {level}")
            title += "" if start or (level == 0 and not section.get("heading", "").endswith("(continued)")) \
                else " (CONTINUED)"

            def add(part, rect, value, size=9, bold=False, center=None):
                widget = self.field(page, pdf.Rect(rect), "", size, multiline=False, name=f"{prefix}_{part}")
                self.set_field(page, widget, value, bold=bold, center=center)

            add("Heading", (40, top + 4, 572, top + 20), title, 11, True, (40, 572))
            add("Base", (150, top + 20, 462, top + 32), f"{base.title()} base layout", 9, center=(150, 462))
            for part, stat, (x0, x1) in (("CastingAbility", "ability", (48, 212)), ("CastingDC", "dc", (224, 388)),
                                         ("CastingAttack", "attack", (400, 564))):
                add(part, (x0, top + 35, x1, top + 46), stats.get(stat, ""), center=(x0, x1))
            add("Title", (48, top + 79, 320, top + 97), section.get("heading") or "", 11, True)
            if start and level:
                slots = section.get("slots") or {}
                for part, value, (x0, x1) in (("SlotsTotal", slots.get("total"), (393, 424)),
                                              ("SlotsExpended", slots.get("expended"), (526, 557))):
                    add(part, (x0, top + 81, x1, top + 95), "" if value is None else value, 10, center=(x0, x1))
            self.field(page, pdf.Rect(44, top + 106, 568, top + 106 + height), section["text"], size,
                       label=section.get("heading") or "Spells", spell_names=section.get("spell_names", ()),
                       name=f"{prefix}_Spells")
            top += FLOW_OVERHEAD + height

    def backstory_sections(self, spec_page):
        """{field: text} when a Dynamic text page holds only Full Backstory and Sources that fit the
        template's Backstory and Sources page; otherwise None."""
        if self.spec["template"] != "dynamic" or spec_page.get("kind", "abilities") != "text":
            return None
        texts = {}
        for section in spec_page["sections"]:
            name = BACKSTORY_HEADINGS.get((section.get("heading") or "").strip().casefold())
            if name is None or name in texts:
                return None
            texts[name] = section["text"]
        with pdf.open(DYNAMIC) as template:
            rects = {w.field_name: w.rect for w in template[DYNAMIC_BACKSTORY_PAGE].widgets()}
        for name, text in texts.items():
            if appendix_height(text, MIN_SIZE, rects[name].width) > rects[name].height:
                return None
        return texts

    def dynamic_backstory_page(self, texts):
        page, fields = self.fillable_page(DYNAMIC_BACKSTORY_PAGE, lambda name: name)
        page.insert_text((42, 100), self.spec["name"], fontname="helv", fontsize=8, color=INK)
        for name, area, heading in (("Dynamic_FullBackstory", pdf.Rect(30, 102, 582, 590), "Sources"),
                                    ("Dynamic_Sources", pdf.Rect(30, 590, 582, 748), "Full Backstory")):
            if name in texts:
                widget = keep_border(fields[name])
                widget.field_value = texts[name].translate(PLAIN)
                widget.update()
                self.fit_widget(page, widget.xref, label=name.split("_", 1)[1])
            else:
                # Like Fancy: drop an unused box, and name the page after what remains.
                page.delete_widget(fields[name])
                page.add_redact_annot(area, fill=(1, 1, 1))
                page.apply_redactions(images=pdf.PDF_REDACT_IMAGE_NONE,
                                      graphics=pdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED)
                self.set_field(page, fields["Dynamic_Backstory_Heading"], heading, bold=True, center=(36, 576))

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
        page.insert_text((42, 100), self.spec["name"], fontname="helv", fontsize=8, color=INK)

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
        if section.get("slots") or section.get("_level_start"):
            slots = section.get("slots") or {}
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
            size = max(MIN_SIZE, size - 0.5)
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
        sections = spec_page["sections"]
        if spells and self.flow() and sections and all(s.get("_level") is not None for s in sections):
            self.flow_spell_page(spec_page)
            return
        if spells and len(sections) == 1 and sections[0].get("_level") is not None:
            self.dynamic_spell_page(spec_page, sections[0])
            return
        if (texts := self.backstory_sections(spec_page)) is not None:
            self.dynamic_backstory_page(texts)
            return
        # Template pages: 0 abilities, 1-3 Modern spells, 4-6 Classic spells (Cantrips, Level 1, Level 2).
        number = (4 if self.spec.get("base") == "classic" else 1) if spells else 0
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
            for entry in section.get("_entries", [section["text"]]):
                size, height = self.fit({**section, "text": entry}, 480, 740 - y)
                self.field(page, pdf.Rect(66, y, 546, y + height), entry, size,
                           label=section.get("heading") or "Appendix text", spell_names=section.get("spell_names", ()))
                y += height
            y += 10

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

    def flow(self):
        return self.spec.get("spell_layout", "flow") == "flow"

    def paginate(self):
        """Keep complete spells together and paginate other content when requested."""
        dynamic = self.spec["template"] == "dynamic"
        width, room, extra = (524, 615, 46) if dynamic else (480, 620, 34)
        pages = []
        for spec_page in self.box_pages() if dynamic else self.spec["pages"]:
            if "boxes" in spec_page or self.backstory_sections(spec_page) is not None:
                pages.append(spec_page)
                continue
            level_pages = dynamic and spec_page.get("kind") == "spells"
            if not level_pages and not self.spec.get("auto_paginate") and not any(
                section.get("spell_names") for section in spec_page["sections"]
            ):
                pages.append(spec_page)
                continue
            flow = level_pages and self.flow()
            if flow:
                width, room, extra = 524, FLOW_BOTTOM - FLOW_TOP + FLOW_GAP, FLOW_OVERHEAD
            current = {**spec_page, "sections": []}
            used = 0
            for section in spec_page["sections"]:
                blocks = pagination_blocks(section, width, room - extra)
                heading = section.get("heading", "")
                level = spell_level(heading) if level_pages else None
                continued_title = (spell_page_title(spec_page.get("title"), level, continued=True) if level is not None
                                   else f'{spec_page.get("title", "")}')
                if level is not None:
                    if not flow:
                        # v1: every spell level starts on its own page under the full header.
                        if current["sections"]:
                            pages.append(current)
                        current = {**spec_page, "title": spell_page_title(spec_page.get("title"), level),
                                   "sections": []}
                        used = 0
                    section = {**section, "_level": level, "_level_start": level > 0}
                separate = not dynamic and section.get("spell_names")

                def chunk_height(entries):
                    if separate:
                        return sum(extended_height(entry, 9.5, width) for entry in entries)
                    measure = appendix_height if dynamic else extended_height
                    return measure("\n\n".join(entries), 9.5, width)

                while blocks:
                    chunk = []
                    while blocks:
                        trial = chunk + [blocks[0]]
                        if chunk and used + extra + chunk_height(trial) > room:
                            break
                        chunk = trial
                        blocks.pop(0)
                    if used + extra + chunk_height(chunk) > room and current["sections"]:
                        pages.append(current)
                        current = {**spec_page, "title": continued_title, "sections": []}
                        used = 0
                        blocks = chunk + blocks
                        continue
                    current["sections"].append({**section, "heading": heading, "text": "\n\n".join(chunk),
                                                "column": "full", "size": 9.5})
                    if separate:
                        current["sections"][-1]["_entries"] = chunk
                    used += extra + chunk_height(chunk)
                    if section.get("slots") or section.get("_level_start"):
                        section = {**section, "slots": None, "_level_start": False}
                    heading = f"{section.get('heading')}" if section.get("heading") else ""
                    if blocks:
                        pages.append(current)
                        current = {**spec_page, "title": continued_title, "sections": []}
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
