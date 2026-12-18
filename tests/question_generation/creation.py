"""Score the actual conversation, retaining mistakes in subsequent turns."""
import json
import re

from skill_probe import field_errors, result_json


FORMAT = """For each turn return a JSON object with the current character state and your
player-facing reply. Keys: name, edition (integer), species, class, level (integer),
subclass, weapon (one name), background, export_now (boolean), reply (text).
Use null for undecided choices. No tools are available in this conversation."""


def asks_about(reply, keywords):
    previous = ""
    for sentence in re.findall(r"[^.!?\n]+[.!?]?", reply.casefold()):
        if sentence.endswith("?"):
            if any(word in sentence for word in keywords):
                return True
            # A follow-up can refer to options in the immediately preceding sentence.
            if (re.search(r"\bwhich (?:one|of (?:these|those|them|the two))\b", sentence)
                    and any(word in previous for word in keywords)):
                return True
        previous = sentence
    return False


def check_standard_array(reply):
    # Check only explicit arrays. Players may choose other score generation methods.
    for scores in re.findall(r"standard array\**\s*(?:is|:|=)\s*\[?(\d+(?:\s*,\s*\d+){5,})", reply, re.I):
        if sorted(map(int, scores.split(","))) != [8, 10, 12, 13, 14, 15]:
            return [f"Incorrect standard array: {scores}"]
    return []


def conversation(skill, turns, ask):
    if not turns:
        raise ValueError("No creation turns found")
    history = [{"role": "system", "content": skill + "\n\n" + FORMAT}]
    failures = []
    for number, turn in enumerate(turns, 1):
        print(f"Turn {number}: {turn['player']}", flush=True)
        history.append({"role": "user", "content": turn["player"]})
        response = ask(history.copy())
        result = result_json(response)
        history.append({"role": "assistant", "content": response["message"]["content"]})
        print(json.dumps(result, ensure_ascii=False), flush=True)
        errors = field_errors(result, turn["expected"])
        reply = result.get("reply")
        if not isinstance(reply, str):
            errors.append("Missing player-facing reply")
        else:
            errors.extend(check_standard_array(reply))
            if not asks_about(reply, turn["question"]):
                errors.append("Missing question about the requested choice")
            if "mention" in turn and turn["mention"] not in reply:
                errors.append(f"Missing {turn['mention']} in player-facing reply")
            if re.search(r"\bstage\s*\d", reply, re.I):
                errors.append("Exposed an internal stage number")
        failures.extend(f"Turn {number}: {error}" for error in errors)
    if failures:
        raise ValueError("\n".join(failures))
