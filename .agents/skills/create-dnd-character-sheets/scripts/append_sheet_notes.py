"""Render confirmed Extended and Dynamic notes onto a filled base PDF."""

import argparse
from pathlib import Path

import pymupdf as pdf

from editable_appendix_fields import AppendixFields
from fill_base_sheet import (
    base_for,
    field_template,
    load_notes,
    read_field_draft,
    section,
    spell_entries,
    values_from_notes,
)
from normalize_classic_fields import register_widgets
from render_dynamic_spells import INK, LINE_HEIGHT, panel, render, wrapped_lines
from render_extended_word import append_extended_word


def append_appendix(
    base_pdf,
    destination,
    data,
    note,
    values,
    word_source=None,
    editable=False,
    field_draft=None,
):
    """Append only supplied content. Spell descriptions are sourced from Markdown."""
    if data["layout"].startswith("Extended"):
        if editable:
            if field_draft is None:
                raise ValueError(
                    "Editable Extended export requires a model-populated field draft."
                )
            read_field_draft(field_draft, field_template(data, note))
            if word_source is not None:
                raise ValueError(
                    "--word-source cannot be combined with editable Extended output."
                )
        else:
            if field_draft is not None:
                raise ValueError("--field-json requires --editable.")
            append_extended_word(
                base_pdf, destination, data, note, word_source=word_source
            )
            return
    elif word_source is not None or editable or field_draft is not None:
        raise ValueError(
            "--word-source, --editable, and --field-json are only for Extended exports."
        )

    with pdf.open(base_pdf) as document:
        if data["layout"].startswith("Default"):
            document.save(destination, garbage=2, deflate=True)
            return
        dynamic = data["layout"].startswith(("Dynamic", "Fancy Dynamic", "Fancy Extended"))
        fields = AppendixFields()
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
                        fields.add(page, 42, 53, 525, label, size=17, bold=True)
                        page.insert_text((42, 70), data["name"], fontsize=10, color=INK)
                        y = 94
                    if heading:
                        fields.add(page, 42, y, 525, heading, size=11, bold=True)
                        y += LINE_HEIGHT
                    count = min(len(lines), 1 + (730 - y) // LINE_HEIGHT)
                    fields.add(page, 42, y, 525, "\n".join(lines[:count]), lines=count)
                    del lines[:count]
                    y += count * LINE_HEIGHT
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
            for name, level, text, _ in entries:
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
                       first_page=len(document) + 1, base=base_for(data).lower(), editable=True)
                document.insert_pdf(spells)
        elif entries:
            write("Detailed Spells", [(name, text) for name, _, text, _ in entries])
        story = section(note, "Full Backstory")
        if story and not story.casefold().startswith("no backstory"):
            write("Full Backstory", [("", story)])
        citations = dict.fromkeys(source for _, _, _, sources in entries for source in sources)
        for contents in (section(note, "Sources"), section(note, "Spell text attribution")):
            for line in contents.splitlines():
                citation = line.strip().removeprefix("- ")
                if citation:
                    citations[citation] = None
        write("Sources", [("", "\n".join(citations))])
        fields.apply(document)
        register_widgets(document)
        document.need_appearances(False)
        document.save(destination, garbage=2, deflate=True)



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes", type=Path)
    parser.add_argument("base_pdf", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--word-source",
        type=Path,
        help="Use this Character Abilities DOCX for an Extended PDF export.",
    )
    parser.add_argument(
        "--editable",
        action="store_true",
        help="Render editable Extended appendix fields (requires model-generated --field-json).",
    )
    parser.add_argument(
        "--field-json",
        type=Path,
        help="Validated model-generated field JSON required with --editable.",
    )
    args = parser.parse_args()
    data, note = load_notes(args.notes)
    if not data["layout"].startswith(("Extended", "Dynamic", "Fancy Dynamic", "Fancy Extended")):
        parser.error("Choose Extended or Dynamic to render a notes appendix.")
    if args.output.exists():
        parser.error("Choose a new output PDF path.")
    if args.editable != (args.field_json is not None):
        parser.error("--editable and --field-json must be supplied together.")
    if (args.word_source or args.editable) and not data["layout"].startswith("Extended"):
        parser.error("--word-source and --editable are only for Extended exports.")
    if args.editable and args.word_source:
        parser.error("--word-source cannot be combined with --editable.")

    values = values_from_notes(data, note)
    with pdf.open(args.base_pdf) as base:
        values.update({w.field_name: w.field_value for page in base for w in page.widgets()
                       if w.field_name in {"spellcasting_ability", "spell_save_dc", "spell_attack_bonus"}
                       and w.field_value})
    append_appendix(
        args.base_pdf,
        args.output,
        data,
        note,
        values,
        word_source=args.word_source,
        editable=args.editable,
        field_draft=args.field_json,
    )


if __name__ == "__main__":
    main()
