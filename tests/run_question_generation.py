"""Test question generation and character decisions with local Qwen by default or loopback Ollama."""
import argparse
import json
import os
import secrets
import subprocess
import sys
from pathlib import Path
from time import perf_counter

from question_generation.creation import conversation
import skill_probe as probe
from local_ollama import ollama_endpoint

SKILL = probe.ROOT / ".agents/skills/create-dnd-character-sheets"
FIXTURES = probe.ROOT / "tests/fixtures"
CASES = ("creation", "saint-nicolas", "probe")


def run_case(name, skill, ask, on_score=None):
    if name == "creation":
        turns = json.loads((FIXTURES / "creation.json").read_text(encoding="utf-8"))
        conversation(skill, turns, ask, on_score)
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
    parser.add_argument("--qwen-gguf", nargs="?", const="installed", metavar="PATH",
                        help="Run llama-completion on CPU with a Qwen GGUF (default: installed Qwen 2.5 7B)")
    parser.add_argument("--ollama", action="store_true", help="Use the local Ollama server instead")
    parser.add_argument("--model", help="Ollama model (implies --ollama)")
    parser.add_argument("--ollama-url", help="Loopback origin (implies --ollama)")
    parser.add_argument("--num-ctx", type=int, default=16384)
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()
    if args.num_ctx <= 0 or args.timeout <= 0:
        parser.error("Context and timeout must be positive")
    use_ollama = args.ollama or args.model is not None or args.ollama_url is not None
    if use_ollama and args.qwen_gguf is not None:
        parser.error("--qwen-gguf cannot be combined with Ollama options")
    model = probe.DEFAULT_MODEL
    if use_ollama:
        model = args.model or os.getenv("OLLAMA_MODEL", probe.DEFAULT_MODEL)
        url = args.ollama_url or os.getenv("OLLAMA_URL", probe.OLLAMA_URL)
        try:
            endpoint = ollama_endpoint(url)
        except ValueError as error:
            parser.error(str(error))
        print(f"Live Ollama: {endpoint} | {model} | context {args.num_ctx}", flush=True)
    else:
        try:
            path = (probe.installed_qwen() if args.qwen_gguf in (None, "installed")
                    else Path(args.qwen_gguf).expanduser())
            if not path.is_file():
                raise FileNotFoundError(path)
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"BLOCKED local Qwen: {error}. Supply --qwen-gguf PATH or use --ollama.", file=sys.stderr)
            return 2
        print(f"Live Qwen | llama.cpp CPU | {path.name} | context {args.num_ctx}", flush=True)
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    responses = 0

    def ask(messages):
        nonlocal responses
        body = probe.chat_body(messages, model, args.num_ctx)
        started = perf_counter()
        try:
            if use_ollama:
                result = probe.ask_ollama(url, body, args.timeout)
            else:
                result = probe.qwen_completion(path, body, args.timeout)
        finally:
            print(f"{name} turn {responses - before + 1}: {perf_counter() - started:.2f}s", flush=True)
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
        except subprocess.TimeoutExpired:
            print(f"BLOCKED {name}: model exceeded {args.timeout}s per turn", file=sys.stderr)
            return 2
        except subprocess.CalledProcessError as error:
            print(f"BLOCKED {name}: llama-completion exited with {error.returncode}", file=sys.stderr)
            return 2
        except OSError as error:
            print(f"BLOCKED {name}: cannot complete local model request: {error}", file=sys.stderr)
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
