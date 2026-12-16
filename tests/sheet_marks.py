"""Find handwritten marks on a photographed or scanned sheet, in any ink, and cut them into readable crops.

A small vision model reading a whole page misses most short marks (a struck "8" with "9" beside
it) and reports printed values as marks. So the reader looks at one area at a time, enlarged,
next to the same area of the previous sheet:

* compare (default): an update always has the sheet as it was last printed. Where the photo lines
  up with that render (a scan, or the test fixtures), the pixels that changed are the marks, in
  pen, pencil or any color. Changed pixels are grouped into areas (a struck value and its
  replacement together).
* fields: when the sheet's layout is known (the form fields of the PDF it was printed from), each
  changed area is assigned to the box it is written in or beside, and all the marks for one box are
  read together. The model is then told which box it is looking at instead of having to name it:
  a 7B model reads "75" correctly but often files it under the wrong box.
* contrast: when the photo doesn't line up (different size, so no pixel comparison is possible),
  marks are found by their tone against the page (Daniel): pencil and pen rarely match the printer's
  black. Tones are measured relative to the page's own paper and darkest print, never as absolute
  hues, so lighting and ink color don't matter. Kept: colored pixels (relative chroma) and mid-tones
  that aren't the anti-aliased edge of black print; dropped: thin straight lines (printed rules and borders). Known
  gap: a pencil line struck through printed text with nothing written beside it is mostly hidden
  by the print it crosses.
* tiles: every overlapping tile of the page (slow, for comparison).

Each area goes to the model as two enlarged images: the sheet now, with the area outlined, and
the same area before (when the sizes match).

    python3 tests/sheet_marks.py BEFORE.png AFTER.png [OUT_DIR]   # writes the crops to look at

Pillow only (no numpy).
"""

from dataclasses import dataclass
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

CELL = 4          # pixels per grid cell when grouping changed pixels
JOIN = 26         # changed cells closer than this many pixels belong to one area
CONTEXT = 110     # printed context kept around each area, in pixels
SCALE = 2         # enlargement of each crop
MIN_PIXELS = 25   # smaller changes are noise
ROW_GAP = 170     # areas on the same line this close are one mark (a struck value, its replacement beside it)
MAX_WIDTH = 360   # never join past this width, so a busy row of separate values stays separate
COLUMN_GAP = 32   # likewise for a replacement written just below the struck value
CHANGED = 48      # grey-level difference that counts as a mark (pencil on white is about 150)
TILE = 420        # tile size for photos that don't line up, in pixels
OVERLAP = 120


PIECE = 12        # pieces this close are one stroke when assigning marks to boxes (boxes can be 25 px apart)
NEAR = 36         # a mark this close to a box (in pixels) belongs to it, e.g. a replacement written beside it


@dataclass
class Box:
    """A box printed on the sheet, from the form field it holds: what a mark in it changes."""
    field: str        # the reading's field name (level, hp_max, attack_bonus, ...)
    item: str         # fixed item for the box (ability name, slot level), else ""
    label: str        # what the box is called on the sheet, for the prompt
    rect: tuple       # (x0, y0, x1, y1) in page pixels
    group: str = ""   # boxes with the same field and group are read together (one weapon row)

    @property
    def key(self):
        return (self.field, self.item, self.group)


@dataclass
class Region:
    page: int
    box: tuple        # (x0, y0, x1, y1) of the marks, in page pixels
    pixels: int
    target: Box = None  # the box the marks belong to, when the layout is known

    def padded(self, size, pad=CONTEXT):
        x0, y0, x1, y1 = self.box
        return (max(0, x0 - pad), max(0, y0 - pad // 2), min(size[0], x1 + pad), min(size[1], y1 + pad // 2))


def lines_up(before, after):
    return before is not None and before.size == after.size


def changed_mask(before, after):
    """Pixels that differ between the previous sheet and the photo, whatever the ink color."""
    diff = ImageChops.difference(before.convert("L"), after.convert("L"))
    return diff.point(lambda v: 255 if v > CHANGED else 0).convert("1")


DARK, MID = 0.25, 0.42   # relative tone: below DARK is print black; DARK..MID is pencil or pen
COLOR = 0.30             # relative chroma above which a pixel is colored ink
HALO = 7                 # anti-aliased edge around black print, in pixels
LINE = 8                 # thinner components are printed rules and borders (and, sadly, lone strikes)


def tone_mask(image):
    """Pixels whose tone stands out from the printer's black and the paper, relative to this page."""
    rgb = image.convert("RGB")
    grey = rgb.convert("L")
    hist = grey.histogram()
    total = sum(hist)

    def percentile(fraction):
        seen = 0
        for value, count in enumerate(hist):
            seen += count
            if seen >= total * fraction:
                return value
        return 255

    ink, paper = percentile(0.01), percentile(0.5)
    span = max(1, paper - ink)
    black = grey.point(lambda v: 255 if (v - ink) / span < DARK else 0)
    halo = black.filter(ImageFilter.MaxFilter(HALO)).load()
    flat = getattr(Image.Image, "get_flattened_data", Image.Image.getdata)
    out = []
    for i, ((r, g, b), v) in enumerate(zip(flat(rgb), flat(grey))):
        rel = (v - ink) / span
        chroma = (max(r, g, b) - min(r, g, b)) / span
        x, y = i % rgb.width, i // rgb.width
        out.append(255 if (chroma > COLOR and rel < 0.9) or (DARK <= rel <= MID and not halo[x, y]) else 0)
    mask = Image.new("L", rgb.size)
    mask.putdata(out)
    return mask.convert("1")


def contrast_regions(image, page=1):
    """Areas found by tone contrast, without printed rules."""
    mask = tone_mask(image)
    pieces = group(mask, page, join=False, reach_px=CELL)
    keep = Image.new("1", mask.size)
    kept, source = keep.load(), mask.load()
    for piece in pieces:
        x0, y0, x1, y1 = piece.box
        if min(x1 - x0, y1 - y0) <= LINE:
            continue
        for y in range(y0, y1):
            for x in range(x0, x1):
                if source[x, y]:
                    kept[x, y] = 1
    return group(keep, page)


def regions(after, before, page=1, boxes=None):
    """Areas with handwriting: grouped changes when the images line up, else tone contrast.

    With boxes (the page's printed boxes, see Box), changes are grouped by the box they belong to;
    changes near no known box (margins, notes) are grouped as before and have no target."""
    if not lines_up(before, after):
        return contrast_regions(after, page)
    mask = changed_mask(before, after)
    if not boxes:
        return group(mask, page)
    by_box, loose = {}, []
    for part in group(mask, page, join=False, reach_px=PIECE):
        box = nearest_box(part.box, boxes)
        if box is None:
            loose.append(part)
        else:
            by_box.setdefault(box.key, (box, []))[1].append(part)
    # A replacement written well to the side of its box (beyond NEAR) goes with the struck value on its line.
    for part in list(loose):
        line = [(gap, key) for key, (box, parts) in by_box.items() for other in parts
                if (gap := max(part.box[0], other.box[0]) - min(part.box[2], other.box[2])) <= ROW_GAP
                and min(part.box[3], other.box[3]) - max(part.box[1], other.box[1]) > -4]
        if line:
            by_box[min(line)[1]][1].append(part)
            loose.remove(part)
    found = [Region(page, union(p.box for p in parts), sum(p.pixels for p in parts), box)
             for box, parts in by_box.values()]
    found += join_rows(loose)
    found.sort(key=lambda r: (r.box[1] // 40, r.box[0]))
    return found


def union(rects):
    rects = list(rects)
    return (min(r[0] for r in rects), min(r[1] for r in rects), max(r[2] for r in rects), max(r[3] for r in rects))


def nearest_box(rect, boxes, near=NEAR):
    """The box a mark at rect belongs to: the one it overlaps most, else the closest within near pixels."""
    def overlap(a, b):
        return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))

    def gap(a, b):
        dx = max(0, max(a[0], b[0]) - min(a[2], b[2]))
        dy = max(0, max(a[1], b[1]) - min(a[3], b[3]))
        return (dx * dx + dy * dy) ** 0.5

    best = max(boxes, key=lambda b: overlap(rect, b.rect), default=None)
    if best is not None and overlap(rect, best.rect):
        return best
    close = [(gap(rect, b.rect), i) for i, b in enumerate(boxes) if gap(rect, b.rect) <= near]
    return boxes[min(close)[1]] if close else None


def tiles(image, page=1, size=TILE, overlap=OVERLAP):
    step = size - overlap
    width, height = image.size
    found = []
    for y in range(0, max(1, height - overlap), step):
        for x in range(0, max(1, width - overlap), step):
            found.append(Region(page, (x, y, min(width, x + size), min(height, y + size)), 0))
    return found


def group(mask, page, join=True, reach_px=JOIN):
    """Group marked pixels into areas: a struck value and the replacement written beside it end up together.

    join=False keeps the pieces apart (before join_rows), to assign each to its box."""
    width, height = mask.size
    counts = {}
    pixels = mask.load()
    for y in range(height):
        for x in range(width):
            if pixels[x, y]:
                key = (x // CELL, y // CELL)
                counts[key] = counts.get(key, 0) + 1
    reach = max(1, reach_px // CELL)
    seen, found = set(), []
    for start in counts:
        if start in seen:
            continue
        seen.add(start)
        stack, cells = [start], []
        while stack:
            cx, cy = stack.pop()
            cells.append((cx, cy))
            for dx in range(-reach, reach + 1):
                for dy in range(-reach, reach + 1):
                    nxt = (cx + dx, cy + dy)
                    if nxt in counts and nxt not in seen:
                        seen.add(nxt)
                        stack.append(nxt)
        total = sum(counts[c] for c in cells)
        if total < MIN_PIXELS:
            continue
        xs = [c[0] for c in cells]
        ys = [c[1] for c in cells]
        box = (min(xs) * CELL, min(ys) * CELL, min(width, (max(xs) + 1) * CELL), min(height, (max(ys) + 1) * CELL))
        found.append(Region(page, box, total))
    if join:
        found = join_rows(found)
    found.sort(key=lambda r: (r.box[1] // 40, r.box[0]))
    return found


def join_rows(found):
    """Join areas on one line within ROW_GAP, or one just below the other within COLUMN_GAP."""
    merged = True
    while merged:
        merged = False
        for i, a in enumerate(found):
            for b in found[i + 1:]:
                overlap = min(a.box[3], b.box[3]) - max(a.box[1], b.box[1])
                gap = max(a.box[0], b.box[0]) - min(a.box[2], b.box[2])
                if (overlap > -4 and gap <= ROW_GAP) or (gap < 0 and -overlap <= COLUMN_GAP):
                    box = (min(a.box[0], b.box[0]), min(a.box[1], b.box[1]), max(a.box[2], b.box[2]), max(a.box[3], b.box[3]))
                    if box[2] - box[0] > max(MAX_WIDTH, a.box[2] - a.box[0], b.box[2] - b.box[0]):
                        continue
                    found = [r for r in found if r is not a and r is not b] + [Region(a.page, box, a.pixels + b.pixels)]
                    merged = True
                    break
            if merged:
                break
    return found


def crops(after, before, region):
    """Enlarged images for one area: the sheet now with the area outlined, and the same area before.

    For a tile (no grouping), the tile itself is the area and has no outline. The second image is
    None when the previous sheet doesn't line up with the photo.
    """
    grow = lambda im: im.resize((im.width * SCALE, im.height * SCALE), Image.LANCZOS)  # noqa: E731
    now = after.convert("RGB")
    outer = region.padded(now.size) if region.pixels else region.box
    context = now.crop(outer)
    if region.pixels:
        x0, y0, x1, y1 = region.box
        ImageDraw.Draw(context).rectangle((x0 - outer[0] - 4, y0 - outer[1] - 4, x1 - outer[0] + 4, y1 - outer[1] + 4),
                                          outline=(0, 120, 255), width=2)
    then = grow(before.convert("RGB").crop(outer)) if lines_up(before, after) else None
    return grow(context), then


def main():
    before, after = Image.open(sys.argv[1]), Image.open(sys.argv[2])
    out = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("sheet-mark-crops")
    out.mkdir(parents=True, exist_ok=True)
    found = regions(after, before)
    for number, region in enumerate(found, 1):
        now, then = crops(after, before, region)
        now.save(out / f"area-{number:02d}-now.png")
        if then:
            then.save(out / f"area-{number:02d}-before.png")
        print(number, region.box, region.pixels)
    print(f"{len(found)} areas; crops in {out}")


if __name__ == "__main__":
    main()


def isolate_writing(mask, area):
    """Separate thin cross-outs from writing on a registered 150 dpi scan.

    Split components at empty columns too, since a digit can be just one pixel
    away from the end of a strike. Return page coordinates for the strikes.
    """
    import re
    from PIL import ImageOps

    ink = mask.crop(area.box)
    strikes = []
    for part in group(ink, area.page, join=False, reach_px=CELL):
        left, top, right, bottom = part.box
        piece = ink.crop(part.box)
        a, b, c, d = piece.getbbox()
        # A line crossing print can have gaps where the two shades coincide.
        spans = [(a, c)] if d - b <= 14 else [
            run.span() for run in re.finditer(b"\x01+", bytes(piece.getprojection()[0]))]
        for start, stop in spans:
            x, end = left + start, left + stop
            if end - x < 36:
                continue
            strip = ink.crop((x, top, end, bottom))
            _, y, _, low = strip.getbbox()
            if low - y > 14:
                continue
            x0, y0 = area.box[:2]
            strikes.append((x0 + x, y0 + top + y, x0 + end, y0 + top + low))
            ink.paste(0, (x, top + y, end, top + low))
    remaining = group(ink, area.page, join=False, reach_px=PIECE)
    if not remaining:
        return None, strikes
    bounds = union(part.box for part in remaining)
    text = ImageOps.invert(ink.crop(bounds).convert("L"))
    text = ImageOps.expand(text, border=12, fill=255)
    return text.resize((4 * text.width, 4 * text.height), Image.LANCZOS), strikes
