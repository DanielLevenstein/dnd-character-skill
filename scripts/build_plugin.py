"""Build the skills-only plugin ZIP from the standalone skill sources."""

import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents" / "skills" / "create-dnd-character-sheets"


def main():
    manifest = ROOT / "plugin.json"
    name = json.loads(manifest.read_text(encoding="utf-8"))["name"]
    destination = ROOT / "dist" / f"{name}.zip"
    destination.parent.mkdir(exist_ok=True)

    resources = sorted(
        path
        for folder in ("assets/templates", "references")
        for path in (SKILL / folder).iterdir()
        if path.is_file()
        and not path.name.startswith((".", "~$"))
        and path.suffix in {".md", ".pdf", ".docx"}
    )
    with ZipFile(destination, "w", compression=ZIP_DEFLATED) as archive:
        archive.write(manifest, "plugin.json")
        archive.write(ROOT / "LICENSE.txt", "LICENSE.txt")
        for path in [SKILL / "SKILL.md", *resources]:
            archive.write(path, Path("skills") / SKILL.name / path.relative_to(SKILL))
    print(destination)


if __name__ == "__main__":
    main()
