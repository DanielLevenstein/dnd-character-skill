#!/usr/bin/env python3
"""Rebuild both blank downloads from the bundled base sheets and Fancy appendix.

Install: python3 -m pip install -r requirements.txt
Run:     python3 scripts/update_downloads.py
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import re
import tempfile

import fitz

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / '.agents/skills/create-dnd-character-sheets/assets/templates'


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


def rebuild(edition: str, appendix: Path, destination: Path) -> Path:
    base_path = TEMPLATES / f'dnd-5e-{edition}-character-sheet-fillable.pdf'
    target = destination / f'DnD-{edition}-Extended-Character-Editable.pdf'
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
        with tempfile.TemporaryDirectory(dir=destination) as temp:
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
                backstory = [w for w in result[-1].widgets() if w.field_name == 'Appendix_FullBackstory']
                assert len(backstory) == 1, 'Template must end with a Full Backstory field'
                assert backstory[0].rect.width > result[-1].rect.width * .7, 'Backstory must be full width'
            candidate.replace(target)
    print(f'{edition}: {target} ({base_count} main pages + {len(extra_widgets)} appendix pages)')
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--template', type=Path, default=TEMPLATES / 'Character Template Fancy.v3.pdf',
                        help='Appendix PDF; defaults to the current Fancy v3 file on disk')
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'input/templates')
    args = parser.parse_args()
    for edition in ('2014', '2024'):
        rebuild(edition, args.template.resolve(), args.output_dir.resolve())


if __name__ == '__main__':
    main()
