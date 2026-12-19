"""Score the actual conversation, retaining mistakes in subsequent turns."""
import json
import sys

from skill_probe import ROOT, field_errors, result_json

sys.path.insert(0, str(ROOT / ".agents/skills/create-dnd-character-sheets/scripts"))
from character_interview import interview_section


FORMAT = """For each turn return a JSON object with the current character state and your
player-facing reply. Keys: name, edition (integer), species, class, level (integer),
subclass, weapon (one name), background, export_now (boolean), next_question
(the field you ask about next, such as subclass, weapon or ability_scores),
standard_array (list of integers if offered, otherwise null), reply (text).
Use null for undecided choices. No tools are available in this conversation."""


def conversation(skill, turns, ask, on_score=None):
    if not turns:
        raise ValueError("No creation turns found")
    history = []
    failures = []
    for number, turn in enumerate(turns, 1):
        print(f"Turn {number}: {turn['player']}", flush=True)
        history.append({"role": "user", "content": turn["player"]})
        guide = interview_section(turn["stage"])
        system = {"role": "system", "content": "\n\n".join((skill, guide, FORMAT))}
        response = ask([system, *history])
        result = result_json(response)
        history.append({"role": "assistant", "content": response["message"]["content"]})
        print(json.dumps(result, ensure_ascii=False), flush=True)
        errors = field_errors(result, turn["expected"])
        scores = result.get("standard_array")
        if scores is not None and not (
            isinstance(scores, list) and all(type(score) is int for score in scores)
            and sorted(scores) == [8, 10, 12, 13, 14, 15]
        ):
            errors.append(f"standard_array: invalid scores {scores!r}")
        if on_score is not None:
            on_score(errors)
        failures.extend(f"Turn {number}: {error}" for error in errors)
    if failures:
        raise ValueError("\n".join(failures))
