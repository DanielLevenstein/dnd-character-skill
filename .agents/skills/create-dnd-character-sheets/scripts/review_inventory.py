"""Account for the controls on the actual PDF used for a final field review."""

import re

import pymupdf as pdf


def inventory(sheet, projected):
    """Return one row per blank or off widget, including non-text controls."""
    rows = []
    with pdf.open(sheet) as document:
        for number, page in enumerate(document, 1):
            widgets = list(page.widgets() or ())
            values = {w.field_name: w.field_value for w in widgets}
            recorded_slots = [int(match[1]) for key, value in {**values, **projected}.items()
                              if (match := re.fullmatch(r"spell_slots_(\d+)_total", key))
                              and str(value or "0").isdigit() and int(value or 0) > 0]
            for w in widgets:
                name = w.field_name
                checkbox = w.field_type == pdf.PDF_WIDGET_TYPE_CHECKBOX
                if not (w.field_value in (None, "") or (w.field_type in (pdf.PDF_WIDGET_TYPE_CHECKBOX, pdf.PDF_WIDGET_TYPE_BUTTON) and w.field_value == "Off")):
                    continue
                reason = ""
                spell = re.fullmatch(r"(spell_level_\d+_\d+)_(name|prepared)", name)
                attack = re.fullmatch(r"(attack_\d+)_(name|bonus|damage|notes)", name)
                slots = re.fullmatch(r"spell_slots_(\d+)_(total|expended)", name)
                if name in projected and projected[name] is not None:
                    reason = "Confirmed off" if checkbox and projected[name] is False else "Populate from notes"
                elif spell and not values.get(spell[1] + "_name") and not projected.get(spell[1] + "_name"):
                    reason = "Unused spell row"
                elif attack and not values.get(attack[1] + "_name") and not projected.get(attack[1] + "_name"):
                    reason = "Unused attack row"
                elif slots and recorded_slots and int(slots[1]) > max(recorded_slots):
                    reason = "Above recorded slot levels"
                rows.append((number, name, w.field_type_string, reason or "Review"))
    return rows


def inventory_markdown(rows):
    lines = ["| Page | PDF field | Control | Disposition |", "|---:|---|---|---|"]
    lines.extend(f"| {page} | `{name}` | {kind} | {reason} |" for page, name, kind, reason in rows)
    return "\n".join(lines)


def large_text_review(sheet, field_draft):
    """Compare every multiline or paragraph-sized text widget with the field JSON."""
    rows = []
    with pdf.open(sheet) as document:
        for number, page in enumerate(document, 1):
            for w in page.widgets():
                if w.field_type != pdf.PDF_WIDGET_TYPE_TEXT:
                    continue
                if not (w.field_flags & pdf.PDF_TX_FIELD_IS_MULTILINE or
                        (w.rect.width >= 90 and w.rect.height >= 30)):
                    continue
                stored = str(w.field_value or "").strip()
                visible = page.get_textbox(w.rect).strip()
                if stored and visible:
                    continue
                key = w.field_name
                value = field_draft["fields"].get(key)
                if stored or (value is not None and str(value).strip()):
                    action = "Repair rendering from the saved value"
                else:
                    action = "Ask whether to fill or leave blank"
                rows.append({"page": number, "field": key, "label": w.field_label or key,
                             "in_field_json": key in field_draft["fields"], "json_value": value,
                             "action": action})
    return rows


def save_large_text_review(sheet, field_draft, report, audit):
    import json

    from file_safety import check_new_output, source_for_draft, write_text
    check_new_output(report)
    check_new_output(audit)
    rows = large_text_review(source_for_draft(sheet, report), field_draft)
    lines = ["# Large empty text fields", "", f"Reviewed every page of {sheet.name}.", ""]
    for row in rows:
        label = row["label"].replace("_", " ")
        lines.append(f"- Page {row['page']}, **{label}** (`{row['field']}`) — {row['action']}.")
    if not rows:
        lines.append("All multiline and paragraph-sized text fields contain text.")
    for path in (report, audit):
        path.parent.mkdir(parents=True, exist_ok=True)
    write_text(report, "\n".join(lines) + "\n", encoding="utf-8")
    write_text(audit, json.dumps({"pdf": sheet.name, "large_empty_text_fields": rows},
                                indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return rows


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Check the final PDF against its saved field JSON.")
    for arg in ("pdf", "fields", "report", "audit"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    from file_safety import source_for_draft
    rows = save_large_text_review(args.pdf, json.loads(source_for_draft(args.fields, args.report).read_text()), args.report, args.audit)
    print(f"{len(rows)} large empty text fields: {args.report}")
