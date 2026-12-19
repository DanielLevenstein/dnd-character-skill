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

    def test_qwen_cpu_timings_and_creation_scores(self):
        from types import SimpleNamespace
        probe = performance.skill_probe
        log = ("0.12 I common_perf_print: prompt eval time =  1524.50 ms /  713 tokens (2 ms per token)\n"
               "0.12 I common_perf_print:        eval time =   321.25 ms /    42 runs (7 ms per token)\n"
               "0.12 I common_perf_print:       total time =  1849.75 ms /  755 tokens\n")
        self.assertEqual(probe.qwen_timings("unknown log format"), {})
        turns = json.loads((performance.questions.FIXTURES / "creation.json").read_text())
        turns[0]["expected"]["weapon"] = "Longbow"
        replies = [SimpleNamespace(stdout=json.dumps(turn["expected"]), stderr=log) for turn in turns]
        with (patch.object(probe, "installed_qwen", return_value=Path(__file__)),
              patch.object(probe.subprocess, "run", side_effect=[SimpleNamespace(returncode=1), *replies]) as call,
              patch.object(performance, "ask_ollama") as server):
            status, report = self.run_report("--qwen", "creation")
        server.assert_not_called()
        self.assertEqual(status, 1)
        self.assertEqual(report["settings"]["suite"], "qwen")
        self.assertEqual(call.call_args.args[0][0], "llama-completion")
        case = report["cases"]["creation"]
        self.assertNotIn("median_seconds", case)
        trial, = case["runs"]
        self.assertEqual([t["status"] for t in trial], ["failed", "passed", "passed", "passed"])
        self.assertIn("weapon", trial[0]["error"])
        self.assertNotIn("error", trial[-1])
        for turn in trial:
            self.assertEqual(turn["prompt_eval_tokens"], 713)
            self.assertEqual(turn["prompt_eval_seconds"], 1.5245)
            self.assertEqual(turn["eval_tokens"], 42)
            self.assertEqual(turn["eval_seconds"], .32125)
            self.assertGreater(turn["prompt_bytes"], 0)

    def test_custom_qwen_and_timeout(self):
        from subprocess import TimeoutExpired
        with patch.object(performance.skill_probe, "qwen_completion",
                          side_effect=TimeoutExpired(["private prompt"], 1)):
            status, report = self.run_report("--qwen", "probe", "--qwen-gguf", __file__, "--timeout", "1")
        self.assertEqual(status, 1)
        case = report["cases"]["probe"]
        self.assertIn("exceeded", case["error"])
        self.assertNotIn("private prompt", json.dumps(report))
        self.assertEqual(case["runs"][0][0]["status"], "failed")

    def test_passing_qwen_can_be_compared_only_with_matching_settings(self):
        expected = json.loads((performance.questions.FIXTURES / "saint-nicolas.json").read_text())["expected"]
        response = {"done": True, "message": {"content": json.dumps(expected)}}
        with patch.object(performance.skill_probe, "qwen_completion", return_value=response):
            status, report = self.run_report("--qwen", "saint-nicolas", "--qwen-gguf", __file__, "--repeat", "2")
        self.assertEqual(status, 0)
        case = report["cases"]["saint-nicolas"]
        self.assertEqual(case["samples"], 2)
        self.assertEqual(case["runs"][0][0]["status"], "passed")
        with self.assertRaisesRegex(ValueError, "same suite"):
            performance.compare(report, {"settings": {"suite": "questions"}}, None)
