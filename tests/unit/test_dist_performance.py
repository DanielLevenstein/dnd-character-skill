"""Check the distributed-skill runner without a model: materializing, link walking and parsing."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import dist_performance as dist


class DistPerformanceTests(unittest.TestCase):
    def test_worktree_zip_is_extracted_and_measured(self):
        with TemporaryDirectory() as tmp:
            info = dist.materialize(dist.WORKTREE, "dist", Path(tmp))
            self.assertEqual(info["source"], "build")
            self.assertTrue((info["skill_dir"] / "SKILL.md").is_file())
            static = dist.static_metrics(info["skill_dir"])
            self.assertIn("SKILL.md", static["reachable_files"])
            self.assertEqual(static["skill_md_bytes"], (info["skill_dir"] / "SKILL.md").stat().st_size)

    def test_links_follow_markdown_and_report_missing(self):
        with TemporaryDirectory() as tmp:
            skill = Path(tmp)
            (skill / "references").mkdir()
            (skill / "SKILL.md").write_text("See [guide](references/a%20b.md) and references/c.md.\n"
                                            "[gone](references/missing.md) [site](https://x.test/a.md)")
            (skill / "references/a b.md").write_text("Back to [c](c.md)")
            (skill / "references/c.md").write_text("end")
            static = dist.static_metrics(skill)
            self.assertEqual(static["reachable_files"], ["SKILL.md", "references/a b.md", "references/c.md"])
            self.assertEqual(static["broken_links"], ["SKILL.md: references/missing.md"])

    def test_unknown_ref_is_reported(self):
        with TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            dist.materialize("no-such-ref-xyz", "dist", Path(tmp))

    def test_reply_metrics(self):
        reply = ("Hunter is a popular choice. Which subclass do you want?\n"
                 "- Hunter\n- Gloom Stalker\nShould I wait on the sheet?")
        metrics = dist.reply_metrics(reply, "subclass")
        self.assertEqual(metrics["questions"], 2)
        self.assertTrue(metrics["offers_suggestions"])
        self.assertTrue(metrics["asked_expected"])
        self.assertFalse(dist.reply_metrics("Done.")["offers_suggestions"])

    def test_parse_claude_counts_only_skill_reads(self):
        with TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            skill = workspace / ".agents/skills" / dist.SKILL_NAME
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("x" * 10)
            events = [
                {"type": "system", "subtype": "init", "session_id": "s1", "model": "m"},
                {"type": "assistant", "message": {"content": [
                    {"type": "tool_use", "id": "a", "name": "Read", "input": {"file_path": str(skill / "SKILL.md")}},
                    {"type": "tool_use", "id": "b", "name": "Read", "input": {"file_path": "/etc/hosts"}},
                    {"type": "tool_use", "id": "c", "name": "Bash",
                     "input": {"command": f"cat .agents/skills/{dist.SKILL_NAME}/SKILL.md"}}]}},
                {"type": "user", "message": {"content": [
                    {"type": "tool_result", "tool_use_id": "a", "content": "1\txxxxxxxxxx"},
                    {"type": "tool_result", "tool_use_id": "b", "content": "hosts"},
                    {"type": "tool_result", "tool_use_id": "c", "content": [{"type": "text", "text": "xxxxxxxxxx"}]}]}},
                {"type": "result", "result": "Which class?", "session_id": "s1", "duration_ms": 1200,
                 "num_turns": 2, "total_cost_usd": 0.01, "usage": {"input_tokens": 5, "output_tokens": 7}},
            ]
            result = dist.parse_claude([json.dumps(e) for e in events], workspace)
        self.assertEqual(result["skill_files_read"], ["SKILL.md"])
        self.assertEqual(result["skill_bytes_read"], 22)
        self.assertEqual(result["reads_outside_workspace"], ["/etc/hosts"])
        self.assertEqual((result["session_id"], result["reply"], result["tool_calls"]), ("s1", "Which class?", 3))

    def test_workspace_files_skip_installed_skill_and_scripts_are_counted(self):
        with TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            (workspace / ".agents/skills/x").mkdir(parents=True)
            (workspace / ".agents/skills/x/SKILL.md").write_text("skill")
            (workspace / "output/character_notes").mkdir(parents=True)
            (workspace / "output/character_notes/Robin.md").write_text("notes")
            self.assertEqual(dist.workspace_files(workspace), {"output/character_notes/Robin.md": 5})
            events = [{"type": "assistant", "message": {"content": [
                {"type": "tool_use", "id": "a", "name": "Bash", "input": {"command": "python3 scripts/dnd_api.py list"}}]}},
                {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "a", "content": "ok"}]}},
                {"type": "result", "result": "", "session_id": "s"}]
            result = dist.parse_claude([json.dumps(e) for e in events], workspace)
        self.assertEqual(result["scripts_run"], {"dnd_api.py": 1})

    def test_live_requires_explicit_model(self):
        with patch.object(sys, "stderr"), self.assertRaises(SystemExit):
            dist.main(["--live", "claude"])


if __name__ == "__main__":
    unittest.main()
