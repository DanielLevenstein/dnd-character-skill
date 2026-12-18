import os
from pathlib import Path
import unittest

import pymupdf as pdf


# The release script validates its temporary output before publishing it.
TEMPLATES = Path(os.environ.get("DND_TEST_DOWNLOADS", Path(__file__).resolve().parents[2] / "dist/templates"))


class DistributionTemplateTests(unittest.TestCase):
    def test_blank_downloads_have_no_selected_buttons(self):
        downloads = sorted(TEMPLATES.glob("*.pdf"))
        self.assertTrue(downloads, f"No PDF downloads found in {TEMPLATES}")
        # Existing extras such as the holiday sheet survive a normal release.
        if existing := os.environ.get("DND_TEST_EXISTING"):
            generated = {path.name for path in downloads}
            downloads.extend(path for path in sorted(Path(existing).glob("*.pdf")) if path.name not in generated)
        button_types = (pdf.PDF_WIDGET_TYPE_CHECKBOX, pdf.PDF_WIDGET_TYPE_RADIOBUTTON)
        for path in downloads:
            count = 0
            with pdf.open(path) as document:
                for page in document:
                    for widget in page.widgets(types=button_types):
                        count += 1
                        with self.subTest(file=path.name, page=page.number + 1, field=widget.field_name):
                            # Readers may use the saved appearance, field value or reset default.
                            self.assertIn(widget.field_value, (None, "", "Off"))
                            for key in ("AS", "V", "DV", "Parent/V", "Parent/DV"):
                                state = document.xref_get_key(widget.xref, key)
                                self.assertIn(state, (("null", "null"), ("name", "/Off")), key)
            self.assertGreater(count, 0, f"No form buttons found in {path.name}")
