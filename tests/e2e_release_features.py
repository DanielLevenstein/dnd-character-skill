"""End-to-end checks for the Christmas 2026 release features, run the way a fresh chat session runs them.

Every step calls the skill's own command-line scripts by path, from a new, empty working folder (no
repository files in it), with the player's files arriving as uploads. Nothing here needs a model;
the handwriting reading is covered by tests/e2e_handwriting.py with a live vision model.

    python3 tests/e2e_release_features.py

Checks (one PASS or FAIL line each):
  uploads      uploads copied byte-for-byte into input/uploads/, originals untouched, a second upload reused
  templates    template from upload: PDF -> Custom template, Word -> Word template, bundled Christmas PDF
               recognised, image -> Default Modern fallback (never Classic); a second intake reuses it
  versions     every export is a new numbered draft in output/character_sheets/drafts/; an earlier version is never replaced
  christmas    Gaston on "Default Christmas": all three pages, spells on page 3, new page titles
  model-notes  inline notes stay off the sheet; with Model Notes, `sheet_text.py check --notes` passes
  equipment    Modern keeps extra items under Equipment (Psyonic whips)
  line-breaks  spaced Markdown notes give the same sheet; text boxes have one entry per line, no blank lines

The working folder is a new temporary folder, kept afterwards for inspection. Exit 1 on any failure.
"""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/create-dnd-character-sheets"
SCRIPTS = SKILL / "scripts"
TEMPLATES = SKILL / "assets/templates"
FIXTURES = ROOT / "tests/fixtures"
GASTON = FIXTURES / "character_notes/v1/gaston.md"
PAGES = sorted((FIXTURES / "existing_sheets/gaston-level-9-handwritten").glob("*.png"))

sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(ROOT / "tests"))

import pymupdf as pdf  # noqa: E402

from sheet_text import PARAGRAPH, find_internal_notes, sheet_values, spaced_markdown  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f": {detail}" if detail and not ok else ""), flush=True)


def run(*args, root):
    """Run a skill script from the working folder, as a session would."""
    return subprocess.run([sys.executable, str(SCRIPTS / args[0]), *map(str, args[1:])], cwd=root,
                          capture_output=True, text=True)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def player_files(incoming):
    """The files a player might attach: photos, their own PDF and Word sheets, a blank Christmas sheet."""
    incoming.mkdir(parents=True)
    files = [shutil.copy(page, incoming / f"Gaston photo {page.stem}.png") for page in PAGES]
    custom = incoming / "Dragon Sheet.pdf"
    with pdf.open() as doc:
        page = doc.new_page()
        page.insert_text((40, 40), "Hand-made dragon sheet")
        for i, (field, value) in enumerate((("Hero", "Gaston"), ("Scales", "Green"), ("Gold", "136"))):
            widget = pdf.Widget()
            widget.field_name, widget.field_type = field, pdf.PDF_WIDGET_TYPE_TEXT
            widget.rect = pdf.Rect(40, 60 + 30 * i, 200, 80 + 30 * i)
            widget.field_value = value
            page.add_widget(widget)
        doc.save(custom)
    word = shutil.copy(TEMPLATES / "Character Notes Template v2.docx", incoming / "Gaston notes.docx")
    christmas = shutil.copy(TEMPLATES / "Character Template Christmas v1.pdf", incoming / "Christmas sheet.pdf")
    return [Path(f) for f in files] + [custom, Path(word), Path(christmas)]


def add_notes(root, notes, *, layout=None, name="Gaston", transform=None):
    """Put a character's notes and JSON into the working folder as a session would have written them."""
    data = json.loads((notes.parent / ".json" / f"{notes.stem}.json").read_text(encoding="utf-8"))
    if layout:
        data["layout"] = layout
    text = notes.read_text(encoding="utf-8")
    if transform:
        text, data = transform(text, data)
    folder = root / "output/character_notes/drafts"
    (folder / ".json").mkdir(parents=True, exist_ok=True)
    path = folder / f"{name} Character Notes_1.md"
    path.write_text(text, encoding="utf-8")
    (folder / ".json" / f"{path.stem}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def export(root, notes, stem):
    target = run("file_safety.py", "--root", root, "next-version",
                 root / "output/character_sheets/drafts" / f"{stem}.pdf", root=root).stdout.strip()
    result = run("fill_base_sheet.py", notes, target, root=root)
    if result.returncode:
        raise RuntimeError(result.stderr.strip()[-500:])
    return Path(target)


def multiline_values(path):
    with pdf.open(path) as doc:
        return {w.field_name: w.field_value for page in doc for w in page.widgets()
                if w.field_type == pdf.PDF_WIDGET_TYPE_TEXT and w.field_value
                and w.field_flags & pdf.PDF_TX_FIELD_IS_MULTILINE}


def main():
    # A fresh folder outside the repository, like a new chat session's; kept afterwards for inspection.
    base = Path(tempfile.mkdtemp(prefix="dnd-release-check-"))
    root, incoming = base / "working folder", base / "player files"
    root.mkdir(parents=True)
    files = player_files(incoming)
    before = {f: sha(f) for f in files}

    # uploads
    result = run("file_safety.py", "--root", root, "init", *files, root=root)
    stored = [Path(line.strip()) for line in result.stdout.splitlines() if "input/uploads" in line]
    stored = [p if p.is_absolute() else root / p for p in stored]
    by_name = {p.name: p for p in stored}
    again = run("file_safety.py", "--root", root, "store-upload", files[0], root=root)
    check("uploads", result.returncode == 0 and len(stored) == len(files)
          and all(sha(by_name[f.name]) == before[f] for f in files)
          and all(sha(f) == before[f] for f in files)
          and again.returncode == 0 and len(list((root / "input/uploads").iterdir())) == len(files),
          f"init exit {result.returncode}: {result.stdout}{result.stderr}")

    # templates
    expected = {"Gaston photo page-1.png": ("image", "Default Modern"), "Dragon Sheet.pdf": ("fillable_pdf", "Custom"),
                "Gaston notes.docx": ("word", "Custom"), "Christmas sheet.pdf": ("fillable_pdf", "Default Christmas")}
    problems = []
    for name, (kind, layout) in expected.items():
        out = run("sheet_templates.py", "--root", root, "intake", by_name[name], root=root)
        try:
            first = json.loads(out.stdout)
        except json.JSONDecodeError:
            problems.append(f"{name}: {out.stderr.strip()[-200:]}")
            continue
        if (first["kind"], first["layout"]) != (kind, layout):
            problems.append(f"{name}: got {first['kind']}, {first['layout']}")
        if layout == "Custom":
            second = json.loads(run("sheet_templates.py", "--root", root, "intake", by_name[name], root=root).stdout)
            if second["template"] != first["template"] or second["status"] != "reused":
                problems.append(f"{name}: second intake made {second['template']}")
            if not (root / first["template"]).is_relative_to(root / "output/templates"):
                problems.append(f"{name}: template outside output/templates")
    check("templates", not problems and all(sha(by_name[f.name]) == before[f] for f in files), "; ".join(problems))

    # versions, equipment, model notes (inline), christmas
    try:
        notes = add_notes(root, GASTON)
        modern_1 = export(root, notes, "Gaston Character Sheet - Default Modern")
        first_bytes = sha(modern_1)
        modern_2 = export(root, notes, "Gaston Character Sheet - Default Modern")
        check("versions", modern_1.name.endswith("_1.pdf") and modern_2.name.endswith("_2.pdf")
              and sha(modern_1) == first_bytes and modern_1.is_relative_to(root / "output/character_sheets/drafts"),
              f"{modern_1.name}, {modern_2.name}")
        values = sheet_values(modern_2)
        check("equipment", "Psyonic whips" in values.get("equipment", ""), values.get("equipment", "")[-200:])

        xmas_notes = add_notes(root, GASTON, layout="Default Christmas", name="Gaston Christmas")
        xmas = export(root, xmas_notes, "Gaston Character Sheet - Default Christmas")
        with pdf.open(xmas) as doc:
            text = [page.get_text() for page in doc]
            names = [w.field_value for w in doc[2].widgets() if w.field_name.endswith("_name") and w.field_value]
        check("christmas", len(text) == 3 and "Merry Adventures Character Abilities" in text[1]
              and "Merry Adventurous Spell List" in text[2] and "Hex" in names and "Staggering Smite" in names,
              f"{len(text)} pages, spells {names[:4]}")

        from test_sheet_text import GASTON_MODEL_NOTES
        from sheet_text import clean_sheet_text

        def with_model_notes(text, data):
            data["feat"] = clean_sheet_text(data["feat"])[0]
            data["extra_features"] = clean_sheet_text(data["extra_features"])[0]
            data["model_notes"] = GASTON_MODEL_NOTES
            lines = "\n".join(f"- {n['about']}: {n['note']}" for n in GASTON_MODEL_NOTES)
            return text.replace("## Questions and answers", f"## Model Notes\n\n{lines}\n\n## Questions and answers", 1), data

        mn_notes = add_notes(root, GASTON, name="Gaston Model Notes", transform=with_model_notes)
        mn_sheet = export(root, mn_notes, "Gaston Model Notes Sheet - Default Modern")
        verdict = run("sheet_text.py", "check", mn_sheet, "--notes", mn_notes, root=root)
        inline = run("sheet_text.py", "check", modern_2, root=root)
        check("model-notes", verdict.returncode == 0 and inline.returncode == 0 and not find_internal_notes(values),
              verdict.stdout + verdict.stderr + inline.stdout)

        spaced_notes = add_notes(root, GASTON, name="Gaston Spaced", transform=lambda t, d: (spaced_markdown(t), d))
        spaced = export(root, spaced_notes, "Gaston Spaced Sheet - Default Modern")
        boxes, plain = multiline_values(spaced), multiline_values(modern_2)
        long_lines = [line for text in boxes.values() for line in text.splitlines()
                      if len(line) > PARAGRAPH and ". " in line.rstrip(".")]
        check("line-breaks", boxes == plain and not any("\n\n" in t for t in boxes.values()) and not long_lines
              and "\nAbility Score Improvement (level 4)" in boxes.get("feats", ""),
              f"same as unspaced: {boxes == plain}; long lines: {long_lines[:2]}")
    except RuntimeError as error:
        check("exports", False, str(error))

    print(f"Working folder: {root}")
    print("All release feature checks passed." if all(results) else "Some release feature checks failed.")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
