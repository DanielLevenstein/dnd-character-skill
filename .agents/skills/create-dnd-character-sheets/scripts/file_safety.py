#!/usr/bin/env python3
"""Keep player files safe: uploads go verbatim into input/, every generated file is a new numbered file in output/.

Commands (run from anywhere; --root defaults to the current working folder):
  init                      Create input/ and output/ in the working folder.
  store-upload FILE...      Copy each file byte-for-byte into input/uploads/ and print the stored path.
                            An identical copy already there is reused; a different file with the same
                            name gets the next free _N name. Exit 1 if any copy cannot be verified.
  next-version PATH         Print the next free numbered path for PATH (e.g. "Bo Character Notes_3.md").
  latest PATH               Print the highest-numbered existing version of PATH (the current copy).
  new-version SOURCE PATH   Copy SOURCE (an earlier version or a template) to the next free version of PATH
                            and print the new path. Use it to start every revision and every Word file.

Scripts that write files call check_new_output() so they never write into input/ or an uploads folder and
never replace an existing file.
"""

import argparse
import hashlib
import re
import shutil
import sys
from pathlib import Path

PROTECTED_DIRS = {"input", "uploads"}
OUTPUT_DIRS = ("output/character_notes/.json", "output/character_sheets/.fields", "output/templates", "output/.logs")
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
        raise UnsafeWrite(f"Refusing to write inside {folder}: originals are read-only. Save to output/ instead.")
    if not allow_existing and path.exists():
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
    folder = Path(root) / "input" / "uploads"
    if folder.resolve() in source.resolve().parents:
        return source
    folder.mkdir(parents=True, exist_ok=True)
    expected = digest(source)
    target = folder / source.name
    number = 1
    while target.exists():
        if digest(target) == expected:
            return target
        number += 1
        target = folder / f"{source.stem}_{number}{source.suffix}"
    with source.open("rb") as reader, target.open("xb") as writer:
        shutil.copyfileobj(reader, writer)
    shutil.copystat(source, target)
    if digest(target) != expected:
        raise OSError(f"Copy of {source} into {target} does not match the original.")
    return target


def new_version(source, path):
    target = next_version(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with Path(source).open("rb") as reader, target.open("xb") as writer:
        shutil.copyfileobj(reader, writer)
    return target


def init(root="."):
    root = Path(root)
    for folder in ("input/uploads", *OUTPUT_DIRS):
        (root / folder).mkdir(parents=True, exist_ok=True)
    return root


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=Path("."), help="Working folder that holds input/ and output/")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    upload = commands.add_parser("store-upload")
    upload.add_argument("files", nargs="+", type=Path)
    for name in ("next-version", "latest"):
        commands.add_parser(name).add_argument("path", type=Path)
    copy = commands.add_parser("new-version")
    copy.add_argument("source", type=Path)
    copy.add_argument("path", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            init(args.root)
            print(Path(args.root).resolve())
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
