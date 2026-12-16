"""End-to-end: Gaston's level 8 to 9 update from the red handwriting on his printed sheet.

The Ollama model (OLLAMA_URL and OLLAMA_MODEL, the same settings as the other e2e tests) reads
Gaston's marked sheet twice, once marked in red (gaston-level-9-handwritten-v2/) and once in grey
pencil (gaston-level-9-pencil-v2/), and lists every handwritten mark. It looks at one enlarged area
at a time: the areas that differ from his level 8 sheet (gaston-level-8/), each next to the same
area before the marks, so it finds marks in any ink (tests/sheet_marks.py). The run scores that reading against the answer key, applies it to the
level 8 record (spell text and the class table from the live API), renders the level 9 Default
Modern sheet and compares the result with the expected level 9 record.

    python3 tests/e2e_level_up.py                       # live, with OLLAMA_MODEL
    python3 tests/e2e_level_up.py --model qwen2.5vl:7b  # live, with another model
    python3 tests/e2e_level_up.py --scripted            # answer key instead of a model
    python3 tests/e2e_level_up.py --ink pencil          # one copy only
    python3 tests/e2e_level_up.py --ink hard            # the hard example: v1 marks over borders and print
    python3 tests/e2e_level_up.py --reader contrast     # as for a photo that doesn't line up (tone contrast)
    python3 tests/e2e_level_up.py --reader pages        # whole pages in one call, the first version

Reading handwriting needs a model that accepts images. When the model has no vision capability (Ollama
/api/show), the run says so and exits 77 (skipped); set VISION_MODEL to an installed vision model to
use one for this test only.

Output: output/test/level_up/ (numbered sheet, change summary, model reading). Exit 1 when a
mark is missed or misread, or the level 9 record or sheet differs from the expected one.
"""
# e2e: needs-ollama

import argparse
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from level_up import (EXPECTED, LEVEL_8, MARKED, answer_key, apply_marks, compare_with_expected,  # noqa: E402
                      read_marks_ollama, score_marks)
from fill_base_sheet import base_for, fill, load_notes, values_from_notes  # noqa: E402
from sheet_text import find_internal_notes, sheet_values  # noqa: E402
import dnd_api  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output/test/level_up"
from e2e_fixture_v1 import DEFAULT_MODEL, OLLAMA_URL  # noqa: E402  (OLLAMA_MODEL, OLLAMA_URL)

SKIPPED = 77


def can_read_images(url, model):
    """True when Ollama reports a vision capability for the model, None when it can't tell."""
    from urllib.request import ProxyHandler, Request, build_opener
    request = Request(url.rstrip("/") + "/api/show", data=json.dumps({"model": model}).encode(),
                      headers={"Content-Type": "application/json"}, method="POST")
    try:
        with build_opener(ProxyHandler({})).open(request, timeout=30) as response:
            info = json.loads(response.read())
    except Exception:  # noqa: BLE001 - an unknown answer is decided by the reading itself
        return None
    capabilities = info.get("capabilities")
    return None if capabilities is None else "vision" in capabilities


def next_path(stem, suffix):
    numbers = [int(p.stem.rsplit("_", 1)[1]) for p in OUTPUT.glob(f"{stem}_*{suffix}") if p.stem.rsplit("_", 1)[1].isdigit()]
    return OUTPUT / f"{stem}_{max(numbers, default=0) + 1}{suffix}"


def live_spell(name):
    dnd_api.set_edition("2024")
    return dnd_api.spell_markdown(dnd_api.spell_entry(dnd_api.find_spell(name)))


def live_prepared_limit(cls, level):
    dnd_api.set_edition("2024")
    data = dnd_api.fetch(f"classes/{dnd_api.slug(cls)}/levels/{level}")
    return (data.get("spellcasting") or {}).get("prepared_spells")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ollama-url", default=OLLAMA_URL)
    parser.add_argument("--model", default=os.environ.get("VISION_MODEL") or DEFAULT_MODEL,
                        help="Ollama model that reads images (default: VISION_MODEL, else OLLAMA_MODEL)")
    parser.add_argument("--timeout", type=int, default=180, help="seconds per model call (default 180)")
    parser.add_argument("--no-cache", action="store_true",
                        help="ask the model again even for areas it already answered with the same images and prompt")
    parser.add_argument("--scripted", action="store_true", help="Use the answer key instead of a model")
    parser.add_argument("--reader", choices=["compare", "contrast", "tiles", "pages"], default="compare",
                        help="compare (default): each area that differs from the level 8 sheet, before and after; "
                             "contrast: areas found by tone, as for a photo that doesn't line up; tiles: every tile; pages: whole pages in one call")
    parser.add_argument("--ink", choices=["red", "pencil", "both", "hard"], default="both",
                        help="which marked copy to read (default both: the reader must not depend on ink color; "
                             "hard: the v1 marks, small and over box borders, kept for later and not in the default run)")
    args = parser.parse_args(argv)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    if not args.scripted and can_read_images(args.ollama_url, args.model) is False:
        print(f"SKIP: {args.model} can't read images, and this test reads handwriting from photos. "
              f"Set VISION_MODEL to an installed vision model (for example qwen2.5vl:7b) to run it.")
        return SKIPPED
    results = {}
    for ink in (["red", "pencil"] if args.ink == "both" else [args.ink]):
        print(f"== {ink} marks ==")
        results[ink] = run(args, ink)
    print("FAIL" if any(results.values()) else "PASS", "Gaston level 9 update",
          ", ".join(f"{ink}: {'fail' if bad else 'pass'}" for ink, bad in results.items()))
    return 1 if any(results.values()) else 0


def run(args, ink):
    """Read one marked copy, apply it and compare; True when something failed."""
    failed = False
    key = answer_key()
    if args.scripted:
        marks, source = key, "answer key (scripted)"
    else:
        log = next_path(f"Gaston-Level-9-Reading-{ink}", ".txt")
        try:
            marks = read_marks_ollama(args.ollama_url, args.model, timeout=args.timeout, log=log,
                                      reader=args.reader, pages=MARKED[ink], crops_dir=Path(log).with_suffix(""),
                                      cache=None if args.no_cache else OUTPUT / ".cache")
        except (RuntimeError, ValueError, KeyError) as error:
            print(f"FAIL reading the marks with {args.model}: {error}", file=sys.stderr)
            return True
        source = f"{args.model} (log: {log})"
    score = score_marks(marks, key)
    found = len(key) - len(score.get("missed", [])) - len(score.get("misread", []))
    print(f"Marks read by {source}: {found} of {len(key)} read correctly, {len(score.get('extra', []))} extra.")
    for mark in score.get("missed", []):
        failed = True
        print(f"  MISSED  page {mark['page']}, {mark['location']}: {mark['new'] or mark['old']}")
    for pair in score.get("misread", []):
        failed = True
        print(f"  MISREAD page {pair['expected']['page']}, {pair['expected']['location']}: "
              f"expected {pair['expected']['new']!r}, read {pair['read'].get('new')!r}")
    for mark in score.get("extra", []):
        print(f"  EXTRA   page {mark.get('page')}, {mark.get('location')}: {mark.get('new')!r} (not in the key)")

    old, old_note = load_notes(LEVEL_8)
    try:
        new, new_note, changes = apply_marks(old, old_note, marks, spell_markdown=live_spell,
                                             prepared_limit=live_prepared_limit)
    except (dnd_api.NotFound, dnd_api.Unreachable) as error:
        print(f"FAIL looking up rules text: {error}", file=sys.stderr)
        return True
    except (KeyError, ValueError, TypeError, AttributeError) as error:
        print(f"FAIL applying the reading: {error!r}", file=sys.stderr)
        return True
    summary = next_path("Gaston-Level-9-Change-Summary", ".md")
    summary.write_text("# Gaston level 9: change summary\n\n| Value | Old | New | Source |\n|---|---|---|---|\n" + "".join(
        f"| {what} | {json.dumps(before, ensure_ascii=False)} | {json.dumps(after, ensure_ascii=False)} | {how} |\n"
        for what, before, after, how in changes), encoding="utf-8")

    expected, expected_note = load_notes(EXPECTED)
    problems = compare_with_expected(new, expected)
    with TemporaryDirectory() as tmp:
        draft = Path(tmp) / "output/character_sheets/drafts/Gaston-Level-9-Default-Modern_1.pdf"
        try:
            fill(base_for(new), values_from_notes(new, new_note), draft, casting=True)
        except ValueError as error:
            print(f"FAIL rendering the level 9 sheet: {error}", file=sys.stderr)
            return True
        sheet = next_path("Gaston-Level-9-Default-Modern", ".pdf")
        sheet.write_bytes(draft.read_bytes())
    values = sheet_values(sheet)
    if notes := find_internal_notes(values):
        problems.append(f"internal notes on the sheet: {notes}")
    wanted = values_from_notes(expected, expected_note)
    for field in ("level", "proficiency_bonus", "hit_points_max", "spell_save_dc", "spell_slots_5_total", "coins_gp"):
        if str(values.get(field)) != str(wanted.get(field)):
            problems.append(f"sheet {field}: expected {wanted.get(field)!r}, found {values.get(field)!r}")
    for problem in problems:
        failed = True
        print(f"  WRONG   {problem}")
    print(f"Sheet: {sheet}\nChange summary: {summary}")
    return failed


if __name__ == "__main__":
    sys.exit(main())
