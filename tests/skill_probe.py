"""Run a local skill probe or interactive offline interview."""
import argparse
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys

from export_context import with_export_guide
from local_ollama import DEFAULT_MODEL, OLLAMA_URL, ROOT, ask_ollama, chat_body, result_json


def probe_messages(skill, markers):
    return [
        {"role": "system", "content": f"Start code: {markers[0]}\n{with_export_guide(skill)}\nEnd code: {markers[1]}"},
        {"role": "user", "content": (
            "Simulate the first player-facing reply to 'Make me a level 5 ranger.' "
            "No tools are available. Return only JSON with keys start and end containing "
            "the respective test codes and reply containing the actual response to the player."
        )},
    ]


def payload(skill, markers, model, context):
    return chat_body(probe_messages(skill, markers), model, context)


def inference_messages(skill, case):
    return [{"role": "system", "content": with_export_guide(skill) + "\n\n" + case["task"]}, *case["messages"]]


def inference_payload(skill, case, model, context):
    return chat_body(inference_messages(skill, case), model, context)


def field_errors(result, expected_fields):
    if not isinstance(result, dict):
        raise ValueError("Expected a JSON object")
    failures = []
    for field, expected in expected_fields.items():
        actual = result.get(field)
        if field not in result:
            failures.append(f"{field}: missing")
        elif type(expected) is not type(actual) or (
            actual.strip().casefold() != expected.casefold() if isinstance(expected, str) else actual != expected
        ):
            failures.append(f"{field}: expected {expected!r}, received {actual!r}")
    return failures


def check_inference(response, case):
    result = result_json(response)
    failures = field_errors(result, case["expected"])
    reply = result.get("reply")
    if not isinstance(reply, str) or "?" not in reply:
        failures.append("Missing follow-up question")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if failures:
        raise ValueError("\n".join(failures))
    return "PASS Saint Nicolas inference and follow-up question check"


def check(response, markers):
    result = result_json(response)
    if not isinstance(result, dict) or (result.get("start"), result.get("end")) != markers:
        raise ValueError("Code recall failed. Possible truncation or instruction-following error.")
    reply = result.get("reply")
    if not isinstance(reply, str) or "2024" not in reply or "?" not in reply or "ranger" not in reply.lower():
        raise ValueError(f"Expected 2024, ranger and a follow-up question. Received {reply!r}")
    return reply


def installed_qwen():
    root = Path(os.environ.get("OLLAMA_MODELS") or Path.home() / ".ollama/models")
    manifest = root / "manifests/registry.ollama.ai/library/qwen2.5/7b"
    for layer in json.loads(manifest.read_text(encoding="utf-8"))["layers"]:
        if layer["mediaType"] == "application/vnd.ollama.image.model":
            digest = layer["digest"]
            if re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
                return root / "blobs" / digest.replace(":", "-")
    raise ValueError(f"No Qwen model layer in {manifest}")


def qwen_completion(path, body, timeout):
    """Run Qwen2.5 ChatML locally with llama.cpp, without a model server."""
    prompt = "".join(f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n"
                     for m in body["messages"]) + "<|im_start|>assistant\n"
    options = body["options"]
    command = [
        "llama-completion", "--offline", "-m", path, "--device", "none", "--fit", "off",
        "--no-op-offload", "--no-kv-offload", "--no-warmup", "--no-conversation",
        "--no-display-prompt", "--no-escape", "--temp", "0", "-c", str(options["num_ctx"]),
        "-n", str(options["num_predict"]), "-j", '{"type":"object"}', "-p", prompt,
    ]
    result = subprocess.run(command, stdout=subprocess.PIPE, text=True, timeout=timeout, check=True)
    # llama-completion appends this status marker after the model's JSON.
    output = result.stdout.strip().removesuffix("[end of text]").rstrip()
    return {"done": True, "message": {"content": output}}


def chat_command(model, context, cpu, skill_dir):
    skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    questions = (skill_dir / "assets/templates/question_template.md").read_text(encoding="utf-8")
    system = (
        with_export_guide(skill + "\n\n# assets/templates/question_template.md\n" + questions, skill_dir)
        + "\n\n# Offline interview environment\n"
        "Conduct the player interview. Keep choices in this conversation. You have no tools, "
        "file access, or online sources. Do not claim to save files, run commands, verify "
        "rules online or export a sheet. Flag pending checks and continue the conversation."
    )
    command = ["llama-cli", "--offline", "-m", str(model), "--conversation", "--no-escape",
               "--no-context-shift", "-c", str(context), "--temp", "0", "--system-prompt", system]
    if cpu:
        command.extend(["--device", "none", "--fit", "off", "--no-op-offload", "--no-kv-offload"])
    return command


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saint-nicolas", action="store_true", help="Run the scored player transcript")
    parser.add_argument("--chat", action="store_true", help="Start an offline llama.cpp interview")
    parser.add_argument("--cpu", action="store_true", help="Disable GPU acceleration for chat")
    backend = parser.add_mutually_exclusive_group()
    backend.add_argument("--qwen-gguf", nargs="?", const="installed", help="Run a local Qwen2.5 GGUF with llama-completion on CPU")
    backend.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--ollama-url", default=os.environ.get("OLLAMA_URL", OLLAMA_URL))
    parser.add_argument("--num-ctx", type=int, default=32768)
    parser.add_argument("--timeout", type=int, default=480)
    args = parser.parse_args()
    skill_dir = ROOT / ".agents/skills/create-dnd-character-sheets"
    if args.num_ctx <= 0:
        parser.error("Choose a positive context size.")
    if args.chat:
        if not sys.stdin.isatty():
            parser.error("Interactive chat requires a terminal. Use --saint-nicolas for a scripted run.")
        if args.model != DEFAULT_MODEL:
            parser.error("Use --qwen-gguf PATH to select a local chat model.")
        try:
            model = installed_qwen() if args.qwen_gguf in (None, "installed") else Path(args.qwen_gguf)
            if not model.is_file():
                parser.error(f"Missing local model: {model}")
            print("Offline interview | SKILL.md + question template + export guide | no tools or PDF export | /exit to quit", flush=True)
            command = chat_command(model, args.num_ctx, args.cpu, skill_dir)
            os.execvp(command[0], command)
        except (OSError, ValueError, KeyError) as error:
            parser.exit(1, f"Chat unavailable: {error}\n")
    skill = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    markers = (secrets.token_hex(5), secrets.token_hex(5))
    if args.saint_nicolas:
        case = json.loads((ROOT / "tests/fixtures/saint-nicolas.json").read_text(encoding="utf-8"))
        body = inference_payload(skill, case, args.model, args.num_ctx)
    else:
        body = payload(skill, markers, args.model, args.num_ctx)
    print(f"{args.qwen_gguf or args.model}: {len(skill)} characters of SKILL.md, requested context {args.num_ctx}", flush=True)
    try:
        if args.qwen_gguf:
            path = installed_qwen() if args.qwen_gguf == "installed" else Path(args.qwen_gguf)
            response = qwen_completion(path, body, args.timeout)
        else:
            response = ask_ollama(args.ollama_url, body, args.timeout)
            print("Reported prompt tokens:", response.get("prompt_eval_count", "unknown"))
        if args.saint_nicolas:
            print(check_inference(response, case))
            return
        print(check(response, markers))
    except (subprocess.SubprocessError, OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Probe failed: {error}\n")
    print("PASS both codes, edition mention, class mention and question mark.")


if __name__ == "__main__":
    main()
