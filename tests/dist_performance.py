"""Measure the distributed skill ZIP of any git ref, or of the uncommitted working tree.

Each ref is materialized without touching the working tree or dist/:
  --source dist   (default) the ZIP committed at dist/create-dnd-character-sheets.zip in that ref
  --source build  export the ref with `git archive` and run that ref's own package_skill()
The special ref WORKTREE always packages the current working tree into a temporary ZIP.

The static suite (always run, no model) reports file inventory, SKILL.md size and every
instruction file reachable from SKILL.md through links. The optional live suite drives a
scripted player conversation through a headless agent CLI and records time per turn, skill
files read, clarification questions and whether replies offer suggestions. Live runs need an
explicit --live HARNESS and --model; nothing is chosen for you.

Examples:
  bash run_dist_performance_tests.sh                      # v0.3.0 vs WORKTREE, static only
  bash run_dist_performance_tests.sh --ref v0.3.0 --ref develop --source build
  bash run_dist_performance_tests.sh --live claude --model sonnet --scenario vague
"""
import argparse
from collections import deque
from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
import os
import platform
from pathlib import Path, PurePosixPath
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
from urllib.parse import unquote
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = "create-dnd-character-sheets"
ZIP_NAME = f"{SKILL_NAME}.zip"
WORKTREE = "WORKTREE"
REPORTS = ROOT / "output/test/performance"
FIXTURES = ROOT / "tests/fixtures"
DEFAULT_REFS = ("v0.3.0", WORKTREE)
SCENARIOS = ("vague", "creation", "spellcaster")
# Run the ref's own packager in isolation (-I) so a missing script never falls back to ours.
PACKAGE = ("import sys; from pathlib import Path; root = Path(sys.argv[1]).resolve(); "
           "sys.path.insert(0, str(root)); import release_skill as r; "
           "assert Path(r.__file__).resolve().parent == root, 'release_skill.py not in ref'; "
           "r.package_skill(Path(sys.argv[2]))")


# ---------------------------------------------------------------- materialize

def git(*args, **kwargs):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, **kwargs)


def resolve(ref):
    return git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}", text=True).stdout.strip()


def describe(commit):
    """Nearest tag plus distance, e.g. v0.3.0 or v0.3.0-9-geb20da5."""
    try:
        return git("describe", "--tags", "--always", commit, text=True).stdout.strip()
    except subprocess.CalledProcessError:
        return commit[:7]


def export_ref(commit, destination):
    data = git("archive", "--format=tar", commit).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(destination, filter="data")


def build_zip(source_root, destination):
    if not (Path(source_root) / "release_skill.py").is_file():
        raise subprocess.CalledProcessError(1, "package", stderr="No release_skill.py in this ref")
    subprocess.run([sys.executable, "-I", "-c", PACKAGE, str(source_root), str(destination)],
                   check=True, capture_output=True, text=True, cwd=source_root)


def zip_entries(path):
    with ZipFile(path) as archive:
        return {name: archive.read(name) for name in archive.namelist() if not name.endswith("/")}


def extract(zip_path, destination):
    root = destination.resolve()
    with ZipFile(zip_path) as archive:
        for name in archive.namelist():
            target = (root / name).resolve()
            if root not in target.parents and target != root:
                raise ValueError(f"Unsafe path in ZIP: {name}")
        archive.extractall(root)
    skill = root / SKILL_NAME
    if not (skill / "SKILL.md").is_file():
        raise ValueError(f"{zip_path.name} has no {SKILL_NAME}/SKILL.md")
    return skill


def materialize(ref, source, work):
    """Return metadata and the extracted skill folder for one ref."""
    label = re.sub(r"[^\w.-]", "_", ref)
    folder = work / label
    folder.mkdir(parents=True)
    zip_path = folder / ZIP_NAME
    info = {"ref": ref, "source": source}
    if ref == WORKTREE:
        info.update(source="build", commit=resolve("HEAD"),
                    dirty=bool(git("status", "--porcelain", text=True).stdout.strip()))
        build_zip(ROOT, zip_path)
    else:
        try:
            info["commit"] = resolve(ref)
        except subprocess.CalledProcessError:
            raise ValueError(f"Unknown git ref {ref!r}") from None
        export = folder / "export"
        export_ref(info["commit"], export)
        built = folder / f"built-{ZIP_NAME}"
        try:
            build_zip(export, built)
        except subprocess.CalledProcessError as error:
            built = None
            info["build_error"] = (error.stderr or "").strip().splitlines()[-1:] or ["failed"]
        if source == "dist":
            committed = export / "dist" / ZIP_NAME
            if not committed.is_file():
                raise ValueError(f"{ref} has no committed dist/{ZIP_NAME}; use --source build")
            shutil.copy2(committed, zip_path)
            if built:
                # A committed ZIP can lag behind the skill source in the same commit.
                info["dist_matches_source"] = zip_entries(built) == zip_entries(zip_path)
        else:
            if not built:
                raise ValueError(f"Cannot package {ref}: {info['build_error']}")
            built.replace(zip_path)
        shutil.rmtree(export)
    info["version"] = describe(info["commit"])
    if ref == WORKTREE:
        info["branch"] = git("branch", "--show-current", text=True).stdout.strip() or None
        changed = git("status", "--porcelain", text=True).stdout.splitlines()
        info["changed_files"] = len(changed)
        info["version"] += f" + {len(changed)} uncommitted changes" if changed else ""
    data = zip_path.read_bytes()
    info.update(zip_bytes=len(data), zip_sha256=hashlib.sha256(data).hexdigest())
    info["skill_dir"] = extract(zip_path, folder / "skill")
    return info


# ---------------------------------------------------------------- static suite

LINK = re.compile(r"\]\(\s*(?:<([^>#]+)(?:#[^>]*)?>|([^)#\s]+)(?:#[^)\s]*)?)(?:\s+\"[^\"]*\")?\s*\)")
PATH = re.compile(r"(?<![\w/.-])((?:\.\./)*(?:references|assets)/[\w./ -]*?\.(?:md|json))\b")


def links(path, skill):
    text = path.read_text(encoding="utf-8", errors="replace")
    found = set()
    for raw in [a or b for a, b in LINK.findall(text)] + PATH.findall(text):
        raw = unquote(raw.strip())
        if "://" in raw or raw.startswith("mailto:"):
            continue
        for base in (path.parent, skill):
            target = (base / raw).resolve()
            if target.is_file() and skill.resolve() in target.parents:
                found.add(target)
                break
        else:
            if raw.endswith((".md", ".json")):
                found.add(("missing", raw))
    return found


def static_metrics(skill):
    files = sorted(p for p in skill.rglob("*") if p.is_file())
    by_type = {}
    for path in files:
        entry = by_type.setdefault(path.suffix or "(none)", {"files": 0, "bytes": 0})
        entry["files"] += 1
        entry["bytes"] += path.stat().st_size
    entry = skill / "SKILL.md"
    text = entry.read_text(encoding="utf-8")
    seen, broken, queue = {entry.resolve()}, set(), deque([entry.resolve()])
    while queue:
        current = queue.popleft()
        if current.suffix != ".md":
            continue
        for target in links(current, skill):
            if isinstance(target, tuple):
                broken.add(f"{current.relative_to(skill.resolve())}: {target[1]}")
            elif target not in seen:
                seen.add(target)
                queue.append(target)
    linked = sorted(str(p.relative_to(skill.resolve())) for p in seen)
    reachable = [p for p in linked if p.endswith((".md", ".json"))]
    md = [p for p in files if p.suffix == ".md"]
    return {
        "files": len(files),
        "total_bytes": sum(p.stat().st_size for p in files),
        "by_type": by_type,
        "skill_md_bytes": entry.stat().st_size,
        "skill_md_words": len(text.split()),
        "skill_md_est_tokens": round(entry.stat().st_size / 4),
        "instruction_md_files": len(md),
        "instruction_md_bytes": sum(p.stat().st_size for p in md),
        "reachable_files": reachable,
        "reachable_bytes": sum((skill / p).stat().st_size for p in reachable),
        "linked_assets": [p for p in linked if p not in reachable],
        "broken_links": sorted(broken),
    }


# ---------------------------------------------------------------- live suite

QUESTION = re.compile(r"[^.?!\n]*\?")
SUGGESTION = re.compile(
    r"\b(i(?:'d| would)? (?:suggest|recommend)|suggestions?|recommend(?:ed|ation)?s?|you (?:could|might)|"
    r"consider|popular (?:choice|pick)|good (?:fit|choice|pick)|options? (?:are|include)|for example|e\.g\.)\b",
    re.IGNORECASE)
LIST_ITEM = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+\S", re.MULTILINE)
EXPECTED_ASK = {"subclass": r"subclass|hunter|beast master|gloom stalker",
                "weapon": r"weapon|longbow|shortsword",
                "ability_scores": r"ability|scores?|standard array|point buy|roll"}
SKILL_PREFIX = (f"Use the D&D character skill in .agents/skills/{SKILL_NAME}/ "
                "(start by reading its SKILL.md and follow it). ")


SCRIPTS = ("save_character.py", "dnd_api.py", "calculate_character_data.py", "revise_character_notes.py", "character_interview.py",
           "field_questions.py", "fill_base_sheet.py", "store_upload.py")


def workspace_files(workspace):
    """Player-visible files the agent has written so far, outside the installed skill."""
    files = {}
    for path in sorted(workspace.rglob("*")):
        rel = path.relative_to(workspace)
        if path.is_file() and rel.parts[:1] != (".agents",):
            files[str(rel)] = path.stat().st_size
    return files


def scenario_turns(name):
    if name == "vague":
        return [{"player": "Make me a level 5 ranger.", "ask": None}]
    turns = json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))
    return [{"player": t["player"], "ask": t["expected"].get("next_question"), "expected": t["expected"]}
            for t in turns]


# ---------------------------------------------------------------- inference checks
# Pass/fail checks on what the agent actually did and saved. The expected answers stay in
# tests/fixtures and never enter the player workspace.

STATE_KEYS = {"name": "name", "species": "species", "class": "cls", "subclass": "sub",
              "level": "level", "background": "bg"}
SHEET_SUFFIXES = (".pdf", ".docx")


def find_companion(workspace, expected):
    """The JSON of the character being played: older characters stay in the folder after a rename.

    With no JSON under the expected name, return the last saved one so its errors are shown."""
    found = sorted((workspace / "output/character_notes/.json").glob("*.json"),
                   key=lambda path: (path.stat().st_mtime_ns, path.name))
    name = expected.get("name") or "Unnamed Character"
    named = [path for path in found if path.stem.casefold().startswith(name.casefold())]
    return (named or found or [None])[-1]


def find_notes(workspace):
    return sorted((workspace / "output/character_notes").glob("*.md"))


def same(actual, expected):
    if isinstance(expected, str) and isinstance(actual, str):
        return actual.strip().casefold() == expected.casefold()
    return actual == expected


def state_errors(companion, expected):
    """Compare the saved companion JSON with the fixture's expected character state."""
    errors = []
    for field, key in STATE_KEYS.items():
        if field in expected and not same(companion.get(key), expected[field]):
            errors.append(f"{key}: expected {expected[field]!r}, saved {companion.get(key)!r}")
    if "weapon" in expected:
        names = [str(row[0]) for row in companion.get("attacks") or [] if isinstance(row, list) and row]
        weapon = expected["weapon"]
        if weapon is None and any(w in n.casefold() for n in names for w in ("longbow", "shortsword")):
            errors.append(f"attacks: weapon should be open, saved {names}")
        if weapon is not None and not any(weapon.casefold() in n.casefold() for n in names):
            errors.append(f"attacks: expected {weapon!r}, saved {names}")
    for group in ("cantrips", "prepared", "unprepared"):
        if group in expected:
            errors += list_errors(group, companion.get(group) or [], expected[group])
    if "scores" in expected and companion.get("scores") != expected["scores"]:
        errors.append(f"scores: expected {expected['scores']}, saved {companion.get('scores')}")
    if "dc" in expected and companion.get("dc") != expected["dc"]:
        errors.append(f"dc: expected {expected['dc']}, saved {companion.get('dc')}")
    if "attack" in expected:
        name, bonus, damage = expected["attack"]
        rows = [row for row in companion.get("attacks") or [] if name.casefold() in str(row[0]).casefold()]
        if not any(row[1] == bonus and str(row[2]).casefold().startswith(damage) for row in rows):
            errors.append(f"attacks: expected {expected['attack']}, saved {rows}")
    return errors


def list_errors(label, actual, expected):
    actual = {str(item).casefold() for item in actual}
    missing = [item for item in expected if item.casefold() not in actual]
    extra = sorted(actual - {item.casefold() for item in expected})
    return ([f"{label}: missing {', '.join(missing)}"] if missing else []) + (
        [f"{label}: unexpected {', '.join(extra)}"] if extra else [])


def notes_errors(text, expected):
    """Every chosen spell needs its own heading in the notes."""
    headings = {title.strip().casefold() for title in re.findall(r"^#{3,6} (.+)$", text, re.MULTILINE)}
    spells = [name for group in ("cantrips", "prepared", "unprepared") for name in expected.get(group, [])]
    return [name for name in spells if name.casefold() not in headings]


def sheet_errors(path, expected):
    """Read the spell names from a Default Modern PDF, which shows cantrips and prepared spells only."""
    import pymupdf
    with pymupdf.open(path) as document:
        shown = [widget.field_value for page in document for widget in page.widgets() or []
                 if re.fullmatch(r"spell_\d+_name", widget.field_name or "") and widget.field_value]
    return list_errors("sheet spells", shown, expected["cantrips"] + expected["prepared"])


def check(name, passed, detail="", required=True):
    return {"check": name, "passed": bool(passed), "required": required, "detail": detail}


def turn_checks(turn, result, workspace):
    checks = []
    if turn.get("ask"):
        checks.append(check(f"asks about {turn['ask']}", result.get("asked_expected"),
                            "; ".join(result.get("question_text", []))[:300]))
    sheets = [f for f in result.get("workspace_files", {}) if f.endswith(SHEET_SUFFIXES)]
    expected = turn.get("expected")
    if expected and expected.get("sheet"):
        pdfs = sorted((workspace / f for f in sheets if f.endswith(".pdf")), key=lambda path: path.stat().st_mtime_ns)
        checks.append(check("draft PDF made", pdfs, ", ".join(sheets) or "no sheet"))
        if pdfs:
            errors = sheet_errors(pdfs[-1], expected)
            checks.append(check("sheet shows every cantrip and prepared spell", not errors, "; ".join(errors)))
    else:
        checks.append(check("no sheet before the player asks", not sheets, ", ".join(sheets)))
    if expected:
        companion = find_companion(workspace, expected)
        notes = find_notes(workspace)
        checks.append(check("running notes saved once named", bool(notes) and companion is not None,
                            ", ".join(str(n.relative_to(workspace)) for n in notes) or "no notes or companion"))
        if companion is not None:
            try:
                errors = state_errors(json.loads(companion.read_text(encoding="utf-8")), expected)
            except (json.JSONDecodeError, OSError) as error:
                errors = [f"unreadable companion: {error}"]
            checks.append(check("saved state matches the conversation", not errors, "; ".join(errors)))
        if expected.get("cantrips"):
            name = (expected.get("name") or "Unnamed Character").casefold()
            texts = [path.read_text(encoding="utf-8") for path in notes if path.stem.casefold().startswith(name)]
            missing = notes_errors(texts[-1], expected) if texts else ["no notes for this character"]
            checks.append(check("notes list every spell", not missing, ", ".join(missing)))
    return checks


def run_checks(run):
    """Whole-conversation checks for steps the skill requires at least once."""
    turns = run["turns"]
    scripts = {}
    for turn in turns:
        for script, count in turn.get("scripts_run", {}).items():
            scripts[script] = scripts.get(script, 0) + count
    checks = []
    if run["scenario"] != "vague":
        # Saving the notes calculates too.
        used = {script: scripts[script] for script in ("save_character.py", "calculate_character_data.py") if script in scripts}
        checks.append(check("calculation step ran", used, str(used or "0 runs")))
        checks.append(check("rules looked up with dnd_api.py", scripts.get("dnd_api.py"),
                            f"{scripts.get('dnd_api.py', 0)} runs", required=False))
    checks.append(check("offers suggestions", any(t["offers_suggestions"] for t in turns), required=False))
    return checks


def reply_metrics(text, ask=None):
    text = text or ""
    questions = [q.strip() for q in QUESTION.findall(text) if len(q.strip()) > 3]
    cues = sorted({m.group(0).lower() for m in SUGGESTION.finditer(text)})
    items = len(LIST_ITEM.findall(text))
    result = {"reply_chars": len(text), "questions": len(questions), "question_text": questions,
              "suggestion_cues": cues, "list_items": items,
              "offers_suggestions": bool(cues) or items >= 2}
    if ask:
        result["expected_ask"] = ask
        # A question like "Which of these appeals to you?" counts when the options it refers to
        # (the text just before it) name the expected topic.
        pattern = EXPECTED_ASK.get(ask, re.escape(ask))
        contexts = []
        for q in questions:
            at = text.find(q)
            contexts.append(text[max(0, at - 800):at + len(q)] if at >= 0 else q)
        result["asked_expected"] = any(re.search(pattern, c, re.IGNORECASE) for c in contexts)
    return result


def skill_path(value, workspace):
    if not value:
        return None
    path = Path(value)
    path = (workspace / path).resolve() if not path.is_absolute() else path.resolve()
    skill = (workspace / ".agents/skills" / SKILL_NAME).resolve()
    return path.relative_to(skill) if skill in path.parents else None


def result_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(part.get("text", "") for part in content if isinstance(part, dict))
    return ""


def parse_claude(lines, workspace):
    """Pull timing, skill reads and the reply out of `claude -p --output-format stream-json`."""
    calls, reads, outside, final, init, scripts = {}, [], [], {}, {}, {}
    for line in lines:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        kind = event.get("type")
        if kind == "system" and event.get("subtype") == "init":
            init = {k: event.get(k) for k in ("session_id", "model", "tools", "skills", "plugins")}
        elif kind == "assistant":
            for part in event.get("message", {}).get("content", []):
                if part.get("type") == "tool_use":
                    calls[part["id"]] = part
        elif kind == "user":
            content = event.get("message", {}).get("content", [])
            for part in content if isinstance(content, list) else []:
                if part.get("type") != "tool_result" or part.get("tool_use_id") not in calls:
                    continue
                call = calls[part["tool_use_id"]]
                tool, data = call.get("name"), call.get("input", {})
                returned = len(result_text(part.get("content")).encode())
                if tool == "Read":
                    path = skill_path(data.get("file_path"), workspace)
                    if path:
                        reads.append({"tool": tool, "file": str(path), "returned_bytes": returned})
                    elif data.get("file_path") and workspace.resolve() not in (
                            workspace / data["file_path"]).resolve().parents:
                        outside.append(data["file_path"])
                elif tool == "Bash":
                    command = data.get("command", "")
                    for script in SCRIPTS:
                        if script in command:
                            scripts[script] = scripts.get(script, 0) + 1
                    for token in shlex.split(command, posix=True) if command.count("'") % 2 == 0 else []:
                        path = skill_path(token, workspace)
                        if path and path.suffix in (".md", ".json"):
                            reads.append({"tool": "Bash", "file": str(path), "returned_bytes": returned})
        elif kind == "result":
            final = event
    usage = final.get("usage") or {}
    return {
        "session_id": final.get("session_id") or init.get("session_id"),
        "model": init.get("model"),
        "init_skills": init.get("skills"),
        "init_plugins": init.get("plugins"),
        "reply": final.get("result"),
        "is_error": final.get("is_error", not final),
        "duration_ms": final.get("duration_ms"),
        "duration_api_ms": final.get("duration_api_ms"),
        "num_turns": final.get("num_turns"),
        "cost_usd": final.get("total_cost_usd"),
        "input_tokens": sum(usage.get(k, 0) or 0 for k in (
            "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")),
        "output_tokens": usage.get("output_tokens"),
        "tool_calls": len(calls),
        "skill_reads": reads,
        "skill_files_read": sorted({r["file"] for r in reads}),
        "skill_bytes_read": sum(r["returned_bytes"] for r in reads),
        "reads_outside_workspace": outside,
        "scripts_run": scripts,
        "permission_denials": [
            {"tool": d.get("tool_name"), "input": str(d.get("tool_input"))[:300]}
            for d in final.get("permission_denials") or []],
    }


# File commands a player-facing agent needs inside its temp workspace. Anything else is denied,
# and a denied call marks the run as blocked by the harness rather than failed by the skill.
ALLOWED_BASH = tuple(f"Bash({tool}:*)" for tool in (
    "python3", "python", "mkdir", "cp", "mv", "ls", "cat", "head", "tail", "sed", "grep", "find", "wc",
    "diff", "cmp", "touch", "cd", "echo", "printf", "test", "sort", "jq"))


def find_cli(name):
    """Look on PATH, then in CLAUDE_BIN and the installer's default ~/.local/bin."""
    for candidate in (os.environ.get("CLAUDE_BIN"), shutil.which(name), Path.home() / ".local/bin" / name):
        if candidate and Path(candidate).is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def claude_command(prompt, model, session, binary="claude"):
    command = [binary, "-p", prompt, "--output-format", "stream-json", "--verbose",
               "--model", model, "--setting-sources", "project", "--disable-slash-commands",
               "--strict-mcp-config", "--permission-mode", "acceptEdits",
               "--allowedTools", "Read", "Glob", "Grep", "Write", "Edit", *ALLOWED_BASH,
               "--disallowedTools", "WebFetch", "WebSearch", "Task", "Agent"]
    return command + (["--resume", session] if session else [])


def run_turn(command, workspace, log, timeout):
    start = time.perf_counter()
    with log.open("w") as out, (log.with_suffix(".stderr")).open("w") as err:
        process = subprocess.Popen(command, cwd=workspace, stdin=subprocess.DEVNULL, stdout=out,
                                   stderr=err, start_new_session=True)
        try:
            process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
            return time.perf_counter() - start, True, process.returncode
        except BaseException:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
            raise
    return time.perf_counter() - start, False, process.returncode


def live_run(info, scenario, index, args, folder, checkpoint, scratch):
    # The player workspace lives outside the repository so the agent cannot find the
    # source skill, CLAUDE.md or AGENTS.md by walking up from its working directory.
    name = f"{info['label']}-{scenario}-{index + 1}"
    workspace = Path(tempfile.mkdtemp(prefix=name + "-", dir=scratch))
    shutil.copytree(info["skill_dir"], workspace / ".agents/skills" / SKILL_NAME)
    run = {"scenario": scenario, "turns": [], "status": "pending"}
    session = None
    for number, turn in enumerate(scenario_turns(scenario), 1):
        prompt = (SKILL_PREFIX if number == 1 else "") + turn["player"]
        print(f"  {info['ref']} {scenario} run {index + 1} turn {number} started", flush=True)
        log = folder / f"{name}-turn{number}.jsonl"
        seconds, timed_out, code = run_turn(claude_command(prompt, args.model, session, args.cli),
                                            workspace, log, args.timeout)
        result = parse_claude(log.read_text().splitlines(), workspace)
        result["workspace_files"] = workspace_files(workspace)
        result.update(turn=number, player=turn["player"], wall_seconds=seconds,
                      timed_out=timed_out, exit_code=code, **reply_metrics(result["reply"], turn["ask"]))
        result["checks"] = turn_checks(turn, result, workspace)
        run["turns"].append(result)
        checkpoint()
        print(f"  turn {number}: {seconds:.1f}s, {result['questions']} questions, "
              f"suggestions={result['offers_suggestions']}, skill bytes read={result['skill_bytes_read']}, "
              f"checks {sum(c['passed'] for c in result['checks'])}/{len(result['checks'])}",
              flush=True)
        if result["reads_outside_workspace"]:
            print(f"  WARNING: read outside the player workspace: {result['reads_outside_workspace']}",
                  file=sys.stderr, flush=True)
        session = result["session_id"]
        if timed_out or code or result["is_error"] or not session:
            run["status"] = "failed"
            run["error"] = "timeout" if timed_out else f"exit {code}: {(result['reply'] or '')[:200]} (see {log})"
            print(f"  FAILED: {run['error']}", file=sys.stderr, flush=True)
            return run
    if (workspace / "output").is_dir():
        shutil.copytree(workspace / "output", folder / f"{name}-output")
    run["checks"] = run_checks(run)
    denied = [d for t in run["turns"] for d in t.get("permission_denials", [])]
    if denied:
        # The harness, not the skill, stopped the agent. The run says nothing about the skill.
        run["status"] = "blocked"
        run["failed_checks"] = [f"harness denied {len(denied)} tool call(s)"]
        print(f"  BLOCKED: harness denied {len(denied)} tool call(s): {denied[0]}", file=sys.stderr, flush=True)
        return run
    failed = [f"turn {t['turn']}: {c['check']}" for t in run["turns"] for c in t["checks"]
              if c["required"] and not c["passed"]]
    failed += [c["check"] for c in run["checks"] if c["required"] and not c["passed"]]
    run["failed_checks"] = failed
    run["status"] = "failed" if failed else "passed"
    if failed:
        print("  FAILED CHECKS: " + "; ".join(failed), file=sys.stderr, flush=True)
    return run


def summarize_live(runs):
    turns = [t for run in runs for t in run["turns"]]
    if not turns:
        return {}
    files = sorted({f for t in turns for f in t["skill_files_read"]})
    return {
        "runs": len(runs), "failed_runs": sum(r["status"] == "failed" for r in runs),
        "blocked_runs": sum(r["status"] == "blocked" for r in runs),
        "turns": len(turns),
        "wall_seconds_total": sum(t["wall_seconds"] for t in turns) / len(runs),
        "wall_seconds_per_turn": sum(t["wall_seconds"] for t in turns) / len(turns),
        "questions_per_turn": sum(t["questions"] for t in turns) / len(turns),
        "turns_with_suggestions": sum(t["offers_suggestions"] for t in turns),
        "asked_expected": [t.get("asked_expected") for t in turns if "expected_ask" in t],
        "skill_bytes_read_per_run": sum(t["skill_bytes_read"] for t in turns) / len(runs),
        "skill_files_read": files,
        "cost_usd": sum(t["cost_usd"] or 0 for t in turns),
        "tool_calls_per_turn": sum(t["tool_calls"] for t in turns) / len(turns),
        "reads_outside_workspace": sorted({f for t in turns for f in t["reads_outside_workspace"]}),
        "files_written": sorted({f for t in turns for f in t.get("workspace_files", {})}),
        "rule_lookups": sum(t.get("scripts_run", {}).get("dnd_api.py", 0) for t in turns),
        "calculator_runs": sum(t.get("scripts_run", {}).get("calculate_character_data.py", 0) for t in turns),
        "saves": sum(t.get("scripts_run", {}).get("save_character.py", 0) for t in turns),
        "turns_with_tool_calls": sum(t["tool_calls"] > 0 for t in turns),
        "required_checks": sum(c["required"] for c in all_checks(runs)),
        "required_checks_passed": sum(c["required"] and c["passed"] for c in all_checks(runs)),
        "failed_checks": [f for r in runs for f in r.get("failed_checks", [])],
    }


def all_checks(runs):
    return [c for r in runs for c in [*(c for t in r["turns"] for c in t.get("checks", [])), *r.get("checks", [])]]


# ---------------------------------------------------------------- report

def save(report, destination):
    temp = destination.with_suffix(".tmp")
    temp.write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
    temp.replace(destination)


def table(report):
    refs = list(report["refs"])
    rows = [("Commit", lambda r: r["commit"][:7] + ("+dirty" if r.get("dirty") else "")),
            ("Source", lambda r: r["source"]),
            ("ZIP bytes", lambda r: f"{r['zip_bytes']:,}"),
            ("Committed ZIP matches source", lambda r: {True: "yes", False: "NO", None: "n/a"}[
                r.get("dist_matches_source")]),
            ("Files in ZIP", lambda r: r["static"]["files"]),
            ("SKILL.md bytes", lambda r: f"{r['static']['skill_md_bytes']:,}"),
            ("SKILL.md est. tokens", lambda r: f"{r['static']['skill_md_est_tokens']:,}"),
            ("All .md bytes", lambda r: f"{r['static']['instruction_md_bytes']:,}"),
            ("Instruction files reachable from SKILL.md", lambda r: len(r["static"]["reachable_files"])),
            ("Instruction bytes reachable from SKILL.md", lambda r: f"{r['static']['reachable_bytes']:,}"),
            ("Broken links", lambda r: len(r["static"]["broken_links"]))]
    for scenario in report.get("settings", {}).get("scenarios", []):
        key = f"live_{scenario}"
        rows.append((f"{scenario}: failed runs", lambda r, k=key: f"{r[k]['failed_runs']}/{r[k]['runs']}"))
        rows.append((f"{scenario}: blocked by harness", lambda r, k=key: f"{r[k].get('blocked_runs', 0)}/{r[k]['runs']}"))
        rows.append((f"{scenario}: required checks passed",
                     lambda r, k=key: f"{r[k]['required_checks_passed']}/{r[k]['required_checks']}"))
        rows.append((f"{scenario}: reads outside workspace", lambda r, k=key: len(r[k]["reads_outside_workspace"])))
        rows += [
            (f"{scenario}: seconds per run", lambda r, k=key: f"{r[k]['wall_seconds_total']:.1f}" if r.get(k) else "-"),
            (f"{scenario}: questions per turn", lambda r, k=key: f"{r[k]['questions_per_turn']:.2f}" if r.get(k) else "-"),
            (f"{scenario}: turns offering suggestions", lambda r, k=key: f"{r[k]['turns_with_suggestions']}/{r[k]['turns']}" if r.get(k) else "-"),
            (f"{scenario}: skill bytes read per run", lambda r, k=key: f"{r[k]['skill_bytes_read_per_run']:,.0f}" if r.get(k) else "-"),
            (f"{scenario}: skill files read", lambda r, k=key: len(r[k]["skill_files_read"]) if r.get(k) else "-"),
            (f"{scenario}: turns using tools", lambda r, k=key: f"{r[k]['turns_with_tool_calls']}/{r[k]['turns']}"),
            (f"{scenario}: rule lookups (dnd_api.py)", lambda r, k=key: r[k]["rule_lookups"]),
            (f"{scenario}: calculator runs", lambda r, k=key: r[k]["calculator_runs"]),
            (f"{scenario}: save_character.py runs", lambda r, k=key: r[k]["saves"]),
            (f"{scenario}: files written", lambda r, k=key: ", ".join(r[k]["files_written"]) or "none"),
        ]
    lines = ["| Metric | " + " | ".join(refs) + " |", "| --- |" + " ---: |" * len(refs)]
    for title, get in rows:
        cells = []
        for ref in refs:
            try:
                cells.append(str(get(report["refs"][ref])))
            except (KeyError, TypeError):
                cells.append("-")
        lines.append(f"| {title} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def versions_table(report):
    lines = ["| Ref | Version | Commit | Skill source | ZIP SHA-256 |", "| --- | --- | --- | --- | --- |"]
    for ref, info in report["refs"].items():
        if "error" in info:
            lines.append(f"| {ref} | error: {info['error']} | | | |")
            continue
        source = "committed dist/ ZIP" if info["source"] == "dist" else (
            "ZIP built from working tree" if ref == WORKTREE else "ZIP rebuilt from the ref's release_skill.py")
        name = ref + (f" (branch {info['branch']})" if info.get("branch") else "")
        lines.append(f"| {name} | {info.get('version', '')} | `{info['commit'][:10]}` | {source} | "
                     f"`{info['zip_sha256'][:12]}` |")
    return "\n".join(lines)


def turn_details(report):
    out = []
    for ref, info in report["refs"].items():
        for scenario in report["settings"].get("scenarios", []):
            for index, run in enumerate(info.get(f"runs_{scenario}", []), 1):
                out.append(f"### {ref} · {scenario} · run {index} ({run['status']})\n")
                for item in run.get("checks", []):
                    out.append(f"- {'PASS' if item['passed'] else ('FAIL' if item['required'] else 'warn')} "
                               f"{item['check']} {item['detail']}".rstrip())
                out.append("")
                for turn in run["turns"]:
                    out.append(f"**Turn {turn['turn']}** · {turn['wall_seconds']:.1f} s · "
                               f"{turn['questions']} questions · suggestions: {turn['offers_suggestions']} · "
                               f"skill files: {', '.join(turn['skill_files_read']) or 'none'} · "
                               f"tool calls: {turn['tool_calls']} · scripts: {turn.get('scripts_run') or 'none'} · "
                               f"files in workspace: {', '.join(turn.get('workspace_files', {})) or 'none'}\n")
                    for item in turn.get("checks", []):
                        out.append(f"- {'PASS' if item['passed'] else ('FAIL' if item['required'] else 'warn')} "
                                   f"{item['check']}" + (f": {item['detail']}" if item["detail"] and not item["passed"] else ""))
                    out.append("")
                    out.append("> Player: " + turn["player"] + "\n")
                    out.append("\n".join("> " + line for line in (turn["reply"] or "").splitlines()) + "\n")
    return "\n".join(out)


def markdown(report):
    settings = report["settings"]
    lines = [f"# Distributed skill performance · {report['started'][:16].replace('T', ' ')} UTC", "",
             "## Versions", "", versions_table(report), "",
             f"Harness: {settings.get('live') or 'none (static only)'}"
             + (f" {settings.get('harness_version', '')} · model `{settings['model']}` · "
                f"{settings['repeat']} run(s) per scenario · {settings['timeout']} s turn timeout" if settings.get("live") else ""),
             f"Platform: {report.get('platform')} · Python {report.get('python')}", "",
             "## Metrics", "", table(report), ""]
    details = turn_details(report)
    if details:
        lines += ["## Transcripts", "", details]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ref", action="append", help=f"Git ref or {WORKTREE}; repeat. Default: v0.3.0 and {WORKTREE}")
    parser.add_argument("--source", choices=("dist", "build"), default="dist",
                        help="Committed dist ZIP (default) or rebuild from the ref's own release_skill.py")
    parser.add_argument("--live", choices=("claude",), help="Run the scripted conversation through this harness")
    parser.add_argument("--model", help="Model passed to the harness. Required with --live")
    parser.add_argument("--scenario", action="append", choices=SCENARIOS, help="Live scenarios. Default: all")
    parser.add_argument("--repeat", type=int, default=1, help="Live runs per ref and scenario")
    parser.add_argument("--timeout", type=int, default=600, help="Seconds per live turn")
    parser.add_argument("--keep", action="store_true", help="Keep extracted skills next to the report")
    args = parser.parse_args(argv)
    if args.live and not args.model:
        parser.error("--live needs an explicit --model")
    if args.repeat < 1 or args.timeout < 1:
        parser.error("--repeat and --timeout must be positive")
    args.cli = find_cli(args.live) if args.live else None
    if args.live and not args.cli:
        parser.error(f"{args.live} CLI not found on PATH or in ~/.local/bin; set CLAUDE_BIN=/path/to/claude")
    refs = list(dict.fromkeys(args.ref or DEFAULT_REFS))
    scenarios = (args.scenario or list(SCENARIOS)) if args.live else []

    now = datetime.now(timezone.utc)
    REPORTS.mkdir(parents=True, exist_ok=True)
    destination = REPORTS / f"dist-{now:%Y%m%dT%H%M%S%fZ}.json"
    folder = destination.with_suffix("")
    while True:  # Tests started together can get the same timestamp. Never share a report.
        try:
            folder.mkdir()
            break
        except FileExistsError:
            now += timedelta(microseconds=1)
            destination = REPORTS / f"dist-{now:%Y%m%dT%H%M%S%fZ}.json"
            folder = destination.with_suffix("")
    report = {"started": now.isoformat(), "settings": {
        "source": args.source, "live": args.live, "model": args.model, "scenarios": scenarios,
        "repeat": args.repeat, "timeout": args.timeout}, "refs": {},
        "platform": platform.platform(), "python": platform.python_version()}
    if args.cli:
        version = subprocess.run([args.cli, "--version"], capture_output=True, text=True)
        report["settings"]["harness_version"] = version.stdout.strip()
    status = 0
    with tempfile.TemporaryDirectory(prefix="dnd-dist-perf-") as temp:
        work = Path(temp)
        for ref in refs:
            print(f"== {ref}", flush=True)
            try:
                info = materialize(ref, args.source, work)
            except (ValueError, OSError, subprocess.CalledProcessError) as error:
                print(f"FAIL {ref}: {error}", file=sys.stderr)
                report["refs"][ref] = {"error": str(error)}
                status = 1
                continue
            info["label"] = re.sub(r"[^\w.-]", "_", ref)
            info["static"] = static_metrics(info["skill_dir"])
            report["refs"][ref] = info
            save(report, destination)
            for scenario in scenarios:
                folder.mkdir(exist_ok=True)
                runs = info.setdefault(f"runs_{scenario}", [])
                for index in range(args.repeat):
                    try:
                        runs.append(live_run(info, scenario, index, args, folder,
                                             lambda: save(report, destination), work))
                    except KeyboardInterrupt:
                        save(report, destination)
                        raise
                    status |= runs[-1]["status"] != "passed"
                info[f"live_{scenario}"] = summarize_live(runs)
                save(report, destination)
            if args.keep:
                kept = folder / "skills" / info["label"]
                shutil.copytree(info["skill_dir"], kept)
                info["skill_dir"] = kept
    report["finished"] = datetime.now(timezone.utc).isoformat()
    save(report, destination)
    summary = destination.with_suffix(".md")
    summary.write_text(markdown(report), encoding="utf-8")
    print()
    print(versions_table(report))
    print()
    print(table(report))
    print()
    print(destination)
    print(summary)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
