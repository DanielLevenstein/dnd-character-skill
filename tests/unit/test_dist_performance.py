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
        listed = "- **Hunter** is flexible.\n- **Gloom Stalker** ambushes.\n\nWhich of these appeals to you?"
        self.assertTrue(dist.reply_metrics(listed, "subclass")["asked_expected"])
        self.assertFalse(dist.reply_metrics("Which weapon do you want?", "subclass")["asked_expected"])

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
                 "permission_denials": [{"tool_name": "Bash", "tool_input": {"command": "rm -rf x"}}],
                 "num_turns": 2, "total_cost_usd": 0.01, "usage": {"input_tokens": 5, "output_tokens": 7}},
            ]
            result = dist.parse_claude([json.dumps(e) for e in events], workspace)
        self.assertEqual(result["skill_files_read"], ["SKILL.md"])
        self.assertEqual(result["skill_bytes_read"], 22)
        self.assertEqual(result["reads_outside_workspace"], ["/etc/hosts"])
        self.assertEqual((result["session_id"], result["reply"], result["tool_calls"]), ("s1", "Which class?", 3))
        self.assertEqual(result["permission_denials"][0]["tool"], "Bash")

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

    def test_state_checks_read_the_saved_companion(self):
        companion = {"name": "Robin", "species": "Human", "cls": "Ranger", "sub": "Hunter", "level": 3,
                     "bg": "Guide", "attacks": [["Longbow", "+5", "1d8+3", ""]]}
        expected = {"name": "Robin", "species": "Human", "class": "Ranger", "subclass": "Hunter", "level": 3,
                    "background": "Guide", "weapon": None}
        self.assertEqual(dist.state_errors(companion, expected),
                         ["attacks: weapon should be open, saved ['Longbow']"])
        expected["weapon"] = "Longbow"
        self.assertEqual(dist.state_errors(companion, expected), [])
        companion["level"] = 5
        self.assertEqual(dist.state_errors(companion, expected), ["level: expected 3, saved 5"])

    def test_turn_checks_fail_without_saved_notes_and_on_early_sheets(self):
        with TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            turn = {"ask": "subclass", "expected": {"name": "Rowan"}}
            result = {"asked_expected": True, "question_text": ["Which subclass?"],
                      "workspace_files": {"output/character_sheets/Rowan.pdf": 10}}
            checks = {c["check"]: c["passed"] for c in dist.turn_checks(turn, result, workspace)}
            self.assertEqual(checks, {"asks about subclass": True, "no sheet before the player asks": False,
                                      "running notes saved once named": False})
            (workspace / "output/character_notes/.json").mkdir(parents=True)
            (workspace / "output/character_notes/Rowan Character Notes.md").write_text("notes")
            (workspace / "output/character_notes/.json/Rowan Character Notes.json").write_text('{"name": "Rowan"}')
            result["workspace_files"] = {}
            checks = {c["check"]: c["passed"] for c in dist.turn_checks(turn, result, workspace)}
        self.assertTrue(all(checks.values()))
        run = {"scenario": "creation", "turns": [{"scripts_run": {}, "offers_suggestions": True}]}
        required = [c for c in dist.run_checks(run) if c["required"]]
        self.assertEqual([(c["check"], c["passed"]) for c in required], [("calculation step ran", False)])

    def test_companion_follows_the_character_being_played(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "output/character_notes/.json"
            folder.mkdir(parents=True)
            for name in ("Robin", "Rowan"):
                (folder / f"{name}.json").write_text("{}")
            self.assertEqual(dist.find_companion(Path(tmp), {"name": "Robin"}).stem, "Robin")
            self.assertEqual(dist.find_companion(Path(tmp), {"name": "Rowan"}).stem, "Rowan")

    def test_spellcaster_checks_catch_a_lost_or_misplaced_spell(self):
        turn = dist.scenario_turns("spellcaster")[2]["expected"]
        companion = {"name": "Merrin", "species": "Dwarf", "cls": "Wizard", "level": 1, "bg": "Criminal",
                     "attacks": [["Dagger", "+4", "1d4+2 piercing", ""]], "dc": 13,
                     **{key: turn[key] for key in ("cantrips", "prepared", "unprepared", "scores")}}
        self.assertEqual(dist.state_errors(companion, turn), [])
        companion["prepared"] = ["Detect Magic", "Mage Armor", "Shield", "Sleep"]
        self.assertEqual(dist.state_errors(companion, turn),
                         ["prepared: missing Magic Missile", "prepared: unexpected sleep"])
        self.assertEqual(dist.notes_errors("##### Fire Bolt\n##### Light\n", {"cantrips": ["Fire Bolt", "Mage Hand"]}),
                         ["Mage Hand"])

    def test_reading_the_players_own_notes_is_not_outside(self):
        with TemporaryDirectory() as tmp:
            files = ["output/character_notes/Robin.md", "/etc/hosts"]
            events = [{"type": "assistant", "message": {"content": [
                {"type": "tool_use", "id": str(i), "name": "Read", "input": {"file_path": f if f[0] == "/" else f"{tmp}/{f}"}}
                for i, f in enumerate(files)]}},
                {"type": "user", "message": {"content": [
                    {"type": "tool_result", "tool_use_id": str(i), "content": "x"} for i in range(2)]}}]
            result = dist.parse_claude([json.dumps(e) for e in events], Path(tmp))
        self.assertEqual(result["reads_outside_workspace"], ["/etc/hosts"])

    def test_live_requires_explicit_model(self):
        with patch.object(sys, "stderr"), self.assertRaises(SystemExit):
            dist.main(["--live", "claude"])


if __name__ == "__main__":
    unittest.main()
