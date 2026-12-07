"""Render confirmed Extended and Fancy Dynamic notes onto a filled base PDF."""

import argparse
from pathlib import Path

import pymupdf as pdf

from fill_base_sheet import base_for, load_notes, section, spell_entries, values_from_notes
from normalize_classic_fields import register_widgets
from render_dynamic_spells import BODY_SIZE, INK, LINE_HEIGHT, panel, render, wrapped_lines


def append_appendix(base_pdf, destination, data, note, values):
    """Append only supplied content. Spell descriptions are sourced from Markdown."""
    with pdf.open(base_pdf) as document:
        if data["layout"].startswith("Default"):
            document.save(destination, garbage=2, deflate=True)
            return
        dynamic = data["layout"].startswith("Fancy Dynamic")
        entries = list(spell_entries(note))

        def write(title, paragraphs):
            pending = [(label, list(wrapped_lines(text))) for label, text in paragraphs if text.strip()]
            if not pending:
                return
            first_page = len(document)
            page = None
            for heading, lines in pending:
                while lines:
                    if page is None or y > 703:
                        page = document.new_page(width=612, height=792)
                        if dynamic:
                            panel(page, pdf.Rect(32, 28, 580, 750), 6 if base_for(data) == "Modern" else 9)
                        label = title if page.number == first_page else f"{title} (continued)"
                        page.insert_text((42, 53), label, fontsize=17, fontname="hebo", color=INK)
                        page.insert_text((42, 70), data["name"], fontsize=10, color=INK)
                        y = 94
                    if heading:
                        page.insert_text((42, y), heading, fontsize=11, fontname="hebo", color=INK)
                        y += LINE_HEIGHT
                    while lines and y <= 730:
                        line = lines.pop(0)
                        if line:
                            page.insert_text((42, y), line, fontsize=BODY_SIZE, color=INK)
                        y += LINE_HEIGHT
                    if lines:
                        page = None
                    y += 8

        features = [(title, data.get(key, "")) for title, key in (
            ("Species", "species_text"), ("Class", "class_text"), ("Subclass", "sub_text"),
            ("Background", "bg_text"), ("Feats", "feat"),
        )]
        features.append(("Spellbook and Preparation", data.get("book", "")))
        source_features = section(note, "Features")
        if source_features:
            features.append(("", source_features.replace("### ", "")))
        write("Character Abilities", features)
        if dynamic and entries:
            groups = {}
            for name, level, text in entries:
                if level is None:
                    raise ValueError(f"Dynamic spell {name!r} needs a spell level.")
                group = groups.setdefault(level, {"level": level, "spells": []})
                group["spells"].append({"name": name, "text": text})
            for level, total in enumerate(data.get("slots", []), 1):
                group = groups.setdefault(level, {"level": level, "spells": []})
                group.update(total=total, expended=0 if "0 expended" in note else None)
            with pdf.open() as spells:
                render(spells, {"character": data["name"], "ability": values["spellcasting_ability"],
                               "save_dc": values["spell_save_dc"], "attack_bonus": values["spell_attack_bonus"],
                               "levels": list(groups.values())},
                       first_page=len(document) + 1, base=base_for(data).lower())
                document.insert_pdf(spells)
        elif entries:
            write("Detailed Spells", [(name, text) for name, _, text in entries])
        story = section(note, "Full Backstory")
        if story and not story.casefold().startswith("no backstory"):
            write("Full Backstory", [("", story)])
        attribution = section(note, "Spell text attribution")
        if attribution:
            page = document[-1]
            room = pdf.Rect(42, 751, 576, 790)
            if page.insert_textbox(room, attribution, fontsize=7, color=INK) < 0:
                write("Sources", [("", attribution)])
        register_widgets(document)
        document.need_appearances(False)
        document.save(destination, garbage=2, deflate=True)



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes", type=Path)
    parser.add_argument("base_pdf", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data, note = load_notes(args.notes)
    if not data["layout"].startswith(("Extended", "Fancy Dynamic")):
        parser.error("Choose Extended or Fancy Dynamic to render a notes appendix.")
    if args.output.exists():
        parser.error("Choose a new output PDF path.")
    values = values_from_notes(data, note)
    with pdf.open(args.base_pdf) as base:
        values.update({w.field_name: w.field_value for page in base for w in page.widgets()
                       if w.field_name in {"spellcasting_ability", "spell_save_dc", "spell_attack_bonus"}
                       and w.field_value})
    append_appendix(args.base_pdf, args.output, data, note, values)


if __name__ == "__main__":
    main()
