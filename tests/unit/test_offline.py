import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import fixture_population as exports
import skill_probe


class OfflineTests(unittest.TestCase):
    def test_missing_summary_cannot_silently_pass_or_call_model(self):
        with patch.object(exports, "summary_sources", return_value={"backstory": "Story"}), \
                patch.object(exports, "run_ollama") as model:
            with self.assertRaisesRegex(ValueError, "backstory"):
                exports.run_fixture(SimpleNamespace(live_summary=False), exports.FIXTURES / "fighting-fred.md",
                                    Path("."), None)
            model.assert_not_called()

    def test_probe_includes_whole_skill_and_checks_both_codes(self):
        markers = ("abc123", "def456")
        skill = "guide\n" * 5000
        body = skill_probe.payload(skill, markers, "test", 16384)
        self.assertIn(skill, body["messages"][0]["content"])
        self.assertNotIn(markers[0], body["messages"][1]["content"])
        values = {"start": markers[0], "end": markers[1], "edition": 2024,
                  "class": "Ranger", "level": 5, "follow_up": True, "reply": "Ready."}
        content = json.dumps(values)
        response = {"done": True, "message": {"content": content}}
        self.assertEqual(json.loads(skill_probe.check(response, markers)), values)
        wrong_edition = dict(values, edition=2014, reply="Using 2024. What kind of ranger?")
        with self.assertRaisesRegex(ValueError, "edition"):
            skill_probe.check({"done": True, "message": {"content": json.dumps(wrong_edition)}}, markers)
        for wrong in [("missing", markers[1]), (markers[0], "missing")]:
            with self.assertRaises(ValueError):
                skill_probe.check(response, wrong)
        with self.assertRaises(ValueError):
            skill_probe.check(dict(response, done_reason="length"), markers)

    def test_chat_loads_complete_instructions_and_question_template_offline(self):
        root = exports.ROOT / ".agents/skills/create-dnd-character-sheets"
        command = skill_probe.chat_command("test.gguf", 16384, True, root)
        self.assertIn("--offline", command)
        self.assertIn("--conversation", command)
        self.assertIn("--no-context-shift", command)
        prompt = command[command.index("--system-prompt") + 1]
        for name in ("SKILL.md", "assets/templates/question_template.md"):
            self.assertIn((root / name).read_text(encoding="utf-8"), prompt)

    def test_llama_completion_status_is_separate_from_json(self):
        body = skill_probe.payload("skill", ("a", "b"), "qwen", 16384)
        output = '{"start":"a","end":"b","edition":2024,"class":"Ranger","level":5,"follow_up":true} [end of text]\n'
        with patch.object(skill_probe.subprocess, "run", return_value=SimpleNamespace(stdout=output)):
            response = skill_probe.qwen_completion("local.gguf", body, 5)
        self.assertEqual(json.loads(skill_probe.check(response, ("a", "b")))["level"], 5)

    def test_saint_nicolas_expected_answers_are_only_used_for_scoring(self):
        case = json.loads((exports.ROOT / "tests/fixtures/saint-nicolas.json").read_text(encoding="utf-8"))
        inputs = dict(case, expected={"secret": "must never be sent"})
        request = skill_probe.inference_payload("full skill", inputs, "qwen", 16384)
        self.assertNotIn("must never be sent", json.dumps(request))
        self.assertNotIn("exhaust", json.dumps(request).casefold())
        self.assertNotIn("exhaustion", case["expected"])
        self.assertEqual(request["messages"][1:], case["messages"])
        self.assertIn("full skill", request["messages"][0]["content"])
        self.assertEqual(request, skill_probe.inference_payload("full skill", case, "qwen", 16384))

    @patch("builtins.print")
    def test_saint_nicolas_fails_stale_level_guesses_and_missing_answers(self, _print):
        case = json.loads((exports.ROOT / "tests/fixtures/saint-nicolas.json").read_text(encoding="utf-8"))

        def score(values):
            response = {"done": True, "message": {"content": json.dumps(values)}}
            return skill_probe.check_inference(response, case)

        correct = dict(case["expected"], reply="Ready.")
        self.assertIn("PASS", score(correct))
        for field, error in [("level", 5), ("weapon", "Quarterstaff"), ("armor_class", 18),
                             ("export_now", 0), ("focus_remaining", 5), ("follow_up", False)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                score(dict(correct, **{field: error}))
        del correct["weapon"]
        with self.assertRaisesRegex(ValueError, "weapon"):
            score(correct)
