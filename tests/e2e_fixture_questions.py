"""Generate and check Stage 5 questions for the v0 fixture characters."""

import argparse
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from urllib.request import ProxyHandler, Request, build_opener

import e2e_fixture_v1 as fixtures_v1
from e2e_fixture_v1 import DEFAULT_MODEL, OLLAMA_URL, ollama_endpoint
from field_questions import default_questions, model_prompt, question_targets, save_questions
from fill_base_sheet import base_for, field_template, fill, load_notes

FIXTURES = fixtures_v1.ROOT / "tests/fixtures/character_notes/v0"


def run(args, fixture, *, question_path=None):
    data, note = load_notes(fixture, legacy=True)  # v0 notes are historical and predate the template.
    root = fixtures_v1.ROOT / "output/draft/test"
    folder = root / "character_notes/v0"
    stem = fixtures_v1.safe_stem(f'{data["name"]}-Character-Sheet---{data["layout"]}')
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as temp:
        sheet = args.sheet
        if sheet is None:
            candidates = (root / "character_sheets/v0").glob(f"{stem}_*.pdf")
            sheet = max((p for p in candidates if p.stem.split("_")[-1].isdigit()),
                        key=lambda p: int(p.stem.split("_")[-1]), default=None)
        fields_path = args.fields or (sheet.parent / ".fields" / (sheet.stem + ".json") if sheet else None)
        if args.fields or (fields_path and fields_path.is_file()):
            fields = json.loads(fields_path.read_text(encoding="utf-8"))
            if fields["layout"] != data["layout"]:
                raise ValueError("Field JSON layout differs from the fixture.")
        else:
            fields = field_template(data, note)
        if sheet is None:
            sheet = Path(temp) / f'{fixture.stem}-base-preview.pdf'
            fill(base_for(data), {k: v for k, v in fields["fields"].items() if v is not None},
                 sheet, casting=bool(data.get("casting")))
            print(f"{fixture.stem}: using a seed-based base preview.", flush=True)
        targets, repairs = question_targets(sheet, fields, data.get("declined_pdf_fields", {}).get(data["layout"], {}))
        from file_safety import next_version
        path = question_path or next_version(folder / f'{data["name"]} Stage 5 Field Questions.md')
        questions = default_questions(targets)
        save_questions(path, targets, questions, repairs, sheet)
        print(f"{len(targets)} questions, {len(repairs)} repairs: {path}", flush=True)
        if args.live and targets:
            context = re.sub(r"^```json.*?^```|^## Spellcasting\s*\n.*?(?=^## |\Z)", "", note, flags=re.S | re.M)
            prompt = model_prompt(targets, context)
            print(f"Testing {args.model} on {len(targets)} fields...", flush=True)
            request = Request(ollama_endpoint(args.ollama_url), headers={"Content-Type": "application/json"},
                              data=json.dumps({"model": args.model, "stream": False, "format": "json",
                                               "options": {"temperature": 0},
                                               "messages": [{"role": "user", "content": prompt}]}).encode())
            with build_opener(ProxyHandler({})).open(request, timeout=args.timeout) as response:
                questions = json.loads(json.load(response)["message"]["content"])
            save_questions(path.with_suffix(".model.md"), targets, questions, repairs, sheet)
        return questions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    fixtures = {p.stem: p for p in FIXTURES.glob("*.md") if p.name != "README.md"}
    parser.add_argument("--fixture", choices=fixtures, action="append")
    parser.add_argument("--sheet", type=Path, help="Review this exported PDF, including appendix pages")
    parser.add_argument("--fields", type=Path, help="Use the matching saved field JSON")
    parser.add_argument("--live", action="store_true", help="Also test the local model's question wording and coverage")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--ollama-url", default=OLLAMA_URL)
    parser.add_argument("--timeout", type=int, default=90)
    args = parser.parse_args()
    if (args.sheet or args.fields) and len(args.fixture or []) != 1:
        parser.error("Select one fixture when supplying an export or its field JSON.")
    failed = 0
    for slug in args.fixture or fixtures:
        try:
            run(args, fixtures[slug])
        except (ValueError, OSError, KeyError, TypeError) as error:
            print(f"FAIL {slug}: {error}", file=sys.stderr, flush=True)
            failed += 1
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
