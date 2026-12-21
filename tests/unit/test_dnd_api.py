"""Offline tests for scripts/dnd_api.py: casting-time mapping and sheet-ready output.

Payloads below are trimmed copies of real https://www.dnd5eapi.co/api/2024/spells responses.
"""
import os
from pathlib import Path
import ssl
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import urllib.error


SCRIPTS = Path(__file__).resolve().parents[2] / ".agents/skills/create-dnd-character-sheets/scripts"
sys.path.insert(0, str(SCRIPTS))

import dnd_api
from dnd_api import CASTING_TIMES as API_CASTING_TIMES, class_level_text, spell_entry, spell_markdown, split_casting_time
from fill_base_sheet import CASTING_TIMES, check_casting_time


def payload(**fields):
    base = {"index": "x", "name": "X", "level": 1, "school": {"name": "Evocation"}, "range": "60 feet",
            "components": ["V", "S"], "material": None, "duration": "Instantaneous", "concentration": False,
            "ritual": False, "description": "Text.", "higher_level": None, "url": "/api/2024/spells/x",
            "casting_time": "Action"}
    base.update(fields)
    return base


class CertificateTests(unittest.TestCase):
    """The macOS certificate retry must not touch setups that already work, or trust anything new."""

    def open(self, results, *, loaded=0, env=(), bundle=__file__):
        contexts = []

        def context(cafile=None):
            contexts.append(cafile)
            return SimpleNamespace(cert_store_stats=lambda: {"x509_ca": loaded})

        with patch.object(dnd_api.urllib.request, "urlopen", side_effect=results) as urlopen, \
                patch.object(dnd_api.ssl, "create_default_context", side_effect=context), \
                patch.object(dnd_api, "MAC_CERTIFICATES", Path(bundle)), \
                patch.dict(os.environ, dict(env)):
            for name in {"SSL_CERT_FILE", "SSL_CERT_DIR"} - dict(env).keys():
                os.environ.pop(name, None)
            try:
                return dnd_api.open_url("request"), urlopen.call_args_list, contexts
            except urllib.error.URLError:
                return None, urlopen.call_args_list, contexts

    def test_working_setup_is_unchanged(self):
        reply, calls, contexts = self.open(["ok"])
        self.assertEqual((reply, len(calls), contexts), ("ok", 1, []))
        self.assertEqual(calls[0].kwargs, {"timeout": 30})

    def test_python_without_certificates_uses_the_macos_ones(self):
        failed = urllib.error.URLError(ssl.SSLCertVerificationError("no issuer"))
        reply, calls, contexts = self.open([failed, "ok"])
        self.assertEqual((reply, len(calls), contexts), ("ok", 2, [None, __file__]))

    def test_every_other_failure_is_still_a_failure(self):
        failed = urllib.error.URLError(ssl.SSLCertVerificationError("bad certificate"))
        for name, error, options in (
            ("certificates loaded, so the site's is bad", failed, {"loaded": 150}),
            ("chosen certificate file", failed, {"env": {"SSL_CERT_FILE": "/custom.pem"}}),
            ("chosen certificate folder", failed, {"env": {"SSL_CERT_DIR": "/custom"}}),
            ("not macOS", failed, {"bundle": "/no/such/cert.pem"}),
            ("offline", urllib.error.URLError(OSError("no route")), {}),
        ):
            with self.subTest(name):
                reply, calls, _ = self.open([error, "must not be reached"], **options)
                self.assertEqual((reply, len(calls)), (None, 1))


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
