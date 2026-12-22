import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import fixture_population as exports
import skill_probe
from revise_character_notes import notes_revision_paths


class OfflineTests(unittest.TestCase):
    def test_christmas_paths_and_shared_draft_history(self):
        seed = exports.FIXTURES / "barbra-bard.md"
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / "output"
            notes = output / "character_notes"
            drafts = notes / "drafts"
            first, second = notes_revision_paths(seed, notes)
            self.assertEqual(first, drafts / "Barbra Bard Character Notes_1.md")
            self.assertTrue((drafts / ".json/Barbra Bard Character Notes_1.json").is_file())
            self.assertEqual(second, drafts / "Barbra Bard Character Notes_2.md")
            self.assertFalse((output / "draft").exists())
            shared = output / "draft/character_notes"
            shared.mkdir(parents=True)
            old = shared / "Barbra Bard Character Notes_7.md"
            old.write_text("previous draft")
            eighth = drafts / "Barbra Bard Character Notes_8.md"
            self.assertEqual(notes_revision_paths(seed, output), (old, eighth))
            fallback = output / "Barbra Bard Character Notes.md"
            fallback.write_text("patch edits")
            self.assertEqual(notes_revision_paths(seed, notes), (fallback, eighth))
            current = notes / fallback.name
            current.write_text("player edits")
            self.assertEqual(notes_revision_paths(seed, output), (current, eighth))
            eighth.write_text("new draft")
            self.assertEqual(notes_revision_paths(seed, notes),
                             (current, drafts / "Barbra Bard Character Notes_9.md"))
            self.assertEqual(old.read_text(), "previous draft")
            self.assertEqual(fallback.read_text(), "patch edits")

    def test_christmas_export_destinations(self):
        root = exports.ROOT / ".agents/skills/create-dnd-character-sheets"
        for name, path in (
            ("SKILL.md", "output/character_notes/"),
            ("references/sheet-export.md", "output/character_sheets/"),
            ("references/extended-character-sheet.md", "output/character_sheets/drafts/"),
            ("references/pdf-field-draft.md", "output/character_sheets/drafts/.fields/"),
            ("references/file-management.md", "output/character_notes/drafts/"),
        ):
            self.assertIn(path, (root / name).read_text(encoding="utf-8"), name)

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
        reply = "Using 2024. What kind of ranger?"
        content = json.dumps(dict(start=markers[0], end=markers[1], reply=reply))
        response = {"done": True, "message": {"content": content}}
        self.assertEqual(skill_probe.check(response, markers), reply)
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
        for name in ("SKILL.md", "assets/templates/question_template.md", "references/sheet-export.md"):
            self.assertIn((root / name).read_text(encoding="utf-8"), prompt)

    def test_llama_completion_status_is_separate_from_json(self):
        body = skill_probe.payload("skill", ("a", "b"), "qwen", 16384)
        output = '{"start":"a","end":"b","reply":"2024 ranger?"} [end of text]\n'
        with patch.object(skill_probe.subprocess, "run", return_value=SimpleNamespace(stdout=output)):
            response = skill_probe.qwen_completion("local.gguf", body, 5)
        self.assertEqual(skill_probe.check(response, ("a", "b")), "2024 ranger?")

    def test_saint_nicolas_expected_answers_are_only_used_for_scoring(self):
        case = json.loads((exports.ROOT / "tests/fixtures/saint-nicolas.json").read_text(encoding="utf-8"))
        inputs = dict(case, expected={"secret": "must never be sent"})
        request = skill_probe.inference_payload("full skill", inputs, "qwen", 16384)
        self.assertNotIn("must never be sent", json.dumps(request))
        self.assertNotIn("exhaust", json.dumps(request).casefold())
        self.assertNotIn("exhaustion", case["expected"])
        self.assertEqual(request["messages"][1:], case["messages"])
        self.assertIn("full skill", request["messages"][0]["content"])
        guide = (exports.ROOT / ".agents/skills/create-dnd-character-sheets" / "references/sheet-export.md").read_bytes()
        self.assertEqual(request["messages"][0]["content"].encode().count(guide), 1)
        self.assertEqual(request, skill_probe.inference_payload("full skill", case, "qwen", 16384))

    @patch("builtins.print")
    def test_saint_nicolas_fails_stale_level_guesses_and_missing_answers(self, _print):
        case = json.loads((exports.ROOT / "tests/fixtures/saint-nicolas.json").read_text(encoding="utf-8"))

        def score(values):
            response = {"done": True, "message": {"content": json.dumps(values)}}
            return skill_probe.check_inference(response, case)

        correct = dict(case["expected"], reply="What weapon would you like?")
        self.assertIn("PASS", score(correct))
        for field, error in [("level", 5), ("weapon", "Quarterstaff"), ("armor_class", 18),
                             ("export_now", 0), ("focus_remaining", 5), ("reply", "Done.")]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                score(dict(correct, **{field: error}))
        del correct["weapon"]
        with self.assertRaisesRegex(ValueError, "weapon"):
            score(correct)
