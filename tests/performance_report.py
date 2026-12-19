"""Build a standalone cross-run dashboard from saved performance results."""
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
REPORTS = HERE.parent / "output/test/performance"


def duration(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("Invalid duration")
    return value


def model_turns(case):
    turns = []
    for trial, samples in enumerate(case.get("runs", []), 1):
        for number, sample in enumerate(samples, 1):
            if not isinstance(sample, dict):
                raise ValueError("Invalid turn")
            turn = {"trial": trial, "number": number, "error": str(sample.get("error", "")),
                    "status": sample.get("status", "unscored")}
            for field in ("seconds", "prompt_eval_seconds", "eval_seconds",
                          "prompt_eval_tokens", "eval_tokens", "prompt_bytes"):
                if field in sample:
                    turn[field] = duration(sample[field])
            turns.append(turn)
    return turns


def summarize(case, *, model=False):
    if not isinstance(case, dict):
        raise ValueError("Expected a case object")
    status = case.get("status", "pending")
    if status not in ("passed", "failed", "regression", "pending"):
        raise ValueError(f"Unknown status {status}")
    result = {"status": status, "error": str(case.get("error", ""))}
    if model:
        result["turns"] = model_turns(case)
    if status in ("failed", "pending"):
        return result
    totals = [sum(duration(step["seconds"]) for step in run) for run in case.get("runs", []) if run]
    med = duration(case["median_seconds"] if "median_seconds" in case else median(totals))
    count = case.get("samples", len(totals) or None)
    if count is not None and (type(count) is not int or count < 1):
        raise ValueError("Invalid trial count")
    return dict(result, median=med, count=count,
                best=duration(case.get("min_seconds", min(totals, default=med))),
                worst=duration(case.get("worst_seconds", max(totals, default=med))))


def load_reports(folder):
    groups, warnings = {}, []
    for path in sorted(folder.glob("*.json")):
        try:
            report = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(report, dict):
                raise ValueError("Expected a report object")
            if "local" in report and "cases" not in report:
                report["settings"] = {"suite": "updates"}
                report["cases"] = {name: {"status": "passed", "median_seconds": duration(row["median_ms"]) / 1000}
                                   for name, row in report["local"].items()}
            settings, cases = report["settings"], report["cases"]
            if not isinstance(settings, dict) or not settings.get("suite") or not isinstance(cases, dict):
                raise ValueError("Missing suite or cases")
            if report.get("started"):
                start = datetime.fromisoformat(report["started"].replace("Z", "+00:00"))
                if start.tzinfo is None:
                    start = start.replace(tzinfo=timezone.utc)
            else:
                start = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc)
                warnings.append(f"{path.name} uses file modification time because started is missing.")
            run = {"file": path.name, "date": start.astimezone(timezone.utc).isoformat(timespec="milliseconds"),
                   "revision": str(report.get("revision") or "unknown"), "cases": {}}
            for name, case in cases.items():
                try:
                    run["cases"][name] = summarize(case, model=settings["suite"] in ("questions", "qwen"))
                except (TypeError, ValueError, KeyError, OverflowError) as error:
                    warnings.append(f"{path.name} / {name} — {error}")
                    run["cases"][name] = {"status": "invalid", "error": str(error)}
            key = json.dumps(settings, sort_keys=True, allow_nan=False)
            group = groups.setdefault(key, {"settings": settings, "runs": []})
            group["runs"].append(run)
        except (OSError, TypeError, ValueError, KeyError, AttributeError, OverflowError) as error:
            warnings.append(f"{path.name} — {error}")
    for group in groups.values():
        group["runs"].sort(key=lambda run: (run["date"], run["file"]))
    return {"groups": sorted(groups.values(), key=lambda g: g["runs"][-1]["date"], reverse=True),
            "warnings": warnings}


def generate(folder, destination):
    if destination.suffix.lower() != ".html":
        raise ValueError("Choose an .html output file")
    data = load_reports(folder)
    template = (HERE / "performance_report.html").read_text(encoding="utf-8")
    payload = json.dumps(data, allow_nan=False).replace("<", r"\u003c")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(template.replace("/*REPORT_DATA*/", payload), encoding="utf-8")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=REPORTS)
    parser.add_argument("--output", type=Path, help="Defaults to report.html in the input directory")
    args = parser.parse_args()
    output = args.output or args.input_dir / "report.html"
    try:
        data = generate(args.input_dir, output)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    for warning in data["warnings"]:
        print(f"Warning: {warning}")
    count = sum(len(group["runs"]) for group in data["groups"])
    print(f"{count} {'run' if count == 1 else 'runs'} · {output.resolve()}")


if __name__ == "__main__":
    main()
