#!/usr/bin/env python3
"""Keep player files safe: uploads go verbatim into input/, every generated file is a new numbered draft in
output/character_sheets/drafts/ or output/character_notes/drafts/ (the main-branch layout, Daniel 2026-12-16).

Commands (run from anywhere; --root defaults to the current working folder):
  init [FILE...]            Set up the working folder and store all supplied attachments before use.
  store-upload FILE...      Copy each file byte-for-byte into input/uploads/ and print the stored path.
                            An identical copy already there is reused; a different file with the same
                            name gets the next free _N name. Exit 1 if any copy cannot be verified.
  next-version PATH         Print the next free numbered path for PATH (e.g. "Bo Character Notes_3.md").
  latest PATH               Print the highest-numbered existing version of PATH for numbering only.
  new-version SOURCE PATH   Copy SOURCE (an earlier version or a template) to the next free version of PATH
                            and print the new path. Use it to start every revision and every Word file.

  review DRAFT NAME         Print a fingerprint for player review before approval.
  accept DRAFT NAME --approved TOKEN
  reject DRAFT              Exclude this revision from automatic resumption.
  resume PATH               Select accepted history before pending drafts.
  publish-check DRAFT NAME --approved TOKEN
                            Verify the exact local copy before a separate upload.

Draft writers call check_new_output() so they never write into input/ or an uploads folder and
never replace an existing file.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from tempfile import TemporaryDirectory
from pathlib import Path

PROTECTED_DIRS = {"input", "uploads"}
OUTPUT_DIRS = ("output/character_notes/drafts/.json", "output/character_sheets/drafts/.fields", "output/templates", "output/.logs", "output/.rules", "output/.cache/dnd5eapi")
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


DRAFT_KINDS = ("character_sheets", "character_notes")


def writable(rel):
    """Generated files may go only to: output/<kind>/drafts/ (numbered drafts and their hidden companions),
    output/templates/ (templates made from uploads), output/test/ (test runs) and hidden output folders
    such as output/.logs/, output/.rules/, output/.cache/ and output/.approvals/. Approved copies go to
    output/<kind>/ through accept only."""
    return len(rel) >= 2 and ((rel[0] in DRAFT_KINDS and rel[1] == "drafts" and len(rel) >= 3)
                              or rel[0] in ("templates", "test") or rel[0].startswith("."))


def draft_root(path):
    """Reject traversal and redirected paths before creating even a directory."""
    path = Path(path).absolute()
    for parent in path.parents:
        if parent.name == "output" and writable(path.relative_to(parent).parts):
            root = parent.parent
            if (".." in path.parts or any(p.is_symlink() for p in (path, *path.parents)
                                          if str(p) not in ("/tmp", "/var"))
                    or any(x.lower() in {"input", "uploads", "backup", "backups"}
                           for x in path.relative_to(root).parts)
                    or any(x.casefold() in {"output", "backup", "backups"} for x in root.parts)
                    or protected(path)):
                break
            return root.resolve()
    raise UnsafeWrite("Use a real path under output/character_sheets/drafts/ or output/character_notes/drafts/ only.")


def write_text(path, text, encoding="utf-8"):
    with check_new_output(path).open("x", encoding=encoding) as stream:
        stream.write(text)


def save_pdf(document, path):
    data = document.tobytes(garbage=2, deflate=True)
    with check_new_output(path).open("xb") as stream:
        stream.write(data)


def check_new_output(path, *, allow_existing=False):
    """Refuse a destination inside input/ or uploads/, or one that already exists."""
    path = Path(path)
    folder = protected(path)
    if folder is not None:
        raise UnsafeWrite(f"Refusing to write inside {folder}: originals are read-only. Save to output/character_sheets/drafts/ or output/character_notes/drafts/ instead.")
    draft_root(path)
    if ".approvals" in path.parts:
        raise UnsafeWrite("Approval records are managed by accept only.")
    if path.is_symlink() or (path.exists() and
            (not allow_existing or not path.is_file() or path.stat().st_nlink != 1)):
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
    draft_root(Path(root) / "output/.probe/probe")
    if Path(root).is_symlink() or ".." in Path(root).parts:
        raise UnsafeWrite("Use a real working folder.")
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
    root = draft_root(destination)
    if (root / "input/uploads" in source.parents or root / "output" in source.parents
            or Path(__file__).resolve().parents[1] / "assets" in source.parents):
        return source
    return store_upload(source, root)


def new_version(source, path):
    source = source_for_draft(source, path)
    target = next_version(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with Path(source).open("rb") as reader, target.open("xb") as writer:
        shutil.copyfileobj(reader, writer)
    return target


def revision(path):
    path = Path(path)
    root = draft_root(path)
    source = path.resolve()
    if not source.is_file() or source.stat().st_nlink != 1 or not split_version(source)[1]:
        raise UnsafeWrite("Select a numbered draft.")
    return root, source


def marker(path):
    return path.parent / ".rejected" / (path.name + ".json")


def reject(path):
    _, source = revision(path)
    flag = check_new_output(marker(source))
    flag.parent.mkdir(exist_ok=True)
    write_text(flag, json.dumps({"draft": source.name, "sha256": digest(source)}))
    return flag


def receipt_dir(root):
    folder = root / "output/.approvals"
    draft_root(folder / "record")
    return folder


def current_folder(draft):
    """The folder of the approved copy: output/<kind>/ for a draft in output/<kind>/drafts/ (as on main)."""
    draft = Path(draft)
    if draft.parent.name != "drafts" or draft.parent.parent.name not in DRAFT_KINDS:
        raise UnsafeWrite("Only a draft in output/character_sheets/drafts/ or output/character_notes/drafts/ can be approved.")
    return draft.parent.parent


def fingerprint(source):
    companion = source.parent / ".json" / source.with_suffix(".json").name
    parts = [str(source), digest(source)]
    if source.suffix == ".md":
        draft_root(companion)
        if companion.exists():
            parts.append(digest(companion))
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()


def resume(path):
    """Resume an approved snapshot, including its matching hidden companion."""
    root = draft_root(path)
    path = Path(path).resolve()
    stem = split_version(path)[0]
    matches = []
    for record in receipt_dir(root).glob("*.json"):
        draft_root(record)
        info = json.loads(record.read_text())
        source = root / info["draft"]
        if source.parent != path.parent or split_version(source)[0] != stem or source.suffix != path.suffix:
            continue
        target = current_folder(source) / info["name"]
        if target.parent != current_folder(source) or target.is_symlink():
            raise UnsafeWrite("Invalid accepted path.")
        if target.exists():
            revision(source)
            if digest(target) != info["sha256"] or fingerprint(source) != info["fingerprint"]:
                raise UnsafeWrite(f"Reconcile player edits to {target} before continuing.")
            matches.append(source)
    if len(matches) > 1:
        raise UnsafeWrite("Multiple accepted copies. Ask which record to resume.")
    if matches:
        return matches[0]
    for _, candidate in reversed(versions(path)):
        revision(candidate)
        if not marker(candidate).exists():
            return candidate
    return None


def review(draft, name, root=".", *, reconciled=False):
    """Bind consent to this draft, filename and the prior file seen at review."""
    workspace, source = revision(draft)
    draft_root(marker(source))
    if workspace != Path(root).resolve() or marker(source).exists():
        raise UnsafeWrite("Wrong workspace or rejected draft.")
    if not name or name.startswith(".") or Path(name).name != name or Path(name).suffix.lower() != source.suffix.lower():
        raise UnsafeWrite("Provide a filename with the draft's extension, without directories.")
    target = current_folder(source) / name
    record = receipt_dir(workspace) / (hashlib.sha256(name.encode()).hexdigest() + ".json")
    draft_root(record)
    if target.is_symlink() or (target.exists() and (not target.is_file() or target.stat().st_nlink != 1)):
        raise UnsafeWrite("Use a regular, unlinked filename.")
    previous = digest(target) if target.exists() else None
    if previous is not None:
        if not record.is_file():
            raise UnsafeWrite("Unmanaged file. Choose another filename.")
        old = json.loads(record.read_text())
        prior = workspace / old["draft"]
        if (old["name"] != name or prior.parent != source.parent
                or split_version(prior)[0] != split_version(source)[0]):
            raise UnsafeWrite("This filename belongs to another deliverable.")
        if previous != old["sha256"]:
            backup = store_upload(target, workspace)
            if digest(backup) != previous:
                raise UnsafeWrite("Player edits changed during backup.")
            # Remember the last proposal at conflict detection, even across sessions.
            conflict = record.with_name(f".conflict-{record.stem}-{previous}.txt")
            draft_root(conflict)
            if not conflict.exists():
                with conflict.open("x") as stream:
                    stream.write(str(split_version(latest(source))[1]))
            if not reconciled or split_version(source)[1] <= int(conflict.read_text()):
                raise UnsafeWrite(f"Player edits stored at {backup}. Reconcile into a new draft and review again.")
    info = dict(name=name, draft=str(source.relative_to(workspace)), sha256=digest(source),
                fingerprint=fingerprint(source), previous=previous)
    token = hashlib.sha256(json.dumps(info, sort_keys=True).encode()).hexdigest()
    return token, info, target, record


def accept(draft, name, root=".", *, approved=None, reconciled=False):
    token, info, target, record = review(draft, name, root, reconciled=reconciled)
    if approved != token:
        raise UnsafeWrite("Obtain approval for the exact reviewed version.")
    record.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=record.parent) as tmp:
        candidate = Path(tmp) / "copy"
        shutil.copyfile(draft, candidate)
        receipt = Path(tmp) / "receipt"
        receipt.write_text(json.dumps(dict(info, approval=token)))
        if digest(candidate) != info["sha256"] or review(draft, name, root, reconciled=reconciled)[0] != token:
            raise UnsafeWrite("Files changed during approval.")
        if info["previous"] is None:
            os.link(candidate, target)
        else:
            candidate.replace(target)
        receipt.replace(record)
    return target


def publication(draft, name, root=".", *, approved=None, upload=None):
    """Only pass verified, immutable bytes to a create-only publisher."""
    _, info, target, record = review(draft, name, root)
    receipt = json.loads(record.read_text())
    data = target.read_bytes()
    if (approved != receipt["approval"] or info["fingerprint"] != receipt["fingerprint"]
            or hashlib.sha256(data).hexdigest() != receipt["sha256"]):
        raise UnsafeWrite("Only the exact accepted version may be published.")
    if upload:
        try:
            upload(name, data)
        except Exception as error:
            raise OSError(f"Upload failed. Approved file retained at {target}: {error}") from error
    return target


def init(root="."):
    root = Path(root)
    if (root / "input").is_symlink() or (root / "input/uploads").is_symlink():
        raise UnsafeWrite("Upload storage must be inside the working folder.")
    for folder in OUTPUT_DIRS:
        draft_root(root / folder / "probe")
    for folder in ("input/uploads", *OUTPUT_DIRS):
        (root / folder).mkdir(parents=True, exist_ok=True)
    return root


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=Path("."), help="Working folder that holds input/ and output/")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init").add_argument("files", nargs="*", type=Path)
    upload = commands.add_parser("store-upload")
    upload.add_argument("files", nargs="+", type=Path)
    for name in ("next-version", "latest", "resume", "reject"):
        commands.add_parser(name).add_argument("path", type=Path)
    copy = commands.add_parser("new-version")
    copy.add_argument("source", type=Path)
    copy.add_argument("path", type=Path)
    for action in ("review", "accept", "publish-check"):
        command = commands.add_parser(action)
        command.add_argument("draft", type=Path)
        command.add_argument("name")
        if action != "review":
            command.add_argument("--approved", required=True)
        if action != "publish-check":
            command.add_argument("--reconciled", action="store_true")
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
            print(accept(args.draft, args.name, args.root, approved=args.approved, reconciled=args.reconciled))
        elif args.command == "review":
            print(review(args.draft, args.name, args.root, reconciled=args.reconciled)[0])
        elif args.command == "publish-check":
            print(publication(args.draft, args.name, args.root, approved=args.approved))
        elif args.command == "reject":
            print(reject(args.path))
        elif args.command == "store-upload":
            for file in args.files:
                print(store_upload(file, args.root))
        elif args.command == "next-version":
            print(next_version(args.path))
        elif args.command in ("latest", "resume"):
            found = (latest if args.command == "latest" else resume)(args.path)
            if found is None:
                parser.exit(1, f"No numbered version of {args.path}\n")
            print(found)
        else:
            print(new_version(args.source, args.path))
    except (OSError, ValueError) as error:
        parser.exit(1, f"STOP: {error}\n")


if __name__ == "__main__":
    sys.exit(main())
