"""Generate and validate deterministic PDFs from complete character fixtures."""

import argparse
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures/character_notes"
OUTPUT = ROOT / "output/test/character_sheets/deterministic"
SCRIPTS = ROOT / ".agents/skills/create-dnd-character-sheets/scripts"
sys.path.insert(0, str(SCRIPTS))

from append_sheet_notes import append_appendix
from fill_base_sheet import (
    base_for,
    fill,
    load_notes,
    missing_fields,
    section,
    spell_entries,
    values_from_notes,
)


def safe_stem(value):
    return re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-")


def next_version(stem):
    pattern = re.compile(rf"{re.escape(stem)}_(\d+)\.pdf")
    versions = [
        int(match[1])
        for path in OUTPUT.iterdir()
        if (match := pattern.fullmatch(path.name))
    ]
    return max(versions, default=0) + 1


def normalized(text):
    return " ".join(re.findall(r"[^\W_]+", text.casefold()))


def contains_complete_text(expected, actual):
    words = re.findall(r"[^\W_]+", expected.casefold())
    actual_words = re.findall(r"[^\W_]+", actual.casefold())
    compact_expected = "".join(words)
    compact_actual = "".join(actual_words)
    if compact_expected in compact_actual:
        return True

    max_inserted = max(8, len(words) // 50)
    for start, word in enumerate(actual_words):
        if word != words[0]:
            continue
        position = start + 1
        inserted = 0
        for expected_word in words[1:]:
            try:
                found = actual_words.index(expected_word, position)
            except ValueError:
                break
            inserted += found - position
            if inserted > max_inserted:
                break
            position = found + 1
        else:
            return True
    return False


def validate_pdf(path, data, note):
    with pdf.open(path) as document:
        if document.is_repaired or not document.page_count:
            raise ValueError("Generated PDF is empty or repaired.")
        text = normalized(" ".join(page.get_text() for page in document))
        widgets = {
            widget.field_name: widget
            for page in document
            for widget in page.widgets() or ()
        }
        for field, expected in (
            ("character_name", data["name"]),
            ("armor_class", data["ac"]),
        ):
            widget = widgets.get(field)
            if widget is None or widget.field_value != str(expected):
                raise ValueError(f"PDF field {field!r} does not contain {expected!r}.")
        if not data["layout"].startswith("Default"):
            story = section(note, "Full Backstory")
            if not story or not contains_complete_text(story, text):
                raise ValueError("The complete fixture backstory is missing from the PDF.")
            entries = spell_entries(note)
            for name, _, _, _ in entries:
                if normalized(name) not in text:
                    raise ValueError(f"Spell {name!r} is missing from the PDF.")
            if data["layout"].startswith("Extended"):
                for name, level, spell_text, _ in entries:
                    level_label = "Cantrip" if level == 0 else str(level)
                    expected_level = normalized(
                        f"{name} Spell Level: {level_label}"
                    )
                    if expected_level not in text:
                        raise ValueError(
                            f"Spell level for {name!r} is missing from the PDF."
                        )
                    if not contains_complete_text(spell_text, text):
                        raise ValueError(
                            f"Extended export summarized or omitted spell {name!r}."
                        )
                for key in (
                    "species_text",
                    "class_text",
                    "sub_text",
                    "feat",
                    "bg_text",
                    "book",
                ):
                    content = data.get(key)
                    if content and not contains_complete_text(content, text):
                        raise ValueError(
                            f"Extended export summarized or omitted {key}."
                        )


def generate(fixture):
    data, note = load_notes(fixture)
    values = values_from_notes(data, note)
    missing = missing_fields(data, note, values)
    if data["layout"].startswith("Extended"):
        missing = {
            field
            for field in missing
            if not re.fullmatch(r"spell_\d+_level", field)
        }
    if missing:
        return None, missing

    stem = safe_stem(
        f'{data["name"]}-Character-Sheet---{data["layout"]}'
    )
    with TemporaryDirectory(prefix=".fixture-", dir=OUTPUT) as temporary:
        workspace = Path(temporary)
        base_pdf = workspace / "base.pdf"
        candidate = workspace / "character-sheet.pdf"
        fill(base_for(data), values, base_pdf, casting=bool(data.get("casting")))
        append_appendix(base_pdf, candidate, data, note, values)
        validate_pdf(candidate, data, note)

        while True:
            destination = OUTPUT / f"{stem}_{next_version(stem)}.pdf"
            try:
                os.link(candidate, destination)
                return destination, set()
            except FileExistsError:
                continue


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    fixtures = {
        path.stem: path
        for path in sorted(FIXTURES.glob("*.md"))
        if path.is_file()
    }
    parser.add_argument(
        "--fixture",
        action="append",
        choices=fixtures,
        help="Run only the named fixture; repeat to select multiple fixtures.",
    )
    args = parser.parse_args()
    if not fixtures:
        parser.error(f"No Markdown fixtures found in {FIXTURES}.")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    passed = 0
    skipped = 0
    failed = 0
    for slug in args.fixture or fixtures:
        try:
            destination, missing = generate(fixtures[slug])
        except (OSError, ValueError, RuntimeError) as error:
            failed += 1
            print(f"FAIL {slug}: {error}", file=sys.stderr, flush=True)
        else:
            if missing:
                skipped += 1
                print(
                    f"SKIP {slug}: missing structured values: "
                    f"{', '.join(sorted(missing))}",
                    flush=True,
                )
            else:
                passed += 1
                print(f"PASS {slug}: {destination}", flush=True)

    print(f"Results: {passed} passed, {skipped} skipped, {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
