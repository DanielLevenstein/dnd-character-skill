"""Use solid-circle appearances for selected character sheet checkboxes."""

import pymupdf as pdf


def apply_circle_checkboxes(document, *, classic=False):
    """Keep each checkbox's state and give both states explicit appearances."""
    streams = {}

    def appearance(width, height, selected):
        key = width, height, selected
        if key in streams:
            return streams[key]
        xref = document.get_new_xref()
        document.update_object(
            xref,
            f"<< /Type /XObject /Subtype /Form /FormType 1 /BBox [0 0 {width} {height}] /Resources <<>> >>",
        )
        content = b""
        if selected:
            x, y = width / 2, height / 2
            r = min(width, height) * (0.5 if classic else 0.41)
            k = r * 0.5522847498
            content = (
                f"q 0 g {x+r:.4f} {y:.4f} m "
                f"{x+r:.4f} {y+k:.4f} {x+k:.4f} {y+r:.4f} {x:.4f} {y+r:.4f} c "
                f"{x-k:.4f} {y+r:.4f} {x-r:.4f} {y+k:.4f} {x-r:.4f} {y:.4f} c "
                f"{x-r:.4f} {y-k:.4f} {x-k:.4f} {y-r:.4f} {x:.4f} {y-r:.4f} c "
                f"{x+k:.4f} {y-r:.4f} {x+r:.4f} {y-k:.4f} {x+r:.4f} {y:.4f} c h f Q"
            ).encode("ascii")
        document.update_stream(xref, content)
        streams[key] = xref
        return xref

    for page in document:
        for widget in page.widgets():
            if widget.field_type != pdf.PDF_WIDGET_TYPE_CHECKBOX:
                continue
            on = widget.on_state()
            width, height = round(widget.rect.width, 3), round(widget.rect.height, 3)
            selected = appearance(width, height, True)
            unselected = appearance(width, height, False)
            document.xref_set_key(widget.xref, "AP", f"<< /N << /{on} {selected} 0 R /Off {unselected} 0 R >> >>")
            kind, value = document.xref_get_key(widget.xref, "MK")
            if kind == "xref":
                document.xref_set_key(int(value.split()[0]), "CA", "(l)")
            else:
                document.xref_set_key(widget.xref, "MK/CA", "(l)")
    document.need_appearances(False)
