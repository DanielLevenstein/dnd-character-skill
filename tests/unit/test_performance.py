"""Check benchmark reporting without a model or wall-clock thresholds."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import performance


class PerformanceTests(unittest.TestCase):
    def run_report(self, *flags):
        with TemporaryDirectory() as tmp, patch.object(performance, "REPORTS", Path(tmp)), \
                patch.object(sys, "argv", ["performance.py", *flags]), \
                redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            status = performance.main()
            report, = Path(tmp).glob("*.json")
            return status, json.loads(report.read_text())

    def test_pdf_median_and_regression(self):
        with patch.object(performance.pdf, "run_fixture"), \
                patch.object(performance, "perf_counter", side_effect=[0, 2, 2, 7, 7, 8]):
            status, report = self.run_report("--fixture", "saint-nicolas")
        self.assertEqual(status, 0)
        case = report["cases"]["saint-nicolas"]
        self.assertEqual((case["median_seconds"], case["worst_seconds"]), (2, 5))
        baseline = {"settings": {"suite": "pdf"}, "cases": {
            "saint-nicolas": {"status": "passed", "median_seconds": 1}}}
        with redirect_stdout(StringIO()):
            performance.compare(report, baseline, 20)
        self.assertEqual(case["status"], "regression")
        self.assertEqual(case["change_percent"], 100)
        baseline["settings"]["suite"] = "questions"
        with self.assertRaises(ValueError):
            performance.compare(report, baseline, 20)

    def test_blocked_model_has_no_latency_baseline(self):
        with patch.object(performance, "ask_ollama", side_effect=ConnectionRefusedError("offline")):
            status, report = self.run_report("--questions", "creation")
        self.assertNotEqual(status, 0)
        case = report["cases"]["creation"]
        self.assertEqual(case["status"], "failed")
        self.assertNotIn("median_seconds", case)

    def test_incorrect_response_keeps_diagnostic_timings_and_fails(self):
        response = {"done": True, "message": {"content": "{}"}, "prompt_eval_count": 5000,
                    "prompt_eval_duration": 1500000000, "eval_count": 2}
        with patch.object(performance, "ask_ollama", return_value=response):
            status, report = self.run_report("--questions", "saint-nicolas")
        self.assertEqual(status, 1)
        case = report["cases"]["saint-nicolas"]
        self.assertIn("focus_remaining", case["error"])
        turn = case["runs"][0][0]
        self.assertEqual(turn["prompt_eval_seconds"], 1.5)
        self.assertEqual(turn["prompt_eval_tokens"], 5000)
        self.assertEqual(turn["eval_tokens"], 2)

    def test_eight_update_benchmarks_preserve_inputs_and_accept_old_report(self):
        updates = performance.character_updates
        original = {path: path.read_bytes() for path in (updates.BARBRA, updates.BLANK)}
        with TemporaryDirectory() as tmp:
            counts = {name: operation[0] for name, operation in updates.local_cases(Path(tmp)).items()}
        self.assertEqual(list(counts.values()), [200] * 5 + [30] * 3)
        status, report = self.run_report("--updates", "--repeat", "1")
        self.assertEqual(status, 0)
        self.assertEqual(set(report["cases"]), set(counts))
        for path, contents in original.items():
            self.assertEqual(path.read_bytes(), contents)
        old = {"local": {name: {"median_ms": result["median_seconds"] * 1000}
                         for name, result in report["cases"].items()}}
        with redirect_stdout(StringIO()):
            performance.compare(report, old, 1)
        for result in report["cases"].values():
            self.assertEqual(result["samples"], 1)
            self.assertAlmostEqual(result["change_percent"], 0)

    def test_wrong_update_rejected(self):
        with self.assertRaisesRegex(ValueError, "expected data"):
            performance.character_updates.measure(lambda: {"level": 1}, {"level": 2})

    def test_codex_rotation_and_stop_on_failed_case(self):
        with patch.object(performance.codex_updates, "live_run", return_value={"seconds": 2, "success": True}) as run:
            status, report = self.run_report("--codex", "--repeat", "2")
        self.assertEqual(status, 0)
        order = list(performance.codex_updates.CASES)
        self.assertEqual([call.args[1] for call in run.call_args_list], order + order[1:] + order[:1])
        with patch.object(performance.codex_updates, "live_run", return_value={"seconds": 1, "success": False}) as run:
            status, report = self.run_report("--codex")
        self.assertEqual(status, 1)
        run.assert_called_once()
        self.assertNotIn("median_seconds", report["cases"]["fresh"])

    def test_codex_event_stream_and_isolated_correction(self):
        from types import SimpleNamespace
        updates = performance.character_updates

        def simulate(command, *, cwd, **kwargs):
            self.assertIn("--ephemeral", command)
            companion = cwd / "output/character_notes/.json/Barbra Bard Character Notes.json"
            data = updates.calculator.calculate(updates.corrected(json.loads(companion.read_text())))
            companion.write_text(json.dumps(data))
            item = {"type": "file_change", "id": "1"}
            events = [{"type": "item.started", "item": item}, {"type": "item.completed", "item": item},
                      {"type": "turn.completed", "usage": {"input_tokens": 23}}]
            return SimpleNamespace(stdout=StringIO("".join(json.dumps(event) + "\n" for event in events)),
                                   wait=lambda timeout: 0, returncode=0)

        with TemporaryDirectory() as tmp, patch.object(performance.codex_updates.subprocess, "Popen", simulate):
            result = performance.codex_updates.live_run(Path(tmp), "json_only", 5)
            self.assertEqual(len((Path(tmp) / "events.jsonl").read_text().splitlines()), 3)
        self.assertTrue(result["success"])
        self.assertEqual(result["usage"]["input_tokens"], 23)
        self.assertEqual(result["tool_count"], 1)
