"""Offline tests for scripts/dnd_api.py: casting-time mapping and sheet-ready output.

Payloads below are trimmed copies of real https://www.dnd5eapi.co/api/2024/spells responses.
"""
from pathlib import Path
import sys
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / ".agents/skills/create-dnd-character-sheets/scripts"
sys.path.insert(0, str(SCRIPTS))

from dnd_api import CASTING_TIMES as API_CASTING_TIMES, class_level_text, spell_entry, spell_markdown, split_casting_time
from fill_base_sheet import CASTING_TIMES, check_casting_time


def payload(**fields):
    base = {"index": "x", "name": "X", "level": 1, "school": {"name": "Evocation"}, "range": "60 feet",
            "components": ["V", "S"], "material": None, "duration": "Instantaneous", "concentration": False,
            "ritual": False, "description": "Text.", "higher_level": None, "url": "/api/2024/spells/x",
            "casting_time": "Action"}
    base.update(fields)
    return base


class CastingTimeTests(unittest.TestCase):
    def test_lists_match_fill_base_sheet(self):
        self.assertEqual(API_CASTING_TIMES, CASTING_TIMES)

    def test_reaction_trigger_moves_to_trigger_line(self):
        cases = {
            "Reaction, which you take in response to taking damage from a creature that you can see within 60 feet of yourself":
                "Trigger: When you take damage from a creature that you can see within 60 feet of yourself.",
            "Reaction, which you take when you are hit by an attack roll or targeted by the Magic Missile spell":
                "Trigger: When you are hit by an attack roll or targeted by the Magic Missile spell.",
        }
        for raw, trigger in cases.items():
            self.assertEqual(split_casting_time(raw), ("Reaction", trigger, None))

    def test_bonus_action_trigger(self):
        raw = "Bonus Action, which you take immediately after hitting a creature with a weapon"
        self.assertEqual(split_casting_time(raw),
                         ("Bonus Action", "Trigger: Immediately after hitting a creature with a weapon.", None))

    def test_two_casting_times_keep_a_note(self):
        raw = "Action (Overgrowth) or 8 hours (Enrichment)"
        self.assertEqual(split_casting_time(raw), ("Action", None, f"Casting time: {raw}."))

    def test_unknown_casting_time_is_an_error(self):
        with self.assertRaises(ValueError):
            split_casting_time("1 round")


class MarkdownTests(unittest.TestCase):
    def rules(self, data):
        return spell_markdown(spell_entry(data)).split("\n\n", 3)[3].rstrip("\n")

    def test_ritual_concentration_material_and_upcast(self):
        data = payload(name="Detect Thing", ritual=True, concentration=True, duration="up to 10 minutes",
                       components=["V", "S", "M"], material="a pinch of salt",
                       higher_level="The range doubles.")
        rules = self.rules(data)
        self.assertEqual(rules.splitlines()[0],
                         "Evocation | Action or Ritual | 60 feet | V, S, M (a pinch of salt) | Concentration, up to 10 minutes")
        self.assertTrue(rules.endswith("Using a Higher-Level Spell Slot. The range doubles."))
        self.assertEqual(check_casting_time("Detect Thing", rules), rules)

    def test_reaction_passes_sheet_check(self):
        data = payload(casting_time="Reaction, which you take when you or a creature you can see within 60 feet of you falls")
        rules = self.rules(data)
        self.assertTrue(rules.splitlines()[1].startswith("Trigger: When you or a creature"))
        check_casting_time("X", rules)

    def test_bullets_get_their_own_lines(self):
        data = payload(description="Choose one: • First effect. • Second effect.")
        self.assertEqual(self.rules(data).splitlines()[1:], ["Choose one:", "• First effect.", "• Second effect."])

    def test_cantrip_level(self):
        self.assertIn("Spell level: Cantrip", spell_markdown(spell_entry(payload(level=0))))


def payload_2014(**fields):
    base = {"index": "x", "name": "X", "level": 1, "school": {"name": "Evocation"}, "range": "60 feet",
            "components": ["V", "S"], "duration": "Instantaneous", "concentration": False, "ritual": False,
            "desc": ["First.", "Second."], "url": "/api/2014/spells/x", "casting_time": "1 action"}
    base.update(fields)
    return base


class Edition2014Tests(unittest.TestCase):
    def test_2014_casting_times(self):
        self.assertEqual(split_casting_time("1 action")[0], "Action")
        self.assertEqual(split_casting_time("1 bonus action")[0], "Bonus Action")
        self.assertEqual(split_casting_time("1 reaction"), ("Reaction", None, None))

    def test_2014_entry_is_labelled_and_formatted(self):
        entry = spell_entry(payload_2014(concentration=True, duration="Up to 1 minute", ritual=True,
                                         higher_level=["Damage increases."]))
        self.assertEqual(entry["edition"], "2014")
        self.assertEqual(entry["source"], "System Reference Document 5.1 (2014 rules)")
        self.assertEqual(entry["header"], "Evocation | Action or Ritual | 60 feet | V, S | Concentration, up to 1 minute")
        self.assertEqual(entry["text"], ["First.", "Second.", "At Higher Levels. Damage increases."])
        self.assertFalse(entry["needs_trigger"])

    def test_2014_reaction_is_flagged_and_fails_sheet_check(self):
        entry = spell_entry(payload_2014(casting_time="1 reaction"))
        self.assertTrue(entry["needs_trigger"])
        rules = spell_markdown(entry).split("\n\n", 3)[3].rstrip("\n")
        with self.assertRaises(ValueError):
            check_casting_time("X", rules)

    def test_2024_entry_is_labelled(self):
        entry = spell_entry(payload())
        self.assertEqual((entry["edition"], entry["source"]), ("2024", "System Reference Document 5.2.1 (2024 rules)"))


if __name__ == "__main__":
    unittest.main()


class ClassLevelTests(unittest.TestCase):
    def test_prepared_spells_and_slots(self):
        # Trimmed copy of /api/2024/classes/wizard/levels/5.
        data = {"name": "Wizard 5", "prof_bonus": 3, "spellcasting": {
            "cantrips_known": 4, "prepared_spells": 9, "spell_slots_level_1": 4, "spell_slots_level_2": 3,
            "spell_slots_level_3": 2, "spell_slots_level_4": 0, "spell_slots_level_5": 0}}
        self.assertEqual(class_level_text(data), "Wizard 5: proficiency bonus +3\nCantrips: 4\n"
                         "Prepared spells: 9\nSpell slots: L1: 4 / L2: 3 / L3: 2")

    def test_noncaster(self):
        self.assertIn("No spellcasting", class_level_text({"name": "Fighter 1", "prof_bonus": 2}))


class CertificateTests(unittest.TestCase):
    """python.org Python on macOS has no CA store until Install Certificates runs."""

    def setUp(self):
        import os
        import ssl
        from unittest import mock
        self.mock, self.ssl = mock, ssl
        patcher = mock.patch.dict(os.environ, {}, clear=False)
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop("SSL_CERT_FILE", None)
        os.environ.pop("SSL_CERT_DIR", None)

    def paths(self, cafile, capath):
        return self.ssl.DefaultVerifyPaths(cafile, capath, "", "", "", "")

    def test_uses_certifi_when_python_has_no_certificates(self):
        import dnd_api
        try:
            import certifi
        except ImportError:
            self.skipTest("certifi not installed")
        with self.mock.patch.object(dnd_api.ssl, "get_default_verify_paths",
                                    return_value=self.paths("/nonexistent/cert.pem", None)), \
                self.mock.patch.object(dnd_api.ssl, "create_default_context") as create:
            dnd_api.ssl_context()
        create.assert_called_once_with(cafile=certifi.where())

    def test_keeps_system_store_when_present(self):
        import dnd_api
        with self.mock.patch.object(dnd_api.ssl, "get_default_verify_paths",
                                    return_value=self.paths(__file__, None)):
            self.assertIsNone(dnd_api.ssl_context())

    def test_certificate_failure_names_the_fix(self):
        import urllib.error
        import dnd_api
        error = urllib.error.URLError("[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed")
        with self.mock.patch.object(dnd_api.urllib.request, "urlopen", side_effect=error):
            with self.assertRaises(dnd_api.Unreachable) as raised:
                dnd_api.fetch("spells/hold-monster")
        self.assertIn("Install Certificates", str(raised.exception))
