"""Save a numbered download and refresh the latest sheet from a checked export."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from file_safety import check_output
from store_upload import digest


def output_files(output):
    """Read all output files. Do not follow links outside the player's folder."""
    if output.is_symlink():
        raise ValueError("Refusing a linked output folder.")
    if not output.exists():
        return {}
    files = {}

    def scan(folder):
        for item in folder.iterdir():
            if item.is_symlink():
                raise ValueError(f"Refusing a linked path: {item}")
            if item.is_dir():
                scan(item)
            elif item.is_file():
                files[item.relative_to(output).as_posix()] = digest(item).hex()
            else:
                raise ValueError(f"Cannot check {item}")

    scan(output)
    return files


def paths(root, name, character=None):
    if (not name or Path(name).name != name or name.startswith(".") or "\\" in name
            or Path(name).suffix.lower() not in {".pdf", ".docx"}):
        raise ValueError("Use a PDF or Word filename without directories.")
    output = Path(root).resolve(strict=True) / "output"
    current = output / "character_sheets/drafts" / name
    if character is not None and (not character.strip() or character.startswith(".")
                                  or "/" in character or chr(92) in character
                                  or not current.stem.startswith(character + " - ")):
        raise ValueError("Use the same character name as the labeled sheet.")
    notes = output / "character_notes" / ((character or current.stem) + ".md")
    check_output(current)
    return output, current, notes


def fingerprint(current, files, notes, draft_name=None):
    state = json.dumps([str(current), str(notes), draft_name, files], sort_keys=True).encode()
    return hashlib.sha256(state).hexdigest()


def inspect(root, name, character=None):
    """Include legacy versions and reserve each notes number across formats."""
    output, current, notes = paths(root, name, character)
    files = output_files(output)
    pattern = re.compile(re.escape(current.stem) + r"_(\d+)\.(pdf|docx|md)", re.I)
    folders = {"character_sheets", "character_sheets/drafts", "character_notes", "character_notes/drafts"}
    versions = [int(match[1]) for path in map(Path, files)
                if path.parent.as_posix() in folders and (match := pattern.fullmatch(path.name))]
    number = max(versions, default=0) + 1
    return {"baseline": fingerprint(current, files, notes), "files": files,
            "next": f"{current.stem}_{number}{current.suffix}", "notes": str(notes)}


def draft(root, name, source, baseline, number=None, character=None):
    """Save a reviewable sheet and bind it to the notes used to render it."""
    output, current, notes = paths(root, name, character)
    state = inspect(root, name, character)
    if state["baseline"] != baseline:
        raise ValueError("Reload output edits before drafting.")
    if not notes.is_file() or not notes.stat().st_size:
        raise ValueError(f"Save the running notes first: {notes}")
    source = Path(source)
    if (not source.is_file() or source.is_symlink() or not source.stat().st_size
            or source.suffix.lower() != current.suffix.lower()):
        raise ValueError("Supply a temporary sheet of the same type.")
    target = current.parent / state["next"]
    if number is not None:
        if number < int(target.stem.rsplit("_", 1)[1]):
            raise ValueError("Use a fresh version for both the PDF and its appendix.")
        target = current.with_name(f"{current.stem}_{number}{current.suffix}")
    target.parent.mkdir(parents=True, exist_ok=True)
    expected = digest(source)
    with TemporaryDirectory(dir=root) as temp:
        candidate = Path(temp) / "draft"
        shutil.copyfile(source, candidate)
        if digest(candidate) != expected or inspect(root, name, character)["baseline"] != baseline:
            raise ValueError("Reload edits before saving the draft.")
        os.link(candidate, target)
    state["files"][target.relative_to(output).as_posix()] = expected.hex()
    return {"draft": str(target), "baseline": fingerprint(current, state["files"], notes, target.name)}


def render_draft(root, name, baseline, render, review, *, inputs, character=None, number=None):
    """Render once, freeze the result, then review the numbered file read-only.

    inputs is a Markdown record of layout, render settings and additional source
    values needed to replay this attempt. Publication stays a separate step.
    """
    state = inspect(root, name, character)
    if state["baseline"] != baseline:
        raise ValueError("Reload output edits before rendering.")
    notes = Path(state["notes"])
    original = notes.read_text(encoding="utf-8")
    if not original.strip() or not inputs.strip():
        raise ValueError("Supply working notes and render inputs before rendering.")
    with TemporaryDirectory() as temp:
        target = Path(temp) / name
        render(target)
        result = draft(root, name, target, baseline, number, character)
    saved = Path(result["draft"])
    try:
        if review(saved) is False:
            raise ValueError("Draft review failed.")
    except Exception as error:
        # Keep failed inputs distinct from the snapshots of published sheets.
        folder = notes.parent / "drafts" / "failed"
        check_output(folder / (saved.stem + ".md"))
        folder.mkdir(parents=True, exist_ok=True)
        with (folder / (saved.stem + ".md")).open("x", encoding="utf-8") as report:
            report.write(f"# {saved.name} — review failed\n\n{type(error).__name__}: {error}\n\n"
                         f"## Render inputs\n\n{inputs}\n\n## Working notes\n\n{original}")
        raise
    return result


def show(root, name, version, baseline, character=None):
    """After review, pair the notes with the draft and refresh the latest sheet."""
    output, current, notes = paths(root, name, character)
    state = inspect(root, name, character)
    if fingerprint(current, state["files"], notes, version) != baseline:
        raise ValueError("Reload edits and review the sheet again.")
    if not re.fullmatch(re.escape(current.stem) + r"_[1-9]\d*" + re.escape(current.suffix), version):
        raise ValueError("Choose the numbered draft for this sheet.")
    source = current.parent / version
    snapshot = notes.parent / "drafts" / (source.stem + ".md")
    if snapshot.exists():
        raise ValueError("A notes snapshot already exists. Keep it and use a new draft.")
    expected = digest(source)
    old = state["files"].get(current.relative_to(output).as_posix())
    snapshot.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=root) as temp:
        candidate = Path(temp) / "latest"
        frozen = Path(temp) / "notes"
        shutil.copyfile(source, candidate)
        shutil.copyfile(notes, frozen)
        if digest(candidate) != expected or digest(frozen) != digest(notes):
            raise ValueError("Reload the sheet and notes.")
        backup = None
        if old and not any(value == old and key.startswith("character_sheets/drafts/")
                           and key != current.relative_to(output).as_posix()
                           for key, value in state["files"].items()):
            backup = current.parent / ".saved" / old / name
            backup.parent.mkdir(parents=True, exist_ok=True)
            saved = Path(temp) / "saved"
            shutil.copyfile(current, saved)
            if digest(saved).hex() != old:
                raise ValueError("Reload the edited sheet.")
        if inspect(root, name, character)["baseline"] != state["baseline"]:
            raise ValueError("Reload output edits before saving.")
        if backup:
            os.link(saved, backup)
        os.link(frozen, snapshot)
        try:
            if old is None:
                os.link(candidate, current)
            else:
                check_output(current)
                if digest(current).hex() != old:
                    raise ValueError("Latest sheet changed. Reload edits.")
                candidate.replace(current)
        except (OSError, ValueError):
            if snapshot.samefile(frozen):
                snapshot.unlink()
            raise
    if digest(current) != expected or digest(source) != expected or digest(snapshot) != digest(notes):
        raise ValueError("Recheck the sheet and notes before sharing.")
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--character", help="Working notes name for a labeled sheet")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("inspect").add_argument("name")
    prepare = commands.add_parser("draft")
    prepare.add_argument("name")
    prepare.add_argument("source", type=Path)
    prepare.add_argument("--baseline", required=True)
    prepare.add_argument("--number", type=int, help="Match an Extended appendix version")
    publish = commands.add_parser("show")
    publish.add_argument("name")
    publish.add_argument("version")
    publish.add_argument("--baseline", required=True)
    args = parser.parse_args()
    try:
        if args.action == "inspect":
            print(json.dumps(inspect(args.root, args.name, args.character), indent=2))
        elif args.action == "draft":
            print(json.dumps(draft(args.root, args.name, args.source, args.baseline, args.number, args.character)))
        else:
            print(show(args.root, args.name, args.version, args.baseline, args.character))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
