"""Generate and verify versioned PDFs for the confirmed character fixtures."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import pymupdf as pdf

from e2e_pdf_layouts import BASES, DEFAULT_MODEL, ROOT, SKILL, run_codex, validate_form_index

sys.path.insert(0, str(ROOT / SKILL / "scripts"))
from append_sheet_notes import append_appendix
from fill_base_sheet import base_for, field_names, fill, load_notes, missing_fields, values_from_notes

FIXTURES = ROOT / "tests/fixtures/character_notes"
TEST_ROOT = ROOT / "output/test"
SHEETS = TEST_ROOT / "character_sheets"
MODEL_OUTPUT = Path("test/character_sheets")
DETAIL_PROBES = {
    "Barbra Bard": ("safest route", "whenever it takes damage", "before she delivers the lecture"),
    "Granite Guard": ("Longsword", "Remarkable Athlete"),
    "Fighting Fred": ("Greataxe", "Second Wind"),
    "Fancy Feather": ("the next 24 hours", "for each spell slot level above 1", "Lantern Fen"),
    "Wired Wizard": ("a thin sheet of lead", "creates one more dart", "each spell slot level above 1", "Sella"),
    "Dynamic Duo": ("Ivo",),
}


def normalized(text):
    return " ".join(re.findall(r"[^\W_]+", text.casefold()))


def validate_fixture(path, data, note, *, base_only=False):
    character = data["name"]
    probes = DETAIL_PROBES.get(character, ())
    layout = data["layout"]
    base = "Classic" if layout.endswith("Classic") else "Modern"
    _, name, armor, backstory, casting = BASES[base]
    base_pages = 2 if base == "Modern" or not data.get("casting") else 3
    is_default = base_only or layout.startswith("Default ")
    with pdf.open(path) as document:
        if document.is_repaired or not len(document):
            raise AssertionError("Expected an intact PDF.")
        if not is_default and len(document) <= base_pages:
            raise AssertionError("Expected an appendix after the base sheet.")
        if is_default and not 1 <= len(document) <= base_pages:
            raise AssertionError("Default export must contain only applicable base pages.")
        validate_form_index(document)
        required = [(name, data["name"]), (armor, str(data["ac"]))]
        if data.get("casting"):
            required.append((casting, data["casting"]))
        if base == "Classic" and len(document) > 1:
            required.append((backstory, None))
        if marker := data.get("backstory_marker"):
            if len(document) <= backstory[0]:
                raise AssertionError("Expected the base sheet backstory page.")
            required.append((backstory, marker))
        for (index, field), expected in required:
            page = document[index]
            widget = next((item for item in page.widgets() if item.field_name == field), None)
            if widget is None or widget.field_flags & pdf.PDF_FIELD_IS_READ_ONLY:
                raise AssertionError(f"Expected editable {base} field {field!r} on page {index + 1}.")
            if expected is not None and (
                (expected != str(widget.field_value).strip() if (index, field) != backstory
                 else expected not in (widget.field_value or ""))
                or expected not in page.get_textbox(widget.rect)
            ):
                raise AssertionError(f"{field} must store and display {expected!r}.")

        pages = list(document)
        for page in pages:
            page.get_pixmap()
        appendix = pages[base_pages:]
        text = normalized(" ".join(page.get_text() for page in appendix))
        if not data.get("casting"):
            if any(
                widget.field_name.startswith(("Dynamic_Level", "spell_level_"))
                for page in pages
                for widget in page.widgets()
            ) or "detailed spells" in text or "slots expended" in text:
                raise AssertionError("The noncaster export includes a spellcasting page or slot tracker.")
        if is_default:
            base_text = f" {normalized(' '.join(page.get_text() for page in pages))} "
            for entry in probes if layout.startswith("Default ") else ():
                if f" {normalized(entry)} " not in base_text:
                    raise AssertionError(f"The rendered base sheet is missing {entry!r}.")
            return
        spell_notes = note.split("## Spellcasting", 1)[1].split("## Full Backstory", 1)[0]
        spell_names = [
            heading for heading in re.findall(r"^#{3,4} (.+)$", spell_notes, re.MULTILINE)
            if heading not in ("Cantrips", "Level 1 spells", "Spellbook and Preparation")
        ]
        if layout.startswith("Extended") and base == "Classic" and data.get("casting"):
            if any(list(page.widgets()) for page in appendix):
                raise AssertionError("Extended Classic needs a static appendix.")
            spell_page = f" {normalized(pages[2].get_text())} "
            for spell in spell_names:
                if f" {normalized(spell)} " not in spell_page:
                    raise AssertionError(f"The Classic spell summary is missing {spell!r}.")
        for entry in ["Full Backstory", *spell_names, *probes]:
            if f" {normalized(entry)} " not in f" {text} ":
                raise AssertionError(f"The rendered appendix is missing {entry!r}.")
        if character == "Fancy Feather":
            for tracker, value in (("SlotsTotal", "3"), ("SlotsExpended", "0")):
                field = f"Dynamic_Level1_{tracker}"
                matches = [(p, w) for p in appendix for w in p.widgets() if w.field_name == field]
                if len(matches) != 1:
                    raise AssertionError(f"Expected exactly one slot tracker {field}.")
                page, widget = matches[0]
                if (widget.field_flags & pdf.PDF_FIELD_IS_READ_ONLY or widget.field_value != value
                        or page.get_textbox(widget.rect).strip() != value):
                    raise AssertionError(f"Expected editable, visible slot count {field} = {value}.")


def next_version(folder, stem):
    pattern = re.compile(rf"{re.escape(stem)}_(\d+)\.pdf")
    versions = [int(match[1]) for path in folder.iterdir() if (match := pattern.fullmatch(path.name))]
    return max(versions, default=1 if (folder / f"{stem}.pdf").exists() else 0) + 1


def run_fixture(args, fixture, *, model_assisted=True):
    data, note = load_notes(fixture)
    base = base_for(data)
    values = values_from_notes(data, note)
    missing = missing_fields(data, note, values)
    if missing and not model_assisted:
        return None, missing

    stem = f'{data["name"].replace(" ", "-")}-Character-Sheet---{data["layout"].replace(" ", "-")}'
    with TemporaryDirectory(prefix=f".{fixture.stem}-", dir=TEST_ROOT) as run:
        directory = Path(run)
        target_dir = directory / MODEL_OUTPUT
        target_dir.mkdir(parents=True)
        if missing:
            log_dir = TEST_ROOT / "logs"
            log_dir.mkdir(exist_ok=True)
            log = log_dir / f"{directory.name.lstrip('.')}.log"
            shutil.copy2(fixture, directory / fixture.name)
            allowed = field_names(base) - values.keys()
            if not data.get("casting"):
                allowed = {field for field in allowed if not field.startswith("spell")}
            payload = {"known": values, "required": sorted(missing), "allowed": sorted(allowed)}
            (directory / "fields.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
            prompt = (
                f"Read {fixture.name} and fields.json. Write missing-fields.json as a JSON object "
                "of values for missing PDF fields only. Include all required fields. You may also "
                "fill allowed fields when the notes supply a value. Derive arithmetic from confirmed "
                "values and summarize confirmed backstory in its field. Use strings or numbers for "
                "text and true or false for checkboxes. A Classic spell checkbox ends in _prepared, "
                "and armor training, proficiency and shield fields are also checkboxes. Do not "
                "invent character choices, edit notes, overwrite known values, or generate any PDF. "
                "Keep backstory markers and use concise values for narrow fields."
            )
            try:
                run_codex(args, directory, prompt, log)
                extra = json.loads((directory / "missing-fields.json").read_text(encoding="utf-8"))
                if not isinstance(extra, dict) or extra.keys() - set(payload["allowed"]):
                    raise ValueError("Model returned an unknown field or changed a known value.")
                if remaining := missing - {k for k, v in extra.items() if v not in (None, "")}:
                    raise ValueError(f"Model left required fields blank: {', '.join(sorted(remaining))}.")
                values.update(extra)
            except subprocess.CalledProcessError as error:
                raise RuntimeError(f"Codex exited with status {error.returncode}. See {log}.") from error
            except subprocess.TimeoutExpired as error:
                raise RuntimeError(f"Codex timed out after {error.timeout} seconds. See {log}.") from error
            except (OSError, ValueError) as error:
                raise RuntimeError(f"{error} See {log}.") from error

        base_pdf = directory / "base.pdf"
        fill(base, values, base_pdf, casting=bool(data.get("casting")))
        candidate = target_dir / f"{stem}_{next_version(SHEETS, stem)}.pdf"
        if model_assisted:
            append_appendix(base_pdf, candidate, data, note, values)
            published_folder = SHEETS
        else:
            candidate = base_pdf
            published_folder = SHEETS / "deterministic"
            published_folder.mkdir(exist_ok=True)
        validate_fixture(candidate, data, note, base_only=not model_assisted)
        published = published_folder / f"{stem}_{next_version(published_folder, stem)}.pdf"
        while True:
            try:
                os.link(candidate, published)
                return published, set()
            except FileExistsError:
                published = published_folder / f"{stem}_{next_version(published_folder, stem)}.pdf"


def main(*, model_assisted=True):
    parser = argparse.ArgumentParser(description=__doc__)
    if model_assisted:
        parser.add_argument("--codex", default=os.environ.get("CODEX_BIN") or shutil.which("codex"))
        parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Codex model (default: {DEFAULT_MODEL}).")
        parser.add_argument("--timeout", type=int, default=600)
    fixtures = {path.stem: path for path in sorted(FIXTURES.glob("*.md")) if path.is_file()}
    parser.add_argument("--fixture", action="append", choices=fixtures, help="Select a fixture by its Markdown filename stem.")
    args = parser.parse_args()
    if not fixtures:
        parser.error(f"No Markdown fixtures found in {FIXTURES}.")
    if model_assisted and not args.codex:
        parser.error("Install and sign in to Codex CLI, or set CODEX_BIN to its executable.")
    SHEETS.mkdir(parents=True, exist_ok=True)
    passed = True
    for slug in args.fixture or fixtures:
        try:
            result, missing = run_fixture(args, fixtures[slug], model_assisted=model_assisted)
        except (AssertionError, OSError, RuntimeError, ValueError) as error:
            passed = False
            print(f"FAIL {slug}: {error}", file=sys.stderr, flush=True)
        else:
            if missing:
                print(f"SKIP {slug}: {', '.join(sorted(missing))}", flush=True)
            else:
                print(f"PASS {slug}: {result}", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
