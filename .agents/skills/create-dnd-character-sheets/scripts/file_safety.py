#!/usr/bin/env python3
"""Keep player files safe: uploads go verbatim into input/, every generated file is a new numbered file in output/draft/.

Commands (run from anywhere; --root defaults to the current working folder):
  init [FILE...]            Set up the working folder and store all supplied attachments before use.
  store-upload FILE...      Copy each file byte-for-byte into input/uploads/ and print the stored path.
                            An identical copy already there is reused; a different file with the same
                            name gets the next free _N name. Exit 1 if any copy cannot be verified.
  next-version PATH         Print the next free numbered path for PATH (e.g. "Bo Character Notes_3.md").
  latest PATH               Print the highest-numbered existing version of PATH (the current copy).
  new-version SOURCE PATH   Copy SOURCE (an earlier version or a template) to the next free version of PATH
                            and print the new path. Use it to start every revision and every Word file.

  accept DRAFT NAME --approved
                            Copy the approved draft to output/ under the player’s filename.

Draft writers call check_new_output() so they never write into input/ or an uploads folder and
never replace an existing file.
"""

import argparse
import hashlib
import os
import re
import shutil
import sys
from tempfile import TemporaryDirectory
from pathlib import Path

PROTECTED_DIRS = {"input", "uploads"}
OUTPUT_DIRS = ("output/draft/character_notes/.json", "output/draft/character_sheets/.fields", "output/draft/templates", "output/draft/.logs", "output/draft/rules", "output/draft/.cache/dnd5eapi")
VERSION = re.compile(r"^(?P<stem>.*)_(?P<n>\d+)$")


class UnsafeWrite(ValueError):
    """Raised when a write would touch an original or an existing version."""


def protected(path):
    """Return the protected folder that contains path, or None."""
    here = Path.cwd().resolve()
    for parent in Path(path).resolve().parents:
        # A folder that merely contains the working folder (e.g. ~/input/campaign) is not an originals folder.
        if parent.name in PROTECTED_DIRS and parent not in here.parents:
            return parent
    return None


def check_new_output(path, *, allow_existing=False):
    """Refuse a destination inside input/ or uploads/, or one that already exists."""
    path = Path(path)
    folder = protected(path)
    if folder is not None:
        raise UnsafeWrite(f"Refusing to write inside {folder}: originals are read-only. Save to output/draft/ instead.")
    if path.parent.resolve().name == "output":
        raise UnsafeWrite("Reserve output/ for approved copies. Write drafts to output/draft/ instead.")
    if path.is_symlink() or (not allow_existing and path.exists()):
        raise UnsafeWrite(f"{path} already exists. Save a new version instead (file_safety.py next-version).")
    return path


def split_version(path):
    path = Path(path)
    match = VERSION.match(path.stem)
    return (match["stem"], int(match["n"])) if match else (path.stem, None)


def versions(path):
    """Existing numbered versions of path, as (number, path), lowest first."""
    path = Path(path)
    stem, _ = split_version(path)
    if not path.parent.is_dir():
        return []
    found = []
    for candidate in path.parent.iterdir():
        other, number = split_version(candidate)
        if number is not None and other == stem and candidate.suffix == path.suffix:
            found.append((number, candidate))
    return sorted(found)


def next_version(path):
    path = Path(path)
    stem, _ = split_version(path)
    existing = versions(path)
    number = existing[-1][0] + 1 if existing else 1
    target = path.with_name(f"{stem}_{number}{path.suffix}")
    return check_new_output(target)


def latest(path):
    existing = versions(path)
    return existing[-1][1] if existing else None


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def store_upload(source, root="."):
    """Copy an uploaded file verbatim into input/uploads/ without replacing anything."""
    source = Path(source)
    if not source.is_file():
        raise FileNotFoundError(f"Upload not found: {source}")
    folder = Path(root).absolute() / "input" / "uploads"
    if folder.parent.is_symlink() or folder.is_symlink():
        raise UnsafeWrite("Upload storage must be inside the working folder.")
    if folder.resolve() in source.resolve().parents:
        return source.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    expected = digest(source)
    with TemporaryDirectory(dir=folder) as staging:
        candidate = Path(staging) / "upload"
        shutil.copyfile(source, candidate)
        if digest(candidate) != expected or digest(source) != expected:
            raise OSError(f"Could not verify upload: {source}")
        # Publish only verified bytes. A concurrent upload cannot replace a prior copy.
        number = 1
        while True:
            name = source.name if number == 1 else f"{source.stem}_{number}{source.suffix}"
            target = folder / name
            try:
                os.link(candidate, target)
                return target
            except FileExistsError:
                if not target.is_symlink() and target.is_file() and digest(target) == expected:
                    return target
                number += 1


def source_for_draft(source, destination):
    """Archive external sources when creating a managed draft."""
    source = Path(source).resolve()
    for parent in Path(destination).resolve().parents:
        if parent.name == "draft" and parent.parent.name == "output":
            root = parent.parent.parent
            if (root / "input" in source.parents or root / "output" in source.parents
                    or Path(__file__).resolve().parents[1] / "assets" in source.parents):
                return source
            return store_upload(source, root)
    return source


def new_version(source, path):
    source = source_for_draft(source, path)
    target = next_version(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with Path(source).open("rb") as reader, target.open("xb") as writer:
        shutil.copyfileobj(reader, writer)
    return target


def accept(draft, name, root=".", *, approved=False):
    """Copy exactly the approved numbered draft, preserving its history."""
    if not approved:
        raise UnsafeWrite("Obtain player approval for this exact draft first.")
    output = Path(root).resolve() / "output"
    drafts = output / "draft"
    source = Path(draft)
    if output.is_symlink() or drafts.is_symlink() or source.is_symlink():
        raise UnsafeWrite("Use real output and draft paths.")
    source = source.resolve()
    if drafts not in source.parents or not source.is_file() or split_version(source)[1] is None:
        raise UnsafeWrite("Select a numbered file under output/draft/.")
    if not name or Path(name).name != name or Path(name).suffix.lower() != source.suffix.lower():
        raise UnsafeWrite("Provide a filename with the draft's extension, without directories.")
    target = output / name
    if target.is_symlink() or (target.exists() and not target.is_file()):
        raise UnsafeWrite("The accepted filename must refer to a regular file.")
    with TemporaryDirectory(dir=output) as tmp:
        candidate = Path(tmp) / name
        shutil.copyfile(source, candidate)
        if digest(candidate) != digest(source):
            raise UnsafeWrite("Draft changed while copying.")
        candidate.replace(target)
    return target


def init(root="."):
    root = Path(root)
    if (root / "input").is_symlink() or (root / "input/uploads").is_symlink():
        raise UnsafeWrite("Upload storage must be inside the working folder.")
    for folder in ("input/uploads", *OUTPUT_DIRS):
        (root / folder).mkdir(parents=True, exist_ok=True)
    return root


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=Path("."), help="Working folder that holds input/ and output/draft/")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init").add_argument("files", nargs="*", type=Path)
    upload = commands.add_parser("store-upload")
    upload.add_argument("files", nargs="+", type=Path)
    for name in ("next-version", "latest"):
        commands.add_parser(name).add_argument("path", type=Path)
    copy = commands.add_parser("new-version")
    copy.add_argument("source", type=Path)
    copy.add_argument("path", type=Path)
    accepted = commands.add_parser("accept")
    accepted.add_argument("draft", type=Path)
    accepted.add_argument("name")
    accepted.add_argument("--approved", action="store_true", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            init(args.root)
            if args.files:
                stored = [store_upload(file, args.root) for file in args.files]
                print(*stored, sep="\n")
            else:
                print(Path(args.root).resolve())
        elif args.command == "accept":
            print(accept(args.draft, args.name, args.root, approved=args.approved))
        elif args.command == "store-upload":
            for file in args.files:
                print(store_upload(file, args.root))
        elif args.command == "next-version":
            print(next_version(args.path))
        elif args.command == "latest":
            found = latest(args.path)
            if found is None:
                parser.exit(1, f"No numbered version of {args.path}\n")
            print(found)
        else:
            print(new_version(args.source, args.path))
    except (OSError, ValueError) as error:
        parser.exit(1, f"STOP: {error}\n")


if __name__ == "__main__":
    sys.exit(main())
