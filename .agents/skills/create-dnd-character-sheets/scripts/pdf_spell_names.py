"""Show spell names in bold while keeping them editable.

- Fancy keeps each spell column as one field: `bold_spell_lines_rich` stores rich text (/RV) and
  a matching saved appearance with the names in bold.
- Dynamic and Extended may split sections: `bold_spell_lines` gives each spell its own
  description field and its name its own single-line field whose font is Helvetica-Bold.
  Viewers that redraw fields from value and font still show those names in bold.
- Single-line spell name fields on the base sheet are set to Helvetica-Bold the same way.
"""

from file_safety import check_output
from html import escape
import re

import pymupdf as pdf


TEXT_RUN = re.compile(rb"^/[^\s]+ (\d+(?:\.\d+)?) Tf\n\((.*)\) Tj$", re.MULTILINE)
BOLD_FONT = pdf.Font("hebo").buffer
PLACEHOLDER = " "


def fancy_template_key(name):
    """Use the template key for page-local lookup only. Keep unique PDF field names."""
    if name.startswith("Appendix_SpellContinuation_"):
        return re.sub(r" \[\d+\]$", "", name)
    return name


def is_fancy_column(name):
    return bool(re.fullmatch(r"Appendix_(?:DetailedSpells|SpellContinuation)_(?:Left|Right)",
                             fancy_template_key(name)))


def is_spell_name_field(name):
    """Recognize Classic and Modern spell-list widget names."""
    return re.fullmatch(r"spell_(?:level_\d_)?\d+_name", name) is not None


def _reload(page, xref):
    return next(w for w in page.widgets() if w.xref == xref)


def keep_border(widget):
    """Restore the saved border width before widget.update(). PyMuPDF reloads a widget whose
    border is 0 as width 1, and the redrawn text then wraps 2 pt narrower than it was laid out."""
    kind, width = widget.parent.parent.xref_get_key(widget.xref, "BS/W")
    if kind != "null":
        widget.border_width = float(width)
    return widget


def _resolve(document, xref, path):
    """Follow path (keys separated by /) from object xref, creating missing dictionaries.

    Returns (holder_xref, direct_path): direct_path leads from holder_xref to the target
    dictionary with no indirect references on the way, as xref_set_key requires."""
    keys, direct = path.split("/"), []
    for key in keys:
        here = "/".join([*direct, key])
        kind, value = document.xref_get_key(xref, here)
        if kind == "xref":
            xref, direct = int(value.split()[0]), []
        else:
            if kind == "null":
                document.xref_set_key(xref, here, "<<>>")
            direct.append(key)
    return xref, "/".join(direct)


def _helvetica_bold(document):
    """A base-14 Helvetica-Bold font registered as /HeBo in the form's default resources."""
    holder, path = _resolve(document, document.pdf_catalog(), "AcroForm/DR/Font")
    key = f"{path}/HeBo" if path else "HeBo"
    kind, value = document.xref_get_key(holder, key)
    if kind == "xref":
        return int(value.split()[0])
    xref = document.get_new_xref()
    document.update_object(xref, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold "
                                 "/Encoding /WinAnsiEncoding >>")
    document.xref_set_key(holder, key, f"{xref} 0 R")
    return xref


def set_bold_field(page, widget, width=None):
    """Make a single-line text field use Helvetica-Bold in both its font setting and its
    saved appearance, so every viewer shows it bold, even after redrawing or editing it."""
    document = page.parent
    text = (widget.field_value or "").strip()
    size = widget.text_fontsize or 10
    width = width or widget.rect.width
    length = pdf.get_text_length(text, fontname="hebo", fontsize=size)
    widget.text_fontsize = min(size, size * (width - 4) / max(length, 1))
    widget.update()
    widget = _reload(page, widget.xref)
    font = _helvetica_bold(document)
    kind, value = document.xref_get_key(widget.xref, "DA")
    da = value if kind == "string" else f"0 g /Helv {widget.text_fontsize:g} Tf"
    document.xref_set_key(widget.xref, "DA", pdf.get_pdf_str(re.sub(r"/\S+ (\S+ Tf)", r"/HeBo \1", da)))
    _, reference = document.xref_get_key(widget.xref, "AP/N")
    appearance = int(reference.split()[0])
    stream = re.sub(rb"/[A-Za-z0-9]+ (\d+(?:\.\d+)? Tf)", rb"/HeBo \1", document.xref_stream(appearance))
    document.update_stream(appearance, stream)
    holder, path = _resolve(document, appearance, "Resources/Font")
    document.xref_set_key(holder, f"{path}/HeBo" if path else "HeBo", f"{font} 0 R")


def _add_text_field(page, template, name, value, rect, multiline):
    widget = pdf.Widget()
    widget.field_type = pdf.PDF_WIDGET_TYPE_TEXT
    widget.field_name = name
    widget.field_value = value
    widget.text_font = "Helv"
    widget.text_fontsize = template.text_fontsize
    widget.text_color = template.text_color
    widget.border_width = 0
    widget.rect = rect
    if multiline:
        widget.field_flags = pdf.PDF_TX_FIELD_IS_MULTILINE
    return page.load_widget(page.add_widget(widget).xref)


def bold_spell_lines(page, widget, spell_names):
    """Bold spell names for Dynamic, Extended and the base sheet (see the module docstring).

    A multiline section is split into one description field per spell, each starting with a
    one-space line that its bold name field covers. Each spell is its own field, so a viewer
    that redraws fields with different line spacing can't push later names out of place.
    """
    names = set(spell_names)
    if not widget.field_flags & pdf.PDF_TX_FIELD_IS_MULTILINE:
        if widget.field_value and widget.field_value.strip() in names:
            set_bold_field(page, widget)
        return
    lines = widget.field_value.splitlines()
    starts = [index for index, line in enumerate(lines) if line in names]
    if not starts:
        return
    # Find where MuPDF drew each name line, and how far the first line sits below the top.
    drawn = sorted(((" ".join(span["text"] for span in line["spans"]).strip(), pdf.Rect(line["bbox"]))
                    for block in page.get_text("dict", clip=widget.rect)["blocks"]
                    for line in block.get("lines", ())), key=lambda item: (item[1].y0, item[1].x0))
    if not drawn:
        raise ValueError(f"{widget.field_name} has no visible text to bold.")
    offset = drawn[0][1].y0 - widget.rect.y0
    places, position = [], 0
    for index in starts:
        while position < len(drawn) and drawn[position][0] != lines[index]:
            position += 1
        if position == len(drawn):
            raise ValueError(f"Spell headings do not fit in {widget.field_name}: {lines[index]}.")
        places.append(drawn[position][1])
        position += 1

    rect, base = pdf.Rect(widget.rect), widget.field_name
    tops = [bbox.y0 - offset for bbox in places]
    segments = []
    for number, index in enumerate(starts):
        stop = starts[number + 1] if number + 1 < len(starts) else len(lines)
        bottom = tops[number + 1] if number + 1 < len(starts) else rect.y1
        segments.append((lines[index], "\n".join([PLACEHOLDER, *lines[index + 1:stop]]).rstrip(),
                         pdf.Rect(rect.x0, tops[number], rect.x1, bottom), places[number]))
    prefix = "\n".join(lines[:starts[0]]).strip()
    if prefix:
        widget.field_value = "\n".join(lines[:starts[0]])
        widget.rect = pdf.Rect(rect.x0, rect.y0, rect.x1, tops[0])
        keep_border(widget).update()
    for number, (heading, text, box, bbox) in enumerate(segments, 1):
        if number == 1 and not prefix:
            widget.field_value, widget.rect = text, box
            keep_border(widget).update()
            description = _reload(page, widget.xref)
        else:
            description = _add_text_field(page, widget, f"{base}_spell_{number}_text", text, box, True)
        added = _add_text_field(page, description, f"{base}_spell_{number}", heading,
                                pdf.Rect(rect.x0, bbox.y0 - 2, rect.x1, bbox.y1 + 2), False)
        # Line the name up with the line it covers, then switch it to bold.
        shown = [pdf.Rect(line["bbox"]) for block in page.get_text("dict", clip=added.rect)["blocks"]
                 for line in block.get("lines", ()) if heading in "".join(s["text"] for s in line["spans"])]
        if shown:
            shift = bbox.y0 - shown[0].y0
            added.rect = pdf.Rect(added.rect.x0, added.rect.y0 + shift, added.rect.x1, added.rect.y1 + shift)
        set_bold_field(page, added)


def bold_spell_lines_rich(page, widget, spell_names):
    """Bold spell names inside one multiline field (Fancy): rich text plus a matching saved
    appearance. Acrobat keeps the bold when editing; viewers that ignore rich text and redraw
    fields from their value, such as macOS Preview, show the names in regular weight."""
    lines = widget.field_value.splitlines()
    headings = set(spell_names).intersection(lines)
    if not headings:
        return

    document = page.parent
    _, reference = document.xref_get_key(widget.xref, "AP/N")
    appearance = int(reference.split()[0])
    # MuPDF writes each Helvetica line as a WinAnsi PDF string in a text run.
    escaped_headings = {}
    for heading in headings:
        literal = heading.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        escaped_headings[literal.encode("cp1252")] = heading
    remaining = headings.copy()

    def bold(match):
        heading = escaped_headings.get(match[2])
        if heading is None:
            return match[0]
        remaining.discard(heading)
        size = float(match[1])
        width = pdf.get_text_length(heading, fontname="hebo", fontsize=size)
        size = min(size, size * (widget.rect.width - 6) / max(width, 1))
        return b"/HeBo %g Tf\n(" % size + match[2] + b") Tj"

    stream = TEXT_RUN.sub(bold, document.xref_stream(appearance))
    if remaining:
        raise ValueError(f"Spell headings do not fit in {widget.field_name}: {', '.join(sorted(remaining))}.")
    # Embed the bold face so viewers do not substitute a regular-weight font.
    font_xref = page.insert_font(fontname="SpellBold", fontbuffer=BOLD_FONT, set_simple=True)
    _, font_file = document.xref_get_key(font_xref, "FontDescriptor/FontFile3")
    if font_file != "null":
        # MuPDF labels embedded CFF as CID-keyed even for a simple Type 1 font.
        document.xref_set_key(int(font_file.split()[0]), "Subtype", "/Type1C")
    document.xref_set_key(appearance, "Resources/Font/HeBo", f"{font_xref} 0 R")
    document.update_stream(appearance, stream)

    style = f"font-family:Helvetica;font-size:{widget.text_fontsize:g}pt"
    body = "".join(
        f'<p><span style="font-weight:bold">{escape(line)}</span></p>'
        if line in headings else f"<p>{escape(line)}</p>"
        for line in lines
    )
    rich_text = f'<body xmlns="http://www.w3.org/1999/xhtml" style="{style}">{body}</body>'
    document.xref_set_key(widget.xref, "Ff", str(widget.field_flags | (1 << 25)))
    document.xref_set_key(widget.xref, "RV", pdf.get_pdf_str(rich_text))
    document.xref_set_key(widget.xref, "DS", pdf.get_pdf_str(style))


def bold_fancy_spells(source, output, extra_names=()):
    """Bold every spell name in the filled Fancy appendix fields of source and save output.

    Spell names come from the base sheet's spell list plus extra_names. Each name must be on
    its own line at the start of its entry. Works with any field names, including continuation
    boxes. Returns the number of appendix fields updated.
    """
    with pdf.open(source) as document:
        names = {widget.field_value.strip() for page in document for widget in page.widgets()
                 if is_spell_name_field(widget.field_name) and widget.field_value}
        names.update(name.strip() for name in extra_names)
        updated = 0
        for page in document:
            if "APPENDIX" not in page.get_text():
                continue  # Only the Fancy appendix pages, never the base sheet.
            for xref in [w.xref for w in page.widgets()]:
                widget = next((w for w in page.widgets() if w.xref == xref), None)
                if (widget is None or widget.field_type != pdf.PDF_WIDGET_TYPE_TEXT
                        or not widget.field_flags & pdf.PDF_TX_FIELD_IS_MULTILINE or not widget.field_value):
                    continue
                if not names.intersection(widget.field_value.splitlines()):
                    continue
                # Drop earlier rich text and rebuild the plain appearance, so re-running is safe.
                for key in ("RV", "DS"):
                    document.xref_set_key(widget.xref, key, "null")
                document.xref_set_key(widget.xref, "Ff", str(widget.field_flags & ~(1 << 25)))
                widget = _reload(page, widget.xref)
                widget.field_value = widget.field_value
                widget.update()
                bold_spell_lines_rich(page, widget, names)
                updated += 1
        if names and not updated:
            raise ValueError("No appendix field has a spell name on its own line. Pass names with --spell.")
        document.need_appearances(False)
        check_output(output)
        document.save(output, garbage=2, deflate=True)
    return updated


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Bold the spell names in a filled Fancy v4 appendix.")
    parser.add_argument("source", help="PDF with the Fancy spell columns filled")
    parser.add_argument("output", help="Where to save the PDF with bold spell names")
    parser.add_argument("--spell", action="append", default=[],
                        help="A spell name that is not on the base sheet's spell list (repeatable)")
    args = parser.parse_args()
    count = bold_fancy_spells(args.source, args.output, args.spell)
    print(f"Bolded spell names in {count} Fancy spell column(s): {args.output}")


if __name__ == "__main__":
    main()
