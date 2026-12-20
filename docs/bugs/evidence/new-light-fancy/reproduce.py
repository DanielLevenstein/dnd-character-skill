"""Replay the saved Fancy Modern inputs without touching any player draft."""
import json
from pathlib import Path
from tempfile import mkdtemp

import fixture_population as runner

here = Path(__file__).resolve().parent
root = runner.ROOT / "output/test"
root.mkdir(parents=True, exist_ok=True)
work = Path(mkdtemp(prefix="new-light-fancy-replay-", dir=root))
data, note = runner.load_notes(here / "new-light.md")
fields = runner.field_template(data, note)["fields"]
values = {key: value for key, value in fields.items() if value is not None}
base = work / "base.pdf"
runner.fill("Modern", values, base, casting=True)
data.update(json.loads((here / "appendix.json").read_text(encoding="utf-8")))
sheet = work / "reproduction.pdf"
runner.render_fancy(data, note, base, sheet)
print(sheet, flush=True)
with runner.pdf.open(sheet) as doc:
    for index, page in enumerate(doc, 1):
        fields = [w for w in page.widgets() if w.field_type == runner.pdf.PDF_WIDGET_TYPE_TEXT]
        print(f"Page {index}: {sum(bool(w.field_value) for w in fields)}/{len(fields)} populated text fields")
        page.get_pixmap().save(work / f"page-{index}.png")
runner.validate_pdf(sheet, data, note)
