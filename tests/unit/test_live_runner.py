"""Exercise scoring and isolation with synthetic responses, never a model."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
import subprocess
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
        with patch.object(sys, "argv", ["run_question_generation.py", "--ollama", "--creation", *args]), \
                patch.object(run_question_generation.probe, "ask_ollama", side_effect=fake), \
                redirect_stdout(output), redirect_stderr(output):
            status = run_question_generation.main()
        return status, output.getvalue()

    def test_default_qwen_uses_installed_weights_without_a_server(self):
        probe = run_question_generation.probe
        weights = run_question_generation.SKILL / "SKILL.md"
        replies = [{"done": True, "message": {"content": json.dumps(answer)}} for answer in self.answers]
        output = StringIO()
        with (patch.object(sys, "argv", ["runner", "--creation", "--timeout", "77"]),
              patch.object(probe, "installed_qwen", return_value=weights) as installed,
              patch.object(probe, "qwen_completion", side_effect=replies) as local,
              patch.object(probe, "ask_ollama") as server, redirect_stdout(output)):
            self.assertEqual(run_question_generation.main(), 0)
        installed.assert_called_once()
        server.assert_not_called()
        self.assertEqual(local.call_count, 4)
        for number, call in enumerate(local.call_args_list, 1):
            path, body, timeout = call.args
            self.assertEqual((path, timeout), (weights, 77))
            self.assertEqual(len(body["messages"]), 2 * number)
            self.assertIn(f"creation turn {number}:", output.getvalue())

    def test_custom_qwen_timeout_hides_the_command_and_prompt(self):
        probe = run_question_generation.probe
        weights = run_question_generation.SKILL / "SKILL.md"
        error = subprocess.TimeoutExpired(["llama-completion", "private prompt"], 1)
        output = StringIO()
        with (patch.object(sys, "argv", ["runner", "--qwen-gguf", str(weights), "--timeout", "1"]),
              patch.object(probe, "installed_qwen") as installed,
              patch.object(probe, "qwen_completion", side_effect=error),
              redirect_stdout(output), redirect_stderr(output)):
            self.assertEqual(run_question_generation.main(), 2)
        installed.assert_not_called()
        self.assertIn("exceeded 1s", output.getvalue())
        self.assertNotIn("private prompt", output.getvalue())

    def test_missing_weights_do_not_fall_back_to_ollama(self):
        probe = run_question_generation.probe
        with (patch.object(sys, "argv", ["runner"]),
              patch.object(probe, "installed_qwen", side_effect=FileNotFoundError()),
              patch.object(probe, "ask_ollama") as server, redirect_stderr(StringIO())):
            self.assertEqual(run_question_generation.main(), 2)
        server.assert_not_called()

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
            prompt = messages[0]["content"]
            self.assertEqual(prompt.count("## Stage "), 1)
            self.assertIn(f"## Stage {self.turns[index]['stage']} ", prompt)
            if index:
                self.assertEqual(messages[1:-2], self.requests[index - 1]["messages"][1:])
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
                patch.object(sys, "argv", ["run_question_generation.py", "--ollama"]), redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            self.assertEqual(run_question_generation.main(), 2)

    def test_unit_guard_blocks_network_and_model_launches(self):
        for event, args in [("socket.connect", ()), ("subprocess.Popen", ("/usr/local/bin/ollama",)),
                            ("os.exec", ("llama-cli",))]:
            with self.assertRaises(RuntimeError):
                guard(event, args)
