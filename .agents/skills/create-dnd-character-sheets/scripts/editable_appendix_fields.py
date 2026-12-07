"""Apply AcroForm fields to text regions reserved by an appendix layout."""

import pymupdf as pdf


class AppendixFields:
    def __init__(self, prefix="appendix"):
        self.prefix = prefix
        self.regions = []

    def add(self, page, x, baseline, width, text, *, size=10, bold=False, lines=1):
        """Reserve space during layout, then populate the widget in the final pass."""
        if text.strip():
            rect = pdf.Rect(x - 1, baseline - size - 2, x + width,
                            baseline + 3 + (lines - 1) * 13)
            self.regions.append((page.number, rect, text, size, bold, lines > 1))

    def apply(self, document):
        for index, (number, rect, text, size, bold, multiline) in enumerate(self.regions, 1):
            page = document[number]
            widget = pdf.Widget()
            widget.field_type = pdf.PDF_WIDGET_TYPE_TEXT
            widget.field_name = f"{self.prefix}_text_{index:04d}"
            widget.rect = rect
            widget.field_value = text
            widget.text_font = "HeBo" if bold else "Helv"
            widget.text_fontsize = size
            widget.text_color = (0.14, 0.14, 0.14)
            widget.border_width = 0
            if multiline:
                widget.field_flags = pdf.PDF_TX_FIELD_IS_MULTILINE
            page.add_widget(widget)
