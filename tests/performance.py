"""Measure PDF exports, character updates or live model calls, with optional regression limits."""
import argparse
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

import skill_probe
import character_updates
import codex_updates
import fixture_population as pdf
import run_question_generation as questions
from local_ollama import DEFAULT_MODEL, OLLAMA_URL, ask_ollama, chat_body, ollama_endpoint

DEFAULT_PDFS = ("fighting-fred", "saint-nicolas", "barbra-bard", "wired-wizard")
REPORTS = pdf.ROOT / "output/test/performance"


def measure_pdf(slug, args, samples):
    with TemporaryDirectory() as folder:
        work = Path(folder)
        start = perf_counter()
        pdf.run_fixture(args, pdf.FIXTURES / f"{slug}.md", work, None, output=work)
        samples.append({"seconds": perf_counter() - start})


def measure_questions(name, args, samples, checkpoint):
    skill = (questions.SKILL / "SKILL.md").read_text(encoding="utf-8")

    def ask(messages):
        body = chat_body(messages, args.model, args.num_ctx)
        turn = {"status": "pending", "prompt_bytes": sum(len(m["content"].encode()) for m in messages)}
        samples.append(turn)
        print(f"Turn {len(samples)} started ({turn['prompt_bytes']} message bytes)", flush=True)
        start = perf_counter()
        try:
            if args.qwen:
                response = skill_probe.qwen_completion(args.weights, body, args.timeout, measure=True)
            else:
                response = ask_ollama(args.ollama_url, body, args.timeout)
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"Qwen exceeded {args.timeout}s on turn {len(samples)}") from None
        except subprocess.CalledProcessError as error:
            raise RuntimeError(f"llama-completion exited with {error.returncode}") from None
        finally:
            turn["seconds"] = perf_counter() - start
        for phase in ("load", "prompt_eval", "eval", "total"):
            duration = response.get(phase + "_duration")
            if isinstance(duration, int):
                turn[phase + "_seconds"] = duration / 1e9
        for phase in ("prompt_eval", "eval"):
            if phase + "_count" in response:
                turn[phase + "_tokens"] = response[phase + "_count"]
        print(f"Turn {len(samples)} took {turn['seconds']:.3f}s", flush=True)
        return response

    def score(errors):
        turn = samples[-1]
        turn["status"] = "failed" if errors else "passed"
        if errors:
            turn["error"] = "\n".join(errors)
        print(f"Turn {len(samples)} {turn['status']}", flush=True)
        checkpoint()

    try:
        questions.run_case(name, skill, ask, score)
        if not samples:
            raise ValueError("No live responses")
        if samples[-1]["status"] == "pending":
            score([])
    except (ValueError, KeyError, TypeError, RuntimeError, OSError) as error:
        if samples and samples[-1]["status"] == "pending":
            score([str(error)])
        raise


def schedule(counts, rotate):
    if rotate:
        names = list(counts)
        for index in range(max(counts.values())):
            offset = index % len(names)
            for name in names[offset:] + names[:offset]:
                if index < counts[name]:
                    yield name, index
    else:
        for name, count in counts.items():
            for index in range(count):
                yield name, index


def summarize(case, name, local):
    totals = [sum(sample["seconds"] for sample in run) for run in case["runs"]]
    case.update(status="passed", median_seconds=median(totals), min_seconds=min(totals),
                worst_seconds=max(totals), samples=len(totals))
    scale, unit = (1000, "ms") if local else (1, "s")
    print(f"{name}: median {median(totals)*scale:.4f}{unit}, "
          f"worst {max(totals)*scale:.4f}{unit} ({len(totals)} samples)", flush=True)


def save(report, destination):
    temp = destination.with_suffix(".tmp")
    temp.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    temp.replace(destination)


def run_suite(report, args, destination):
    cases = report["cases"]
    with TemporaryDirectory() as tmp:
        local = character_updates.local_cases(Path(tmp)) if args.updates else {}
        names = local or args.codex or args.qwen or args.questions or args.fixture or DEFAULT_PDFS
        counts = {name: report["repeat"] or local[name][0] for name in names}
        for name in counts:
            cases[name] = {"runs": [], "status": "pending"}
        for name, index in schedule(counts, rotate=bool(args.codex)):
            case = cases[name]
            if case["status"] == "failed":
                continue
            samples = []
            case["runs"].append(samples)
            if not local:
                print(f"{name} ({index+1}/{counts[name]})", flush=True)
            try:
                if local:
                    samples.append(character_updates.measure(*local[name][1:]))
                elif args.codex:
                    folder = destination.with_suffix("") / f"{index+1}-{name}"
                    folder.mkdir(parents=True)
                    sample = codex_updates.live_run(folder, name, args.timeout)
                    samples.append(sample)
                    if not sample["success"]:
                        raise ValueError(f"Incomplete or incorrect Codex result. See {folder}")
                elif args.questions or args.qwen:
                    measure_questions(name, args, samples, lambda: save(report, destination))
                else:
                    measure_pdf(name, args, samples)
            except (OSError, RuntimeError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
                case.update(status="failed", error=str(error))
                print(f"FAIL {name}: {error}", file=sys.stderr)
                if args.codex:
                    return
                continue
            if index + 1 == counts[name]:
                summarize(case, name, args.updates)
            if args.codex or args.qwen or args.questions:
                save(report, destination)


def compare(report, baseline, limit):
    if report["settings"]["suite"] == "updates" and "local" in baseline:
        # Reports saved before character-update timing moved into this runner.
        baseline = {"settings": {"suite": "updates"}, "cases": {
            name: {"status": "passed", "median_seconds": result["median_ms"] / 1000}
            for name, result in baseline["local"].items()}}

    if report["settings"] != baseline["settings"]:
        raise ValueError("Baseline must use the same suite, model and context")
    for name, case in report["cases"].items():
        previous = baseline["cases"][name]
        if previous["status"] != "passed" or previous["median_seconds"] <= 0:
            raise ValueError(f"Missing valid baseline for {name}")
        if case["status"] != "passed":
            continue
        change = (case["median_seconds"] / previous["median_seconds"] - 1) * 100
        case["change_percent"] = change
        print(f"{name}: {change:+.1f}% vs baseline")
        if limit is not None and change > limit:
            case["status"] = "regression"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--fixture", action="append", choices=sorted(p.stem for p in pdf.FIXTURES.glob("*.md")))
    group.add_argument("--questions", action="append", choices=questions.CASES)
    group.add_argument("--qwen", action="append", choices=(*questions.CASES, "all"), nargs="?", const="all",
                       help="Benchmark local Qwen on CPU without a server. Omit the case to run all three.")
    parser.add_argument("--qwen-gguf", type=Path, help="Local weights for --qwen (default: installed Qwen 2.5 7B)")
    group.add_argument("--updates", action="store_true", help="Benchmark local JSON, calculations and CLI updates")
    group.add_argument("--codex", action="append", choices=(*codex_updates.CASES, "all"), nargs="?", const="all",
                       help="Run paid or quota-consuming Codex queries. Omit the case to run all four.")
    parser.add_argument("--repeat", "--repeats", type=int,
                        help="Override defaults of 3 PDF, 1 live, or 200 local and 30 CLI samples")
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--max-regression-percent", type=float)
    parser.add_argument("--model", default=os.getenv("OLLAMA_MODEL", DEFAULT_MODEL))
    parser.add_argument("--num-ctx", type=int, default=16384)
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--ollama-url", default=os.getenv("OLLAMA_URL", OLLAMA_URL))
    args = parser.parse_args()
    limit = args.max_regression_percent
    if limit is not None and (not args.baseline or not math.isfinite(limit) or limit < 0):
        parser.error("Supply --baseline and a nonnegative percentage")
    if (args.repeat is not None and args.repeat < 1) or args.timeout < 1 or args.num_ctx < 1:
        parser.error("Repeat, context and timeout must be positive")
    if args.qwen_gguf and not args.qwen:
        parser.error("--qwen-gguf requires --qwen")
    settings = {"suite": "pdf"}
    if args.updates:
        settings = {"suite": "updates"}
    elif args.codex:
        if "all" in args.codex:
            args.codex = codex_updates.CASES
        settings = {"suite": "codex"}
    elif args.qwen:
        if "all" in args.qwen:
            args.qwen = questions.CASES
        try:
            args.weights = args.qwen_gguf.expanduser() if args.qwen_gguf else skill_probe.installed_qwen()
            if not args.weights.is_file():
                parser.error(f"Missing Qwen weights: {args.weights}")
        except (OSError, KeyError, TypeError, ValueError) as error:
            parser.error(f"Cannot locate local Qwen: {error}. Supply --qwen-gguf PATH.")
        args.model = args.weights.name if args.qwen_gguf else DEFAULT_MODEL
        settings = {"suite": "qwen", "model": args.model, "context": args.num_ctx,
                    "weights": args.weights.name, "backend": "llama.cpp CPU"}
    elif args.questions:
        try:
            ollama_endpoint(args.ollama_url)
        except ValueError as error:
            parser.error(str(error))
        settings = {"suite": "questions", "model": args.model, "context": args.num_ctx}
    now = datetime.now(timezone.utc)
    repeats = args.repeat
    if repeats is None and not args.updates:
        repeats = 1 if args.questions or args.qwen or args.codex else 3
    report = {"started": now.isoformat(), "settings": settings, "repeat": repeats,
              "platform": platform.platform(), "python": platform.python_version(), "cases": {}}
    REPORTS.mkdir(parents=True, exist_ok=True)
    destination = REPORTS / f"{settings['suite']}-{now:%Y%m%dT%H%M%S%fZ}.json"
    try:
        revision = subprocess.run(["git", "rev-parse", "HEAD"], cwd=pdf.ROOT, capture_output=True, text=True)
        report["revision"] = revision.stdout.strip() if revision.returncode == 0 else None
    except OSError:
        report["revision"] = None
    if args.qwen or args.questions:
        print(f"Live results: {destination}", flush=True)
    run_suite(report, args, destination)
    save(report, destination)
    if args.baseline:
        try:
            compare(report, json.loads(args.baseline.read_text()), limit)
        except (OSError, KeyError, ValueError, TypeError) as error:
            parser.error(f"Cannot compare baseline: {error}")
        save(report, destination)
    print(destination)
    return int(any(case["status"] != "passed" for case in report["cases"].values()))


if __name__ == "__main__":
    raise SystemExit(main())
