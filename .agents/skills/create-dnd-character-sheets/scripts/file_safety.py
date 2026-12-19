"""Protect player inputs from generated files, including indirect writes."""
from pathlib import Path


def check_output(path):
    """Check both the requested path and the destination of any links."""
    path = Path(path)
    # A workspace can itself live inside an unrelated folder named uploads.
    ancestors = Path.cwd().resolve().parents
    for candidate in (path.absolute(), path.resolve()):
        for folder in candidate.parents:
            if folder.name.casefold() in {"input", "uploads"} and folder not in ancestors:
                raise ValueError(f"Read-only source directory: {folder}. Save generated files under output/.")
    if path.is_symlink() or (path.is_file() and path.stat().st_nlink > 1):
        raise ValueError(f"Refusing to write through a linked file: {path}")
