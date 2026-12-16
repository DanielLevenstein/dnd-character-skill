"""Finding Gaston's handwritten marks without relying on ink color (tests/sheet_marks.py)."""
from pathlib import Path
import json
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PIL import Image  # noqa: E402

import level_up  # noqa: E402
from build_handwritten_fixture import DPI, MARKS_V2  # noqa: E402
from sheet_marks import contrast_regions, crops, regions, tiles  # noqa: E402

SHEETS = Path(__file__).resolve().parent / "fixtures/existing_sheets"
PX = DPI / 72


def inside(point, box, slack=6):
    x, y = point
    return box[0] - slack <= x <= box[2] + slack and box[1] - slack <= y <= box[3] + slack


def page(folder, n):
    return Image.open(SHEETS / folder / f"page-{n}.png")


class AreaTests(unittest.TestCase):
    def test_unmarked_sheet_has_no_areas(self):
        for n in (1, 2):
            self.assertEqual(regions(page("gaston-level-8", n), page("gaston-level-8", n), n), [])

    def test_every_mark_is_found_in_red_and_in_pencil(self):
        for ink, folder in level_up.VARIANTS.items():
            found = {n: [r.box for r in regions(page(folder, n), page("gaston-level-8", n), n)] for n in (1, 2)}
            for number, kind, data in MARKS_V2:
                if kind == "write":
                    (x, y) = data[0]
                    point = ((x + 3) * PX, (y - 3) * PX)
                else:
                    x0, y0, x1, y1 = data
                    point = ((x0 + x1) / 2 * PX, (y0 + y1) / 2 * PX)
                with self.subTest(ink=ink, mark=data):
                    self.assertTrue(any(inside(point, box) for box in found[number + 1]), found[number + 1])

    def test_same_areas_whatever_the_ink(self):
        for n in (1, 2):
            red = [r.box for r in regions(page(level_up.VARIANTS["red"], n), page("gaston-level-8", n), n)]
            pencil = [r.box for r in regions(page(level_up.VARIANTS["pencil"], n), page("gaston-level-8", n), n)]
            self.assertEqual(len(red), len(pencil))

    def test_photo_that_does_not_line_up_uses_tone_contrast(self):
        after = page(level_up.VARIANTS["pencil"], 1)
        smaller = page("gaston-level-8", 1).resize((1000, 1300))
        self.assertEqual(regions(after, smaller, 1), contrast_regions(after, 1))
        now, then = crops(after, smaller, regions(after, smaller, 1)[0])
        self.assertIsNone(then)

    def test_tone_contrast_finds_marks_in_any_ink(self):
        """Measured 2026-12-16: unmarked pages give 3 and 2 stray areas; in both inks every written mark is
        in an area or its enlarged surroundings. Strikes through print with nothing beside them (the rope)
        are the known gap."""
        for n, stray in ((1, 3), (2, 2)):
            self.assertLessEqual(len(contrast_regions(page("gaston-level-8", n), n)), stray)
        for ink, folder in level_up.VARIANTS.items():
            for n in (1, 2):
                image = page(folder, n)
                areas = contrast_regions(image, n)
                for number, kind, data in MARKS_V2:
                    if number != n - 1 or kind != "write":
                        continue
                    x, y = (data[0][0] + 3) * PX, (data[0][1] - 3) * PX
                    with self.subTest(ink=ink, mark=data[1]):
                        self.assertTrue(any(inside((x, y), a.padded(image.size)) for a in areas))

    def test_tiles_cover_the_page(self):
        after = page(level_up.VARIANTS["pencil"], 1)
        covered = set()
        for area in tiles(after, 1):
            covered.update((x, y) for x in range(area.box[0], area.box[2], 50) for y in range(area.box[1], area.box[3], 50))
        self.assertTrue(all((x, y) in covered for x in range(0, after.width, 50) for y in range(0, after.height, 50)))

    def test_crops_pair_now_and_before(self):
        after, before = page(level_up.VARIANTS["pencil"], 2), page("gaston-level-8", 2)
        area = regions(after, before, 2)[0]
        now, then = crops(after, before, area)
        self.assertEqual(now.size, then.size)
        self.assertGreater(now.width, area.box[2] - area.box[0])


class BoxTests(unittest.TestCase):
    """With the Modern form's fields, each mark's area is assigned to the box the answer key files it under."""

    def test_every_keyed_mark_has_an_area_for_its_box(self):
        layout = level_up.page_boxes()
        for ink in ("red", "pencil", "hard"):
            for n in (1, 2):
                areas = regions(page(level_up.MARKED[ink][n - 1].parent.name, n), page("gaston-level-8", n), n, layout[n - 1])
                boxes = {(a.target.field, a.target.item) for a in areas if a.target}
                for mark in level_up.answer_key():
                    if mark["page"] != n or mark["field"] == "other":
                        continue
                    item = mark["item"] if mark["field"] in ("ability_score", "spell_slots") else ""
                    with self.subTest(ink=ink, mark=mark["location"]):
                        self.assertIn((mark["field"], item), boxes)

    def test_struck_value_and_replacement_written_far_beside_it_are_one_area(self):
        layout = level_up.page_boxes()
        areas = regions(page(level_up.VARIANTS["red"], 2), page("gaston-level-8", 2), 2, layout[1])
        dc = next(a for a in areas if a.target and a.target.field == "spell_save_dc")
        self.assertGreater(dc.box[2] - dc.box[0], 200)  # the struck 14 and the 15 written past the box


class ReaderTests(unittest.TestCase):
    def test_one_call_per_area_with_before_image_and_no_duplicates(self):
        key = level_up.answer_key()
        calls = []

        def chat(url, model, prompt, images, schema, timeout=600):
            calls.append((len(images), bool(re.search(r"\b(red|ink colou?r)\b", prompt, re.I))))
            number = 1 if "part of page 1" in prompt else 2
            item = schema["properties"]["marks"]["items"]["properties"]
            fields, items = item["field"]["enum"], item["item"].get("enum")
            marks = [{k: v for k, v in m.items() if k != "page"} for m in key if m["page"] == number
                     and m["field"] in fields and (not items or m["item"] in items)]
            return "", {"marks": marks}

        with mock.patch.object(level_up, "ollama_chat", side_effect=chat):
            marks = level_up.read_marks_ollama("http://x", "m", reader="paired", pages=level_up.MARKED["pencil"])
        self.assertEqual({c[0] for c in calls}, {2})
        self.assertFalse(any(c[1] for c in calls), "the prompt must not mention ink color")
        self.assertEqual(level_up.score_marks(marks, key), {})


class ReaderRobustnessTests(unittest.TestCase):
    def test_cut_off_answer_skips_the_area_instead_of_failing(self):
        def chat(url, model, prompt, images, schema, timeout=600):
            raise ValueError("Unterminated string starting at: line 289 column 7")

        with mock.patch.object(level_up, "ollama_chat", side_effect=chat):
            marks = level_up.read_marks_ollama("http://x", "m", reader="paired", pages=level_up.MARKED["pencil"])
        self.assertEqual(marks, [])

    def test_question_mark_value_is_tentative_and_answers_are_cached(self):
        calls = []

        def chat(url, model, prompt, images, schema, timeout=600):
            calls.append(1)
            fields = schema["properties"]["marks"]["items"]["properties"]["field"]
            answer = {"marks": []}
            if fields.get("enum") == ["ability_score"]:
                answer = {"marks": [{"location": "x", "kind": "change", "field": "ability_score", "item": "Wisdom",
                                     "old": "12", "new": "13?"}]}
            return json.dumps(answer), answer

        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as cache, mock.patch.object(level_up, "ollama_chat", side_effect=chat):
            marks = level_up.read_marks_ollama("http://x", "m", reader="paired", pages=level_up.MARKED["pencil"], cache=cache)
            first = len(calls)
            level_up.read_marks_ollama("http://x", "m", reader="paired", pages=level_up.MARKED["pencil"], cache=cache)
        wisdom = [m for m in marks if m["field"] == "ability_score"]
        self.assertEqual([m["kind"] for m in wisdom], ["tentative"])
        self.assertEqual(len(calls), first)  # second run answered from the cache


if __name__ == "__main__":
    unittest.main()
