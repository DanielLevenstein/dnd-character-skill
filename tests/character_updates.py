"""Isolated local character-update benchmarks and shared Codex fixture inputs."""
import copy
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

from fixture_population import FIXTURES, ROOT
import calculate_character_data as calculator

SKILL = ROOT / ".agents/skills/create-dnd-character-sheets"
BLANK = SKILL / "assets/templates/Character Notes Template.json"
BARBRA = FIXTURES / ".json/barbra-bard.json"
FRESH_SCORES = [15, 14, 13, 12, 10, 8]


def fresh_input():
    data = json.loads(BLANK.read_text())
    data["name"] = "Aster"
    return data


def fresh_expected():
    data = fresh_input()
    data["ability_score_history"]["base_scores"] = FRESH_SCORES
    return calculator.calculate(data)


def corrected(data):
    changed = copy.deepcopy(data)
    changed["ability_score_history"]["base_scores"][1] = 14
    return changed


def local_cases(folder):
    """Return (sample count, operation, expected result). Never write to a source fixture."""
    text = BARBRA.read_text()
    data = json.loads(text)
    changed = corrected(data)
    expected = calculator.calculate(changed)
    companion = folder / "local.json"
    candidate = folder / "candidate.json"
    command = [sys.executable, str(SKILL / "scripts/calculate_character_data.py"), str(companion)]
    encoded = json.dumps(expected, indent=2, ensure_ascii=False)

    def atomic_write():
        candidate.write_text(encoded + "\n")
        candidate.replace(companion)
        return companion

    def cli(initial, *options):
        companion.write_text(initial)
        subprocess.run([*command, *options], check=True, capture_output=True)
        return companion

    def fresh():
        options = []
        for ability, score in zip(calculator.ABILITIES, FRESH_SCORES, strict=True):
            options.extend(["--base-score", ability, str(score)])
        return cli(json.dumps(fresh_input()), *options)

    return {
        "read_file": (200, BARBRA.read_text, text),
        "parse_json": (200, lambda: json.loads(text), data),
        "calculate": (200, lambda: calculator.calculate(changed), expected),
        "serialize_json": (200, lambda: json.dumps(expected, indent=2, ensure_ascii=False), encoded),
        "atomic_write": (200, atomic_write, expected),
        "python_start_read_calculate_write": (30, lambda: cli(json.dumps(changed)), expected),
        "one_command_base_score_update": (30, lambda: cli(text, "--base-score", "dexterity", "14"), expected),
        "fresh_six_base_scores": (30, fresh, fresh_expected()),
    }


def measure(operation, expected):
    start = perf_counter()
    actual = operation()
    seconds = perf_counter() - start
    if isinstance(actual, Path):
        actual = json.loads(actual.read_text())
    if actual != expected:
        raise ValueError("Character update did not produce the expected data")
    return {"seconds": seconds}
