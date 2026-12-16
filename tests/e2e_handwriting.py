"""Score Gaston's handwriting independently of rules, progression and export.

Run python3 tests/e2e_handwriting.py --no-cache for red and pencil.
Use --ink hard for the older stress case. Set VISION_MODEL in .env or the shell.
The output contains observations for review, never approval to update a sheet.
"""
# e2e: needs-ollama

import argparse
import json
import os
from pathlib import Path
import sys

from level_up import MARKED, answer_key, read_marks_ollama, score_marks
from e2e_fixture_v1 import DEFAULT_MODEL, OLLAMA_URL

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output/test/handwriting"
SKIPPED = 77


def vision_model():
    if os.environ.get("VISION_MODEL"):
        return os.environ["VISION_MODEL"]
    path = ROOT / ".env"
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            key, _, value = line.partition("=")
            if key.strip() == "VISION_MODEL":
                return value.strip().strip("'\"") or DEFAULT_MODEL
    return DEFAULT_MODEL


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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ollama-url", default=OLLAMA_URL)
    parser.add_argument("--model", default=vision_model(),
                        help="Ollama model that reads images (default: VISION_MODEL, else OLLAMA_MODEL)")
    parser.add_argument("--timeout", type=int, default=180, help="seconds per model call (default 180)")
    parser.add_argument("--no-cache", action="store_true",
                        help="ask the model again even for areas it already answered with the same images and prompt")
    parser.add_argument("--reader", choices=["compare", "paired", "contrast", "tiles", "pages"], default="compare",
                        help="compare (default): isolated handwriting, paired: before and after; "
                             "contrast: areas found by tone, as for a photo that doesn't line up; tiles: every tile; pages: whole pages in one call")
    parser.add_argument("--ink", choices=["red", "pencil", "both", "hard"], default="both",
                        help="which marked copy to read (default both: the reader must not depend on ink color; "
                             "hard: the v1 marks, small and over box borders, kept for later and not in the default run)")
    parser.add_argument("--min-score", type=float, default=80,
                        help="minimum percent per ink, deducting one correct mark per extra (default 80)")
    args = parser.parse_args(argv)
    if not 0 < args.min_score <= 100:
        parser.error("--min-score must be greater than 0 and at most 100")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    if can_read_images(args.ollama_url, args.model) is False:
        print(f"SKIP: {args.model} can't read images, and this test reads handwriting from photos. "
              f"Set VISION_MODEL to an installed vision model (for example qwen2.5vl:7b) to run it.")
        return SKIPPED
    results = {}
    for ink in (["red", "pencil"] if args.ink == "both" else [args.ink]):
        print(f"== {ink} marks ==")
        results[ink] = run(args, ink)
    print("FAIL" if any(results.values()) else "PASS", "Gaston handwriting",
          ", ".join(f"{ink}: {'fail' if bad else 'pass'}" for ink, bad in results.items()))
    return 1 if any(results.values()) else 0


def run(args, ink):
    """Score one marked copy; True when something failed."""
    key = answer_key()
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
    credited = max(0, found - len(score.get("extra", [])))
    percent = 100 * credited / len(key)
    print(f"Score: {percent:.2f}% (minimum {args.min_score:g}%, one mark deducted per extra)")
    print(f"Marks read by {source}: {found} of {len(key)} read correctly, {len(score.get('extra', []))} extra.")
    for mark in score.get("missed", []):
        print(f"  MISSED  page {mark['page']}, {mark['location']}: {mark['new'] or mark['old']}")
    for pair in score.get("misread", []):
        print(f"  MISREAD page {pair['expected']['page']}, {pair['expected']['location']}: "
              f"expected {pair['expected']['new']!r}, read {pair['read'].get('new')!r}")
    for mark in score.get("extra", []):
        print(f"  EXTRA   page {mark.get('page')}, {mark.get('location')}: {mark.get('new')!r} (not in the key)")

    report = log.with_suffix(".json")
    report.write_text(json.dumps({"ink": ink, "model": args.model, "reader": args.reader,
                                  "marks": marks, "score": score, "percent": percent,
                                  "min_score": args.min_score, "passed": percent >= args.min_score}, indent=2) + "\n", encoding="utf-8")
    print(f"Reading for review: {report}")
    return percent < args.min_score


if __name__ == "__main__":
    sys.exit(main())
