"""Exercise scoring and isolation with synthetic responses, never a model."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
import sys
import unittest
from unittest.mock import patch

import run_question_generation
from run_unit import guard


class LiveRunnerTests(unittest.TestCase):
    def setUp(self):
        self.turns = json.loads((run_question_generation.FIXTURES / "creation.json").read_text(encoding="utf-8"))
        questions = ["Using 2024. Which subclass?", "Which weapon?", "How should we set scores?",
                     "Would you prefer point buy?"]
        self.answers = [dict(turn["expected"], reply=question)
                        for turn, question in zip(self.turns, questions, strict=True)]
        self.requests = []

    def simulate(self, *args):
        def fake(url, body, timeout):
            self.requests.append(body)
            answer = self.answers[len(self.requests) - 1]
            return {"done": True, "message": {"content": json.dumps(answer)}}

        output = StringIO()
        with patch.object(sys, "argv", ["run_question_generation.py", "--creation", *args]), \
                patch.object(run_question_generation.probe, "ask_ollama", side_effect=fake), \
                redirect_stdout(output), redirect_stderr(output):
            status = run_question_generation.main()
        return status, output.getvalue()

    def test_real_history_and_no_expected_data_in_prompts(self):
        status, output = self.simulate("--model", "test-model", "--num-ctx", "8192")
        self.assertEqual(status, 0, output)
        self.assertEqual(len(self.requests), 4)
        for index, request in enumerate(self.requests):
            self.assertEqual(request["model"], "test-model")
            self.assertEqual(request["options"]["num_ctx"], 8192)
            messages = request["messages"]
            self.assertEqual(len(messages), 2 + 2 * index)
            self.assertEqual(messages[-1], {"role": "user", "content": self.turns[index]["player"]})
            self.assertNotIn('"expected"', json.dumps(messages))
            if index:
                self.assertEqual(messages[:-2], self.requests[index - 1]["messages"])
                self.assertEqual(messages[-2], {"role": "assistant", "content": json.dumps(self.answers[index - 1])})

    def test_failed_turn_cannot_be_repaired_by_injecting_answer_key(self):
        self.answers[0]["weapon"] = "Longbow"
        self.answers[1]["level"] = 5
        self.answers[2]["next_question"] = "name"
        self.answers[3]["weapon"] = "Shortsword"
        status, output = self.simulate()
        self.assertEqual(status, 1)
        for message in ["Turn 1: weapon", "Turn 2: level", "Turn 3: next_question", "Turn 4: weapon"]:
            self.assertIn(message, output)
        self.assertEqual(json.loads(self.requests[1]["messages"][2]["content"])["weapon"], "Longbow")

    def test_reply_wording_and_presence_do_not_affect_scoring(self):
        del self.answers[0]["reply"]
        self.answers[1]["reply"] = "Stage 2. Ready."
        self.answers[2]["reply"] = "Standard array: 1, 2, 3, 4, 5, 6"
        self.answers[3]["standard_array"] = [12, 15, 13, 8, 14, 10]
        status, output = self.simulate()
        self.assertEqual(status, 0, output)

    def test_correct_prose_cannot_mask_missing_or_incorrect_json(self):
        self.answers[0]["edition"] = "2024"
        del self.answers[1]["next_question"]
        self.answers[2]["standard_array"] = [15, 14, 13, 13, 12, 10]
        self.answers[3]["standard_array"] = [15, 14, 13, 12, 10, "8"]
        status, output = self.simulate()
        self.assertEqual(status, 1)
        for message in ("Turn 1: edition", "Turn 2: next_question: missing",
                        "Turn 3: standard_array", "Turn 4: standard_array"):
            self.assertIn(message, output)

    def test_no_response_is_a_failure(self):
        with patch.object(run_question_generation, "run_case"):
            status, output = self.simulate()
        self.assertEqual(status, 1)
        self.assertIn("No live model response", output)

    def test_unreachable_ollama_blocks_live_suite(self):
        with patch.object(run_question_generation.probe, "ask_ollama", side_effect=ConnectionRefusedError()), \
                patch.object(sys, "argv", ["run_question_generation.py"]), redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            self.assertEqual(run_question_generation.main(), 2)

    def test_unit_guard_blocks_network_and_model_launches(self):
        for event, args in [("socket.connect", ()), ("subprocess.Popen", ("/usr/local/bin/ollama",)),
                            ("os.exec", ("llama-cli",))]:
            with self.assertRaises(RuntimeError):
                guard(event, args)
