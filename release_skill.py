#!/usr/bin/env python3
"""Build the standalone skill ZIP and eight blank template downloads.

Install: python3 -m pip install -r requirements.txt
Run:     python3 release_skill.py
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parent
SKILL = ROOT / '.agents/skills/create-dnd-character-sheets'
TEMPLATES = SKILL / 'assets/templates'


def package_skill(destination: Path) -> None:
    resources = sorted(
        path
        for folder in ("assets/templates", "references", "scripts")
        for path in (SKILL / folder).rglob("*")
        if path.is_file()
        and not any(part.startswith((".", "~$")) for part in path.relative_to(SKILL).parts)
        and path.suffix in {".md", ".json", ".pdf", ".docx", ".py"}
    )
    with ZipFile(destination, "w", compression=ZIP_DEFLATED) as archive:
        archive.write(ROOT / "LICENSE.txt", Path(SKILL.name) / "LICENSE.txt")
        for path in [SKILL / "SKILL.md", *resources]:
            archive.write(path, Path(SKILL.name) / path.relative_to(SKILL))


def run_template_test(module: str, **paths: Path) -> None:
    env = os.environ.copy()
    env.update({key: str(path) for key, path in paths.items()})
    print(f"Checking {module}.py", file=sys.stderr, flush=True)
    subprocess.run([sys.executable, "-m", "unittest", "-v", f"unit.{module}"],
                   cwd=ROOT / "tests", env=env, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--template', type=Path, default=TEMPLATES / 'Character Template Fancy.v4.pdf',
                        help='Appendix PDF; defaults to the bundled Fancy v4 template')
    parser.add_argument('--dist-dir', type=Path, default=ROOT / 'dist',
                        help='Release directory for the ZIP and templates folder')
    args = parser.parse_args()
    run_template_test("test_agent_templates")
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
        run_template_test("test_distribution_templates", DND_TEST_DOWNLOADS=templates_dir,
                          DND_TEST_EXISTING=destination / "templates")
        run_template_test("test_word_fonts", DND_TEST_DOWNLOADS=templates_dir)
        run_template_test("test_pdf_fonts", DND_TEST_DOWNLOADS=templates_dir,
                          DND_TEST_EXISTING=destination / "templates", DND_FANCY_TEMPLATE=args.template)
        run_template_test("test_complex_captions")
        run_template_test("test_rambling_ranger")
        package_skill(staging / archive_name)

        (destination / 'templates').mkdir(exist_ok=True)
        for candidate in sorted(templates_dir.iterdir()):
            target = destination / 'templates' / candidate.name
            candidate.replace(target)
            print(target)
        archive = destination / archive_name
        (staging / archive_name).replace(archive)
        print(archive)


if __name__ == '__main__':
    main()
