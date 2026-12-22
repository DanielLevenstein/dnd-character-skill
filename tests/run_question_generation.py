"""Test question generation and character decisions against loopback Ollama."""
import argparse
import json
import os
import secrets
import sys

from question_generation.creation import conversation
import skill_probe as probe
from export_context import with_export_guide
from local_ollama import ollama_endpoint

SKILL = probe.ROOT / ".agents/skills/create-dnd-character-sheets"
FIXTURES = probe.ROOT / "tests/fixtures"
CASES = ("creation", "saint-nicolas", "probe")


def run_case(name, skill, ask):
    if name == "creation":
        turns = json.loads((FIXTURES / "creation.json").read_text(encoding="utf-8"))
        questions = (SKILL / "assets/templates/question_template.md").read_text(encoding="utf-8")
        conversation(with_export_guide(skill + "\n\n" + questions, SKILL), turns, ask)
    elif name == "saint-nicolas":
        case = json.loads((FIXTURES / "saint-nicolas.json").read_text(encoding="utf-8"))
        messages = probe.inference_messages(skill, case)
        probe.check_inference(ask(messages), case)
    elif name == "probe":
        markers = (secrets.token_hex(5), secrets.token_hex(5))
        messages = probe.probe_messages(skill, markers)
        print(probe.check(ask(messages), markers))
    else:
        raise ValueError(f"Unknown case {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES, action="append", help="Repeat to select cases. Default: all.")
    for name in CASES:
        parser.add_argument("--" + name, dest="case", action="append_const", const=name)
    parser.add_argument("--model", default=os.getenv("OLLAMA_MODEL", probe.DEFAULT_MODEL))
    parser.add_argument("--ollama-url", default=os.getenv("OLLAMA_URL", probe.OLLAMA_URL))
    parser.add_argument("--num-ctx", type=int, default=32768)
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()
    if args.num_ctx <= 0 or args.timeout <= 0:
        parser.error("Context and timeout must be positive")
    try:
        endpoint = ollama_endpoint(args.ollama_url)
    except ValueError as error:
        parser.error(str(error))
    print(f"Live Ollama: {endpoint} | {args.model} | context {args.num_ctx}", flush=True)
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    responses = 0

    def ask(messages):
        nonlocal responses
        body = probe.chat_body(messages, args.model, args.num_ctx)
        result = probe.ask_ollama(args.ollama_url, body, args.timeout)
        probe.result_json(result)
        responses += 1
        return result

    selected = args.case or CASES
    failed = 0
    for name in selected:
        print(f"== {name}", flush=True)
        before = responses
        try:
            run_case(name, skill, ask)
            if before == responses:
                raise ValueError("No live model response")
        except OSError as error:
            print(f"BLOCKED {name}: cannot complete local Ollama request: {error}", file=sys.stderr)
            return 2
        except (ValueError, KeyError, TypeError) as error:
            print(f"FAIL {name}: {error}", file=sys.stderr)
            failed += 1
        else:
            print(f"PASS {name} ({responses - before} live responses)")
    print(f"{len(selected) - failed}/{len(selected)} cases passed, {responses} live JSON responses")
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
