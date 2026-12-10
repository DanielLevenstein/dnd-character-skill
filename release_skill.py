#!/usr/bin/env python3
"""Build the standalone skill ZIP and seven blank template downloads.

Install: python3 -m pip install -r requirements.txt
Run:     python3 release_skill.py
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import re
import shutil
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

import pymupdf as fitz

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / '.agents/skills/create-dnd-character-sheets'
TEMPLATES = SKILL / 'assets/templates'


def repair_field_tree(document: fitz.Document) -> None:
    """Register each widget's root field, preserving parent/child relationships."""
    roots: set[int] = set()
    for page in document:
        for widget in page.widgets():
            current = widget.xref
            seen: set[int] = set()
            while True:
                if current in seen:
                    raise ValueError('Cycle in PDF form field parents')
                seen.add(current)
                kind, value = document.xref_get_key(current, 'Parent')
                if kind != 'xref':
                    break
                current = int(value.split()[0])
            roots.add(current)
    kind, value = document.xref_get_key(document.pdf_catalog(), 'AcroForm')
    fields = '[' + ' '.join(f'{xref} 0 R' for xref in sorted(roots)) + ']'
    if kind == 'xref':
        document.xref_set_key(int(value.split()[0]), 'Fields', fields)
    else:
        document.xref_set_key(document.pdf_catalog(), 'AcroForm/Fields', fields)


def render_hash(page: fitz.Page, *, annotations: bool = True) -> str:
    return hashlib.sha256(page.get_pixmap(annots=annotations).samples).hexdigest()


def rebuild(edition: str, appendix: Path, destination: Path, filename: str) -> Path:
    base_path = TEMPLATES / f'dnd-5e-{edition}-character-sheet-fillable.pdf'
    target = destination / filename
    with fitz.open(base_path) as base, fitz.open(appendix) as extra:
        before = [render_hash(page) for page in base]
        base_widgets = [[(w.field_name, w.field_value) for w in page.widgets()] for page in base]
        extra_widgets = [[(w.field_name, w.field_value) for w in page.widgets()] for page in extra]
        base_count = len(base)
        # Preserve template page artwork and fields; change only printed footer numbers.
        for index, page in enumerate(extra):
            matches = []
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines', []):
                    for span in line['spans']:
                        rect = fitz.Rect(span['bbox'])
                        if re.fullmatch(r'\d+', span['text']) and rect.y0 > page.rect.height - 48:
                            matches.append((rect, span['size']))
            for rect, size in matches:
                page.add_redact_annot(rect, fill=(1, 1, 1))
            if matches:
                page.apply_redactions()
            for rect, size in matches:
                page.insert_text((rect.x0, rect.y1 - 2), str(base_count + index + 1),
                                 fontsize=size, fontname='helv', color=(.35, .35, .35))
        # Compare the saved page artwork independently of viewer-generated form appearances.
        expected_appendix = [render_hash(page, annotations=False) for page in extra]
        base.insert_pdf(extra, widgets=True)
        repair_field_tree(base)
        # Keep saved widget appearances visible after filling in PDF readers that honor this flag.
        base.need_appearances(False)
        destination.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".release-", dir=destination) as temp:
            candidate = Path(temp) / target.name
            # Keep appearance dictionaries independent so editing a field cannot repaint another.
            base.save(candidate, garbage=2, deflate=True, no_new_id=True)
            with fitz.open(candidate) as result:
                assert len(result) == base_count + len(extra), 'Wrong page count'
                for index, expected in enumerate(before):
                    assert render_hash(result[index]) == expected, 'Main page appearance changed'
                    assert [(w.field_name, w.field_value) for w in result[index].widgets()] == base_widgets[index]
                for index, expected in enumerate(extra_widgets):
                    page = result[base_count + index]
                    assert render_hash(page, annotations=False) == expected_appendix[index], 'Appendix artwork changed'
                    assert [(w.field_name, w.field_value) for w in page.widgets()] == expected
                    assert all(not w.field_flags & 1 for w in page.widgets()), 'Read-only appendix field'
                backstory = [w for w in result[-1].widgets()
                             if w.field_name in ('Appendix_FullBackstory', 'Dynamic_FullBackstory')]
                assert len(backstory) == 1, 'Template must end with a Full Backstory field'
                assert backstory[0].rect.width > result[-1].rect.width * .7, 'Backstory must be full width'
            candidate.replace(target)
    return target


def dynamic_appendix(edition: str, destination: Path) -> Path:
    """The Dynamic template, with its spell pages' subtitle naming the base."""
    target = destination / f'dynamic-{edition}.pdf'
    base = 'Classic' if edition == '2014' else 'Modern'
    with fitz.open(TEMPLATES / 'Appendix Template Dynamic v1.pdf') as pages:
        for page in pages:
            for widget in page.widgets():
                if widget.field_name.endswith('_Base'):
                    widget.field_value = f'{base} base layout'
                    widget.update()
                    # Saved appearances are drawn left-aligned; move the text to the middle.
                    width = fitz.get_text_length(widget.field_value, fontname='helv', fontsize=widget.text_fontsize)
                    stream = int(pages.xref_get_key(widget.xref, 'AP/N')[1].split()[0])
                    pages.update_stream(stream, re.sub(
                        rb'(BT\n(?:[^\n]*\n)*?)[\d.]+ ([\d.]+ Td)',
                        lambda m: m[1] + b'%.2f ' % ((widget.rect.width - width) / 2) + m[2],
                        pages.xref_stream(stream), count=1))
        repair_field_tree(pages)
        pages.save(target, garbage=2, deflate=True)
    return target


def package_skill(destination: Path) -> None:
    resources = sorted(
        path
        for folder in ("assets/examples", "assets/templates", "references", "scripts")
        for path in (SKILL / folder).iterdir()
        if path.is_file()
        and not path.name.startswith((".", "~$"))
        and path.suffix in {".md", ".json", ".pdf", ".docx", ".py"}
    )
    resources.extend(sorted((TEMPLATES / ".json").glob("*.json")))
    with ZipFile(destination, "w", compression=ZIP_DEFLATED) as archive:
        archive.write(ROOT / "LICENSE.txt", Path(SKILL.name) / "LICENSE.txt")
        for path in [SKILL / "SKILL.md", *resources]:
            archive.write(path, Path(SKILL.name) / path.relative_to(SKILL))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--template', type=Path, default=TEMPLATES / 'Character Template Fancy.v4.pdf',
                        help='Appendix PDF; defaults to the bundled Fancy v4 template')
    parser.add_argument('--dist-dir', type=Path, default=ROOT / 'dist',
                        help='Release directory for the ZIP and templates folder')
    args = parser.parse_args()
    destination = args.dist_dir.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    archive_name = f'{SKILL.name}.zip'
    with tempfile.TemporaryDirectory(prefix=".release-", dir=destination) as temp:
        staging = Path(temp)
        templates_dir = staging / 'templates'
        templates = [
            rebuild('2014', args.template.resolve(), templates_dir, 'Classic-Fancy-Sheet.pdf'),
            rebuild('2024', args.template.resolve(), templates_dir, 'Modern-Fancy-Sheet.pdf'),
            rebuild('2014', dynamic_appendix('2014', staging), templates_dir, 'Classic-Dynamic-Sheet.pdf'),
            rebuild('2024', dynamic_appendix('2024', staging), templates_dir, 'Modern-Dynamic-Sheet.pdf'),
        ]
        downloads = {
            'dnd-5e-2014-character-sheet-fillable.pdf': 'Classic-Default-Sheet.pdf',
            'dnd-5e-2024-character-sheet-fillable.pdf': 'Modern-Default-Sheet.pdf',
            'Character Notes Template v1.docx': 'Character-Notes-Template.docx',
        }
        for source, filename in downloads.items():
            target = templates_dir / filename
            shutil.copyfile(TEMPLATES / source, target)
            templates.append(target)
        package_skill(staging / archive_name)

        (destination / 'templates').mkdir(exist_ok=True)
        for candidate in templates:
            target = destination / 'templates' / candidate.name
            candidate.replace(target)
            print(target)
        archive = destination / archive_name
        (staging / archive_name).replace(archive)
        print(archive)


if __name__ == '__main__':
    main()
