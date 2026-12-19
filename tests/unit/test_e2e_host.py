"""The live runner cannot pass on a verbal promise or a replayed thread."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from e2e.agent import LocalAgent
from e2e.bob import Blocked


class LocalHostTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.project = self.home / "project"
        self.project.mkdir()
        with patch("e2e.agent.shutil.which", return_value="codex"), \
                patch("e2e.agent.subprocess.run") as shell:
            shell.return_value.returncode = 0
            shell.return_value.stdout = "tools"
            self.agent = LocalAgent(self.home, self.project, "qwen2.5:7b", 10, 32768)
        self.agent.tag = "synthetic:test"

    def turn(self, thread, restart=False, reply="a reply", complete=True):
        def replay(command, **kwargs):
            self.command = command
            events = [{"type": "thread.started", "thread_id": thread},
                      {"type": "item.completed", "item": {"type": "agent_message", "text": reply}}]
            if complete:
                events.append({"type": "turn.completed"})
            kwargs["stdout"].write("".join(json.dumps(e) + "\n" for e in events))
            return type("Finished", (), {"poll": lambda self: 0, "returncode": 0})()

        with patch("e2e.agent.subprocess.Popen", side_effect=replay), redirect_stdout(StringIO()):
            return self.agent.turn("Player request", self.home, restart)

    def test_explicit_thread_and_fresh_restart(self):
        self.turn("first")
        self.assertNotIn("resume", self.command)
        self.turn("first")
        self.assertEqual(self.command[-3:], ["resume", "first", "Player request"])
        self.turn("second", restart=True)
        self.assertNotIn("resume", self.command)
        self.assertIn('model_provider="ollama"', self.command)
        self.assertEqual(self.agent.env["HOME"], str(self.home))
        self.assertNotIn("OPENAI_API_KEY", self.agent.env)

    def test_changed_session_is_blocked(self):
        self.turn("first")
        with self.assertRaisesRegex(Blocked, "resume"):
            self.turn("wrong")

    def test_incomplete_response_is_blocked(self):
        with self.assertRaises(Blocked):
            self.turn("first", complete=False)

    def test_cleanup_uses_only_the_new_temporary_tag(self):
        with patch("e2e.agent.subprocess.run") as shell:
            shell.return_value.returncode = 0
            with self.assertRaisesRegex(ValueError, "simulated"):
                with self.agent.session():
                    raise ValueError("simulated")
            create, remove = (call.args[0] for call in shell.call_args_list)
            self.assertTrue(create[2].startswith("bob-e2e-"))
            self.assertEqual(remove, ["ollama", "rm", create[2]])
