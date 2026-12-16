#!/usr/bin/env python3
"""Build the Gaston photo-update fixtures: his level 8 sheet as PNGs, and the same pages with
simulated handwriting for a level 9 update.

    python3 tests/build_handwritten_fixture.py SHEET.pdf [--fonts assets/fonts]
    python3 tests/build_handwritten_fixture.py --marks v2 [--ink pencil] [--fonts assets/fonts]

SHEET.pdf is Gaston's rendered level 8 Default Modern sheet (tests/e2e_fixture_v1.py output).
Writes tests/fixtures/existing_sheets/gaston-level-8/page-N.png and
tests/fixtures/existing_sheets/gaston-level-9-handwritten/page-N.png (red ink).
Without SHEET.pdf the marks are drawn on the saved gaston-level-8 PNGs. --marks v2 uses the
larger marks moved clear of borders (gaston-level-9-handwritten-v2/); --ink pencil draws them in
grey pencil (gaston-level-9-pencil-v2/), so the reader is tested on marks it can't find by color.
v1 stays as it was.

The red copy is for people: anyone looking at it can see what the fixture tests. What each mark
means and how the update must handle it is in gaston-level-9-handwritten.md; keep the two in step.
"""

import argparse
import math
import random
from pathlib import Path

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tests/fixtures/existing_sheets"
INKS = {"red": (0.80, 0.06, 0.08), "pencil": (0.36, 0.36, 0.38)}


def folder_name(ink, version):
    """v1 red keeps its original folder name; later versions and inks get their own folder."""
    if (ink, version) == ("red", "v1"):
        return "gaston-level-9-handwritten"
    return f"gaston-level-9-{'handwritten' if ink == 'red' else ink}-{version}"


INK = INKS["red"]
DPI = 150

# (page, kind, data). Rectangles are the field boxes of the Modern sheet in PDF points.
MARKS = [
    # Top margin
    (0, "write", ((60, 13), "LEVEL 9!!  (Dec session)", 13, -1)),
    # Level and XP
    (0, "strike", (262, 25, 289, 47)), (0, "write", ((292, 36), "9", 18, 0)),
    (0, "strike", (257, 55, 294, 68)), (0, "write", ((296, 78), "48000", 12, -4)),
    # Hit points: maximum and current, after a long rest
    (0, "strike", (438, 58, 481, 71)), (0, "write", ((466, 84), "75", 14, 0)),
    (0, "strike", (378, 45, 426, 72)), (0, "write", ((392, 88), "75", 16, -2)),
    # Hit Dice: total and spent
    (0, "strike", (492, 58, 530, 72)), (0, "write", ((503, 84), "9d8", 12, 0)),
    (0, "strike", (492, 36, 529, 50)), (0, "write", ((530, 47), "0", 13, 0)),
    # Proficiency bonus only; the player did not touch the skills or saves
    (0, "strike", (42, 146, 73, 168)), (0, "write", ((76, 164), "+4", 15, 0)),
    # Only the longsword's attack bonus is updated
    (0, "strike", (336, 196, 380, 212)), (0, "write", ((372, 209), "+7", 12, 0)),
    # Class features: new level 9 benefits written in the margin of the box
    (0, "write", ((233, 520), "+ Contact Patron", 12, -2)),
    (0, "write", ((233, 536), "+ Gift of the Depths (7th invocation)", 12, -2)),
    # An unclear tentative mark beside Wisdom
    (0, "write", ((194, 330), "13?", 11, 8)),
    # Bottom margin reminder
    (0, "write", ((230, 768), "ask DM: does Love Bites scale at 9?", 12, -1)),
    # Page 2: spellcasting numbers
    (1, "strike", (12, 74, 47, 101)), (1, "write", ((118, 96), "15", 13, 0)),
    (1, "strike", (12, 102, 48, 127)), (1, "write", ((118, 124), "+7", 13, 0)),
    # Pact slots move from level 4 to level 5
    (1, "strike", (270, 85, 285, 95)), (1, "write", ((271, 108), "2", 11, 0)),
    # New prepared spell on the next free row
    (1, "write", ((22, 423), "5", 13, 0)), (1, "write", ((46, 423), "Hold Monster", 13, -1)),
    # Equipment: rope used up, two new items
    (1, "strike", (545, 448, 588, 462)), (1, "strike", (415, 459, 436, 473)),
    (1, "write", ((462, 568), "+ Ring of Swimming", 12, -2)),
    (1, "write", ((462, 582), "+ 50 ft silk rope", 12, -2)),
    # Gold after the session
    (1, "strike", (519, 704, 550, 723)), (1, "write", ((522, 740), "211", 13, 0)),
]

# v2 (Daniel, 2026-12-16: "You are bad at reading your own handwriting"): the same 22 marks, larger
# and moved off box borders and printed text, so a person can read every one at actual size.
# Strikes cover only the printed value, and each replacement sits in clear space beside it.
MARKS_V2 = [
    (0, "write", ((78, 27), "LEVEL 9!!  (Dec session)", 15, 0)),
    (0, "strike", (262, 25, 289, 47)), (0, "write", ((287, 44), "9", 21, 0)),
    (0, "strike", (257, 55, 294, 68)), (0, "write", ((212, 76), "48000", 14, -2)),
    (0, "strike", (438, 58, 481, 71)), (0, "write", ((466, 82), "75", 16, 0)),
    (0, "strike", (378, 45, 426, 72)), (0, "write", ((396, 41), "75", 17, 0)),
    (0, "strike", (492, 58, 518, 72)), (0, "write", ((513, 81), "9d8", 14, 0)),
    (0, "strike", (492, 36, 506, 50)), (0, "write", ((512, 49), "0", 16, 0)),
    (0, "strike", (42, 146, 73, 168)), (0, "write", ((77, 163), "+4", 17, 0)),
    (0, "strike", (336, 196, 357, 212)), (0, "write", ((361, 211), "+7", 15, 0)),
    (0, "write", ((233, 520), "+ Contact Patron", 14, -2)),
    (0, "write", ((233, 538), "+ Gift of the Depths (7th invocation)", 14, -2)),
    (0, "write", ((191, 323), "13?", 12, 0)),
    (0, "write", ((230, 768), "ask DM: does Love Bites scale at 9?", 14, -1)),
    (1, "strike", (12, 74, 47, 101)), (1, "write", ((116, 97), "15", 15, 0)),
    (1, "strike", (12, 102, 48, 127)), (1, "write", ((112, 124), "+7", 14, 0)),
    (1, "strike", (270, 85, 285, 95)), (1, "write", ((271, 111), "2", 15, 0)),
    (1, "write", ((21, 424), "5", 15, 0)), (1, "write", ((46, 424), "Hold Monster", 15, -1)),
    (1, "strike", (545, 448, 588, 462)), (1, "strike", (415, 459, 436, 473)),
    (1, "write", ((462, 566), "+ Ring of Swimming", 14, -2)),
    (1, "write", ((462, 583), "+ 50 ft silk rope", 14, -2)),
    (1, "strike", (519, 704, 550, 723)), (1, "write", ((522, 741), "211", 15, 0)),
]
VERSIONS = {"v1": MARKS, "v2": MARKS_V2}


def write(page, at, text, size, angle, font):
    x, y = at
    morph = (pdf.Point(x, y), pdf.Matrix(angle))
    page.insert_text((x, y), text, fontname="hand", fontfile=str(font), fontsize=size, color=INK, morph=morph)


def strike(page, rect, rng):
    rect = pdf.Rect(rect)
    y = rect.y0 + rect.height * 0.55
    wobble = rng.uniform(-2, 2)
    page.draw_line((rect.x0 - 2, y + wobble), (rect.x1 + 2, y - wobble), color=INK, width=1.6)


def arrow(page, start, end):
    page.draw_line(start, end, color=INK, width=1.2)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    for side in (-1, 1):
        a = angle + math.pi + side * 0.5
        page.draw_line(end, (end[0] + 5 * math.cos(a), end[1] + 5 * math.sin(a)), color=INK, width=1.2)


def render(doc, folder):
    folder.mkdir(parents=True, exist_ok=True)
    for page in doc:
        page.get_pixmap(dpi=DPI).save(folder / f"page-{page.number + 1}.png")


def from_pngs(folder):
    """A PDF whose pages are the saved level 8 PNGs at their real size, so marks land where they did."""
    doc = pdf.open()
    for png in sorted(folder.glob("page-*.png")):
        pix = pdf.Pixmap(str(png))
        page = doc.new_page(width=pix.width * 72 / DPI, height=pix.height * 72 / DPI)
        page.insert_image(page.rect, filename=str(png))
    return doc


def main():
    global INK
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sheet", type=Path, nargs="?")
    parser.add_argument("--fonts", type=Path, default=ROOT / "assets/fonts")
    parser.add_argument("--ink", choices=sorted(INKS), default="red")
    parser.add_argument("--marks", choices=sorted(VERSIONS), default="v1")
    args = parser.parse_args()
    font = args.fonts / "Caveat.ttf"
    INK = INKS[args.ink]
    if args.sheet is None and (args.ink, args.marks) == ("red", "v1"):
        parser.error("v1 in red is drawn on the rendered SHEET.pdf")
    with (pdf.open(args.sheet) if args.sheet else from_pngs(OUT / "gaston-level-8")) as doc:
        if args.sheet:
            render(doc, OUT / "gaston-level-8")
        rng = random.Random(9)
        for number, kind, data in VERSIONS[args.marks]:
            page = doc[number]
            if kind == "write":
                write(page, *data, font=font)
            elif kind == "strike":
                strike(page, data, rng)
            else:
                arrow(page, *data)
        render(doc, OUT / folder_name(args.ink, args.marks))
    print(f"Wrote {OUT / folder_name(args.ink, args.marks)}")


if __name__ == "__main__":
    main()
