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
            guide = (run_question_generation.SKILL / "references/sheet-export.md").read_bytes()
            self.assertEqual(messages[0]["content"].encode().count(guide), 1)
            self.assertEqual(len(messages), 2 + 2 * index)
            self.assertEqual(messages[-1], {"role": "user", "content": self.turns[index]["player"]})
            self.assertNotIn('"expected"', json.dumps(messages))
            if index:
                self.assertEqual(messages[:-2], self.requests[index - 1]["messages"])
                self.assertEqual(messages[-2], {"role": "assistant", "content": json.dumps(self.answers[index - 1])})

    def test_failed_turn_cannot_be_repaired_by_injecting_answer_key(self):
        self.answers[0]["weapon"] = "Longbow"
        self.answers[1]["level"] = 5
        self.answers[2]["reply"] = "Stage 2: What name?"
        self.answers[3]["weapon"] = "Shortsword"
        status, output = self.simulate()
        self.assertEqual(status, 1)
        for message in ["Turn 1: weapon", "Turn 2: level", "Turn 3: Missing question",
                        "internal stage number", "Turn 4: weapon"]:
            self.assertIn(message, output)
        self.assertEqual(json.loads(self.requests[1]["messages"][2]["content"])["weapon"], "Longbow")

    def test_follow_up_can_refer_to_previous_weapon_options(self):
        self.answers[1]["reply"] = ("You're considering a longbow or a shortsword. "
                                    "Which one do you prefer for Rowan?")
        self.assertEqual(self.simulate()[0], 0)
        self.requests.clear()
        for reply in ("You're considering a longbow or a shortsword. What's your name?",
                      "The longbow is an option. Soldier or Guide. Which one do you prefer?"):
            self.answers[1]["reply"] = reply
            self.assertIn("Turn 2: Missing question", self.simulate()[1])
            self.requests.clear()

    def test_incorrect_array_and_unstated_edition_fail_even_with_correct_state(self):
        self.answers[0]["reply"] = "Which subclass do you prefer?"
        self.answers[2]["reply"] = "How do you want to generate scores? **Standard Array**: 15, 14, 13, 13, 12, 10"
        self.answers[3]["reply"] = "How about this? Standard Array: 12, 15, 13, 8, 14, 10. How should we set scores?"
        status, output = self.simulate()
        self.assertEqual(status, 1)
        self.assertIn("Turn 1: Missing 2024", output)
        self.assertIn("Turn 3: Incorrect standard array", output)
        self.assertNotIn("Turn 4: Incorrect", output)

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
