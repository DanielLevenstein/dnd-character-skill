import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import performance_report as report


class PerformanceReportTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.output = self.folder / "report.html"

    def write(self, filename, day, cases, **settings):
        path = self.folder / filename
        path.write_text(json.dumps({"started": f"2026-12-{day:02d}T12:00:00Z",
                                    "settings": settings, "cases": cases}))

    def test_preserves_all_runs_in_time_order_by_settings(self):
        case = {"creation": {"status": "passed",
                             "runs": [[{"seconds": 2}, {"seconds": 4}], [{"seconds": 8}]]}}
        for index, model in enumerate(["small", "large", "small"]):
            self.write(f"{3-index}.json", index+1, case, suite="questions", model=model, context=8192)
        self.write("different-context.json", 4, case, suite="questions", model="small", context=16384)
        data = report.generate(self.folder, self.output)
        self.assertEqual(len(data["groups"]), 3)
        runs = data["groups"][1]["runs"]
        self.assertEqual([r["file"] for r in runs], ["3.json", "1.json"])
        self.assertEqual(runs[0]["cases"]["creation"]["median"], 7)
        self.assertEqual(data, report.generate(self.folder, self.output))

    def test_no_made_up_times_and_safe_html(self):
        self.write("run.json", 1, {"failed": {"status": "failed", "error": "</script><script>bad()",
                                              "runs": [[{"seconds": 1}]]},
                                   "pending": {"status": "pending"},
                                   "bad": {"status": "passed", "median_seconds": -1},
                                   "regression": {"status": "regression", "median_seconds": 2}}, suite="pdf")
        (self.folder / "partial.json").write_text("{")
        data = report.generate(self.folder, self.output)
        cases = data["groups"][0]["runs"][0]["cases"]
        self.assertEqual(len(data["warnings"]), 2)
        for key in ("failed", "pending", "bad"):
            self.assertNotIn("median", cases[key])
        self.assertEqual(cases["regression"]["median"], 2)
        self.assertNotIn("</script><script>", self.output.read_text())

    def test_legacy_and_empty_reports(self):
        self.assertEqual(report.generate(self.folder, self.output)["groups"], [])
        path = self.folder / "old.json"
        path.write_text('{"local":{"edit":{"median_ms":5}}}')
        group, = report.generate(self.folder, self.output)["groups"]
        self.assertEqual(group["runs"][0]["cases"]["edit"]["median"], .005)
        with self.assertRaises(ValueError):
            report.generate(self.folder, path)

    def test_preserve_turn_diagnostics_for_failed_qwen_runs(self):
        step = {"seconds": 4, "prompt_eval_seconds": 2, "prompt_eval_tokens": 200,
                "eval_seconds": 1, "eval_tokens": 12, "status": "failed", "error": "edition"}
        case = {"probe": {"status": "failed", "runs": [[step]]}}
        self.write("failed.json", 1, case, suite="qwen", model="test", context=8192)
        data = report.generate(self.folder, self.output)
        summary = data["groups"][0]["runs"][0]["cases"]["probe"]
        self.assertNotIn("median", summary)
        self.assertEqual(summary["turns"], [dict(step, trial=1, number=1)])
