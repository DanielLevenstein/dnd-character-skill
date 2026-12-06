"""Package the standalone character sheet skill for upload to Claude chat."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents" / "skills" / "create-dnd-character-sheets"


def main():
    destination = ROOT / "dist" / f"{SKILL.name}.zip"
    destination.parent.mkdir(exist_ok=True)

    resources = sorted(
        path
        for folder in ("assets/examples", "assets/templates", "references", "scripts")
        for path in (SKILL / folder).iterdir()
        if path.is_file()
        and not path.name.startswith((".", "~$"))
        and path.suffix in {".md", ".pdf", ".docx", ".py"}
    )
    with ZipFile(destination, "w", compression=ZIP_DEFLATED) as archive:
        archive.write(ROOT / "LICENSE.txt", Path(SKILL.name) / "LICENSE.txt")
        for path in [SKILL / "SKILL.md", *resources]:
            archive.write(path, Path(SKILL.name) / path.relative_to(SKILL))
    print(destination)


if __name__ == "__main__":
    main()
