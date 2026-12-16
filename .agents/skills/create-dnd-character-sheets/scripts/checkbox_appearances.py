"""Match selected checkbox appearances to the printed character sheet controls.

A selected checkbox is filled in completely, never just marked with a check glyph (Daniel, 2026-12-08).
That rule covers every sheet the skill fills: Classic, Modern, Christmas and custom templates made
from a player's upload (Daniel, 2026-12-16). Circles and diamonds get a solid fill that sits inside
the printed outline; square boxes such as Heroic Inspiration get a solid square (a check mark would
also be acceptable there, but the skill fills them).
"""

from math import isclose
import pymupdf as pdf


def diamond_outlines(page):
    """Find the four curved tips of the Modern template's printed diamonds."""
    def radial_tip(tip, control, center):
        def aligned(a, b):
            return isclose(a, b, abs_tol=0.01)

        return (
            aligned(tip.x, center.x) and aligned(tip.x, control.x)
            or aligned(tip.y, center.y) and aligned(tip.y, control.y)
        )

    outlines = []
    for drawing in page.get_drawings():
        rect, curves = drawing["rect"], drawing["items"]
        if not (7 <= rect.width <= 10 and 7 <= rect.height <= 10 and len(curves) == 4):
            continue
        center = (rect.tl + rect.br) / 2
        if all(curve[0] == "c" and radial_tip(curve[1], curve[2], center) for curve in curves):
            outlines.append((center, curves))
    return outlines


def diamond_fill(rect, center, curves):
    def coordinates(point):
        # Fit just inside the printed outline and keep its original alignment.
        point = center + (point - center) * 0.9
        return f"{point.x - rect.x0:.4f} {rect.y1 - point.y:.4f}"

    start = coordinates(curves[0][1])
    sides = " ".join(" ".join(coordinates(p) for p in curve[2:]) + " c" for curve in curves)
    return f"q 0 g {start} m {sides} h f Q".encode("ascii")


def circle_fill(width, height, classic):
    x, y = width / 2, height / 2
    r = min(width, height) * (0.5 if classic else 0.41)
    k = r * 0.5522847498
    return (
        f"q 0 g {x+r:.4f} {y:.4f} m "
        f"{x+r:.4f} {y+k:.4f} {x+k:.4f} {y+r:.4f} {x:.4f} {y+r:.4f} c "
        f"{x-k:.4f} {y+r:.4f} {x-r:.4f} {y+k:.4f} {x-r:.4f} {y:.4f} c "
        f"{x-r:.4f} {y-k:.4f} {x-k:.4f} {y-r:.4f} {x:.4f} {y-r:.4f} c "
        f"{x+k:.4f} {y-r:.4f} {x+r:.4f} {y-k:.4f} {x+r:.4f} {y:.4f} c h f Q"
    ).encode("ascii")


def printed_shape(rect, drawings):
    """Return ("circle" | "square", outline rect) for an outline printed around a checkbox, or None.

    The outline must be centred on the widget and about its size. An outline made only of curves is a
    circle; one made of a rectangle or straight lines is a square box."""
    center = (rect.tl + rect.br) / 2
    for drawing in drawings:
        outline = drawing["rect"]
        if not (0.5 * rect.width <= outline.width <= 1.6 * rect.width
                and 0.5 * rect.height <= outline.height <= 1.6 * rect.height):
            continue
        if abs((outline.tl + outline.br) / 2 - center) > max(1.5, 0.2 * rect.width):
            continue
        kinds = {item[0] for item in drawing["items"]}
        if kinds == {"c"}:
            return "circle", outline
        if kinds and kinds <= {"re", "l", "qu"}:
            return "square", outline
    return None


def outline_circle_fill(rect, outline):
    """A solid circle just inside a printed round outline, in widget coordinates."""
    center = (outline.tl + outline.br) / 2
    r = min(outline.width, outline.height) * 0.41
    k = r * 0.5522847498
    x, y = center.x - rect.x0, rect.y1 - center.y
    return (
        f"q 0 g {x+r:.4f} {y:.4f} m "
        f"{x+r:.4f} {y+k:.4f} {x+k:.4f} {y+r:.4f} {x:.4f} {y+r:.4f} c "
        f"{x-k:.4f} {y+r:.4f} {x-r:.4f} {y+k:.4f} {x-r:.4f} {y:.4f} c "
        f"{x-r:.4f} {y-k:.4f} {x-k:.4f} {y-r:.4f} {x:.4f} {y-r:.4f} c "
        f"{x+k:.4f} {y-r:.4f} {x+r:.4f} {y-k:.4f} {x+r:.4f} {y:.4f} c h f Q"
    ).encode("ascii")


def square_fill(rect, box, inset):
    """A solid square filling a box (printed outline or the widget's own border), in widget coordinates."""
    x0, x1 = box.x0 - rect.x0 + inset, box.x1 - rect.x0 - inset
    y0, y1 = rect.y1 - box.y1 + inset, rect.y1 - box.y0 - inset
    return f"q 0 g {x0:.4f} {y0:.4f} {x1 - x0:.4f} {y1 - y0:.4f} re f Q".encode("ascii")


def apply_checkbox_appearances(document, *, classic=False, printed_shapes=False, keep_look=False):
    """Keep each checkbox's state and give both states explicit appearances.

    Classic and Modern keep their released look (filled circles, Modern's filled diamonds).
    printed_shapes=True (Christmas and custom templates) also matches the outline printed under each
    box: a filled circle in a printed circle, a filled square in a printed square, a filled square
    inside a widget's own border, and a filled circle when nothing is drawn.
    keep_look=True (custom templates) keeps the widget's own unselected appearance, such as a border
    or background it draws itself, and paints the fill on top of it for the selected state."""
    streams = {}

    def appearance(width, height, content, background=None):
        key = width, height, content, background
        if key in streams:
            return streams[key]
        xref = document.get_new_xref()
        resources = f"<< /XObject << /Bg {background} 0 R >> >>" if background else "<<>>"
        if background:
            content = b"q /Bg Do Q " + content
        document.update_object(
            xref,
            f"<< /Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 {width} {height}] /Resources {resources} >>",
        )
        document.update_stream(xref, content)
        streams[key] = xref
        return xref

    for page in document:
        diamonds = [] if classic else diamond_outlines(page)
        drawings = page.get_drawings() if printed_shapes else []
        for widget in page.widgets():
            if widget.field_type != pdf.PDF_WIDGET_TYPE_CHECKBOX:
                continue
            on = widget.on_state()
            width, height = round(widget.rect.width, 3), round(widget.rect.height, 3)
            center = (widget.rect.tl + widget.rect.br) / 2
            diamond = next(((p, curves) for p, curves in diamonds if abs(center - p) < 1), None)
            shape = None if diamond or not printed_shapes else printed_shape(widget.rect, drawings)
            border = (widget.border_width or 0) if widget.border_color else 0
            if diamond:
                content, caption = diamond_fill(widget.rect, *diamond), "(u)"
            elif shape and shape[0] == "circle":
                content, caption = outline_circle_fill(widget.rect, shape[1]), "(l)"
            elif shape:
                inset = max(1.0, 0.15 * min(shape[1].width, shape[1].height))
                content, caption = square_fill(widget.rect, shape[1], inset), "(n)"
            elif printed_shapes and border:
                content, caption = square_fill(widget.rect, widget.rect, border + 1), "(n)"
            else:
                content, caption = circle_fill(width, height, classic), "(l)"
            background = None
            if keep_look:
                kind, value = document.xref_get_key(widget.xref, "AP/N/Off")
                if kind == "xref" and document.xref_stream(int(value.split()[0])):
                    background = int(value.split()[0])
            selected = appearance(width, height, content, background)
            unselected = background or appearance(width, height, b"")
            document.xref_set_key(widget.xref, "AP", f"<< /N << /{on} {selected} 0 R /Off {unselected} 0 R >> >>")
            kind, value = document.xref_get_key(widget.xref, "MK")
            if kind == "xref":
                document.xref_set_key(int(value.split()[0]), "CA", caption)
            else:
                document.xref_set_key(widget.xref, "MK/CA", caption)
    document.need_appearances(False)
