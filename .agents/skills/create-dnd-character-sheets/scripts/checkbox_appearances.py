"""Match selected checkbox appearances to the printed character sheet controls."""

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


def apply_checkbox_appearances(document, *, classic=False):
    """Keep each checkbox's state and give both states explicit appearances."""
    streams = {}

    def appearance(width, height, content):
        key = width, height, content
        if key in streams:
            return streams[key]
        xref = document.get_new_xref()
        document.update_object(
            xref,
            f"<< /Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 {width} {height}] /Resources <<>> >>",
        )
        document.update_stream(xref, content)
        streams[key] = xref
        return xref

    for page in document:
        diamonds = [] if classic else diamond_outlines(page)
        for widget in page.widgets():
            if widget.field_type != pdf.PDF_WIDGET_TYPE_CHECKBOX:
                continue
            on = widget.on_state()
            width, height = round(widget.rect.width, 3), round(widget.rect.height, 3)
            center = (widget.rect.tl + widget.rect.br) / 2
            diamond = next(((p, curves) for p, curves in diamonds if abs(center - p) < 1), None)
            content = diamond_fill(widget.rect, *diamond) if diamond else circle_fill(width, height, classic)
            caption = "(u)" if diamond else "(l)"
            selected = appearance(width, height, content)
            unselected = appearance(width, height, b"")
            document.xref_set_key(widget.xref, "AP", f"<< /N << /{on} {selected} 0 R /Off {unselected} 0 R >> >>")
            kind, value = document.xref_get_key(widget.xref, "MK")
            if kind == "xref":
                document.xref_set_key(int(value.split()[0]), "CA", caption)
            else:
                document.xref_set_key(widget.xref, "MK/CA", caption)
    document.need_appearances(False)
