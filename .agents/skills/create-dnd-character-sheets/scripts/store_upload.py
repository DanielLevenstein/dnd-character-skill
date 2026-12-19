"""Preserve each incoming attachment before importing its contents."""
import argparse
import hashlib
import os
from tempfile import TemporaryDirectory
from itertools import count
from pathlib import Path
import shutil


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.digest()


def store_upload(source: Path, root: Path, *, character=None) -> Path:
    if not source.is_file():
        raise FileNotFoundError(f"Expected an uploaded file: {source}")
    folder = root.resolve(strict=True)
    for name in ("input", "uploads"):
        folder /= name
        if folder.is_symlink():
            raise OSError(f"Refusing linked backup directory: {folder}")
        folder.mkdir(exist_ok=True)

    if character is not None:
        if (not character.strip() or character.startswith(".") or "/" in character
                or chr(92) in character or source.is_symlink() or source.resolve().parent != folder):
            raise ValueError("Use a character name and the verified upload path.")
        source = source.resolve()
        filename = source.with_name(character + source.suffix)
    else:
        filename = source
    if character is None and source.resolve().parent == folder:
        return source.resolve()

    expected = digest(source)
    # Publish only complete, verified bytes. Linking never replaces a prior upload.
    with TemporaryDirectory(dir=folder) as temp:
        candidate = Path(temp) / "upload"
        with source.open("rb") as original, candidate.open("xb") as stream:
            shutil.copyfileobj(original, stream)
        if digest(candidate) != expected or digest(source) != expected:
            raise OSError(f"Backup verification failed: {source}")
        for number in count():
            name = filename.name if not number else f"{filename.stem}_{number}{filename.suffix}"
            target = folder / name
            try:
                os.link(candidate, target)
                return target
            except FileExistsError:
                continue


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--character", help="Make the second copy from a verified upload.")
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    for path in args.files:
        try:
            print(store_upload(path, args.root, character=args.character))
        except (OSError, ValueError) as error:
            parser.exit(1, f"Could not preserve {path}: {error}\n")
