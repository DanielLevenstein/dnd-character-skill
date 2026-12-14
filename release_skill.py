#!/usr/bin/env python3
"""Build the standalone skill ZIP, seven blank template downloads and the standalone pages.

Install: python3 -m pip install -r requirements.txt
Run:     python3 release_skill.py
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parent
SKILL = ROOT / '.agents/skills/create-dnd-character-sheets'
TEMPLATES = SKILL / 'assets/templates'
# Standalone one-page downloads (built by build_page_templates.py) -> dist/templates/pages names.
PAGES = {
    'Page Classic Backstory v1.pdf': 'Classic-Backstory.pdf',
    'Page Equipment and Session Notes v1.pdf': 'Equipment-and-Session-Notes.pdf',
    'Page Spell List Dynamic v1.pdf': 'Spell-List-Dynamic.pdf',
    'Page Spell List Fancy v1.pdf': 'Spell-List-Fancy.pdf',
    'Page Character Abilities v1.pdf': 'Character-Abilities.pdf',
    'Page Full Backstory v1.pdf': 'Full-Backstory.pdf',
}


def package_skill(destination: Path) -> None:
    resources = sorted(
        path
        for folder in ("assets/examples", "assets/templates", "references", "scripts")
        for path in (SKILL / folder).iterdir()
        if path.is_file()
        and not path.name.startswith((".", "~$"))
        and path.suffix in {".md", ".json", ".pdf", ".docx", ".py"}
    )
    with ZipFile(destination, "w", compression=ZIP_DEFLATED) as archive:
        archive.write(ROOT / "LICENSE.txt", Path(SKILL.name) / "LICENSE.txt")
        for path in [SKILL / "SKILL.md", *resources]:
            archive.write(path, Path(SKILL.name) / path.relative_to(SKILL))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--template', type=Path, default=TEMPLATES / 'Character Template Fancy.v5.pdf',
                        help='Appendix PDF; defaults to Fancy v5 (v4 plus the Equipment & Session Notes page)')
    parser.add_argument('--dist-dir', type=Path, default=ROOT / 'dist',
                        help='Release directory for the ZIP and templates folder')
    args = parser.parse_args()
    destination = args.dist_dir.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    archive_name = f'{SKILL.name}.zip'
    with tempfile.TemporaryDirectory(prefix=".release-", dir=destination) as temp:
        staging = Path(temp)
        templates_dir = staging / 'templates'
        subprocess.run([
            sys.executable, str(SKILL / 'scripts/generate_blank_sheets.py'),
            '--template', str(args.template.resolve()), '--output-dir', str(templates_dir),
        ], check=True, stdout=subprocess.DEVNULL)
        package_skill(staging / archive_name)

        (destination / 'templates').mkdir(exist_ok=True)
        for candidate in sorted(templates_dir.iterdir()):
            target = destination / 'templates' / candidate.name
            candidate.replace(target)
            print(target)
        (destination / 'templates/pages').mkdir(exist_ok=True)
        for source, name in PAGES.items():
            target = destination / 'templates/pages' / name
            shutil.copyfile(TEMPLATES / source, target)
            print(target)
        archive = destination / archive_name
        (staging / archive_name).replace(archive)
        print(archive)


if __name__ == '__main__':
    main()
