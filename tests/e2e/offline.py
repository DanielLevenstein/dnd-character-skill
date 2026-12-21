"""Drive the installed scripts directly. Only the model's decisions and notes are scripted."""
from dataclasses import asdict, replace
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import pymupdf as pdf

from .bob import GOLD, State, edit_gold, edit_hp
from .checks import check_sheet, digest, require


def read_character(sheet, notes, addition):
    with pdf.open(sheet) as doc:
        fields = {w.field_name: w.field_value for page in doc for w in page.widgets()}
    gold = fields["coins_gp"]
    if notes.exists():
        match = GOLD.search(notes.read_text())
        require(match, "Missing gold in working notes")
        gold = match[1] or match[2]
    gear = fields["equipment"]
    return dict(name=fields["character_name"], layout="Default Modern", ac=18, cls="Fighter",
                level=2, bg="Soldier", species="Human", hp=int(fields["hit_points_max"]),
                current_hp=int(fields["hit_points_current"]), gp=int(gold),
                gear=gear + (", " + addition if addition else ""))


def run_offline(skill, journey, evidence, report, changed):
    root, notes = journey.root, journey.notes
    # Import from the freshly installed ZIP without writing bytecode into it.
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(skill / "scripts"))
    try:
        import sheet_versions
    finally:
        sys.path.pop(0)
        sys.dont_write_bytecode = previous
    require(Path(sheet_versions.__file__).parent == skill / "scripts", "Wrong versioning module")

    def run(script, *args, reject=None):
        cmd = [sys.executable, "-B", str(skill / "scripts" / script), *map(str, args)]
        result = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=90)
        with (evidence / "commands.jsonl").open("a") as log:
            print(json.dumps(dict(command=cmd, exit=result.returncode, stdout=result.stdout,
                                  stderr=result.stderr)), file=log)
        if reject:
            require(result.returncode == 1 and reject in result.stderr,
                    f"Expected stale publication rejection, got {result.returncode}: {result.stderr}")
        else:
            require(result.returncode == 0, f"{script} failed: {result.stderr}")
        return result.stdout.strip()

    def versions(action, *args, **kwargs):
        return run("sheet_versions.py", "--root", root, action, "Bob.pdf", *args, **kwargs)

    original = Path(run("store_upload.py", "--root", root, "--", journey.source))
    require(original == root / "input/uploads/img.pdf" and digest(original) == journey.original,
            "Original upload backup missing or changed")
    check_sheet(original, State())
    backup = Path(run("store_upload.py", "--root", root, "--character", "Bob", "--", original))
    require(backup == root / "input/uploads/Bob.pdf" and digest(backup) == journey.original,
            "Named backup missing or changed")
    require(not (root / "output").exists(), "Upload created output")

    for number, addition, expected in (
        (1, "", State()), (2, "", State()), (3, "50 feet of hempen rope", changed),
        (4, "lantern", replace(changed, lantern=True)),
    ):
        stage = evidence / f"draft-{number}"
        stage.mkdir()
        data = read_character(backup if number == 1 else journey.latest, notes, addition)
        notes.parent.mkdir(parents=True, exist_ok=True)
        notes.write_text("# {name}\nHP: {current_hp}/{hp}\nGP: {gp}\nEquipment: {gear}\n".format(**data))
        companion = notes.parent / ".json/Bob.json"
        companion.parent.mkdir(exist_ok=True)
        companion.write_text(json.dumps(data))
        before = journey.unchanged()
        baseline = json.loads(versions("inspect"))["baseline"]
        with TemporaryDirectory() as scratch:
            temp = Path(scratch)
            fields = temp / "fields.json"
            run("fill_base_sheet.py", notes, "--field-template", fields)
            saved = sheet_versions.render_draft(
                root, "Bob.pdf", baseline,
                lambda path: run("fill_base_sheet.py", notes, path, "--fields", fields),
                lambda path: check_sheet(path, expected, stage),
                inputs="Default Modern", field_map=json.loads(fields.read_text()),
            )
        draft = Path(saved["draft"])
        require(draft == journey.latest.parent / "drafts" / f"Bob_{number}.pdf", "Wrong draft path or number")
        key = draft.relative_to(root).as_posix()
        frozen = Path(saved["fields"])
        map_key = frozen.relative_to(root).as_posix()
        require(journey.unchanged() == {**before, key: digest(draft), map_key: digest(frozen)}, "Draft changed other files")
        shutil.copyfile(draft, stage / draft.name)
        args = (draft.name, "--baseline", saved["baseline"])
        if number == 2:
            edit_hp(journey.latest, changed.hp)
            edit_gold(notes, changed.gold)
            check_sheet(journey.latest, State(changed.hp))
            edited = journey.unchanged()
            versions("show", *args, reject="Reload edits and review the sheet again.")
            require(journey.unchanged() == edited, "Stale publication changed player files")
            journey.history[key] = edited[key]
            journey.history[map_key] = edited[map_key]
            report["checked"].append({"rejected_stale_draft": draft.name})
            print(f"Verified rejection of stale {draft.name}", flush=True)
            continue
        shown = Path(versions("show", *args))
        require(shown == draft, "Publication returned the wrong draft")
        journey.check_files(shown, expected)
        for path in (notes, notes.parent / "drafts" / (draft.stem + ".md")):
            shutil.copyfile(path, stage / path.name)
        report["checked"].append({"published": draft.name, "expected": asdict(expected)})
        print(f"Verified {draft.name}", flush=True)
