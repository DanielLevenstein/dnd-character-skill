"""Set rich text and a matching saved appearance on editable spell descriptions."""

from html import escape
import re

import pymupdf as pdf


TEXT_RUN = re.compile(rb"^/[^\s]+ (\d+(?:\.\d+)?) Tf\n\((.*)\) Tj$", re.MULTILINE)
BOLD_FONT = pdf.Font("hebo").buffer


def is_spell_name_field(name):
    """Recognize Classic and Modern spell-list widget names."""
    return re.fullmatch(r"spell_(?:level_\d_)?\d+_name", name) is not None


def bold_spell_lines(page, widget, spell_names):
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
