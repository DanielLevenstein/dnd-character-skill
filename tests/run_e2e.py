"""Run the installed ZIP offline or through a local agent. Never use a production player folder."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import platform
import random
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

import pymupdf as pdf

from e2e.agent import LocalAgent
from e2e.bob import Blocked, Failure, State, attachment, edit_gold, edit_hp
from e2e.checks import Journey, check_sheet, digest, inventory, require, trace_gaps
from offline_release import ROOT, SKILL, verify_candidate


def install(area, evidence):
    candidate = area / "candidate"
    with (evidence / "build.log").open("w") as log:
        result = subprocess.run([sys.executable, str(ROOT / "release_skill.py"), "--dist-dir", str(candidate)],
                                cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    if result.returncode:
        raise Blocked("Candidate build failed. See build.log.")
    verify_candidate(candidate)
    package = candidate / (SKILL.name + ".zip")
    installed = area / ".agents/skills" / SKILL.name
    return package, installed


def exercise(args, area, evidence, report):
    package, installed = install(area, evidence)
    report.update(zip_sha256=digest(package), skill_sha256=digest(installed / "SKILL.md"))
    home = area / "home"
    home.mkdir()
    skill = home / ".codex/skills" / SKILL.name
    skill.parent.mkdir(parents=True)
    installed.rename(skill)
    for path in skill.rglob("*"):
        if path.is_file():
            path.chmod(0o444)
    original = inventory(skill)
    report["installed_guide"] = str(skill / "SKILL.md")
    project = area / "player"
    project.mkdir()
    source = area / "attachment/img.pdf"
    attachment(source)
    check_sheet(source, State())
    source.chmod(0o444)
    journey = Journey(project, source, args.format)
    if not args.live:
        from e2e.offline import run_offline
        run_offline(skill, journey, evidence, report, player_edits(args.seed))
        require(inventory(skill) == original, "Installed skill was modified")
        return
    agent = LocalAgent(home, project, args.model, args.timeout, args.context)
    for binary in ("codex", "ollama"):
        report[binary] = subprocess.run([binary, "--version"], env=agent.env, cwd=home,
                                        capture_output=True, text=True, timeout=10).stdout.strip()
    with agent.session():
        play(args, agent, journey, skill, original, evidence, report)


def player_edits(seed):
    rng = random.Random(seed)
    return State(9 if seed is None else rng.choice([6, 8, 11, 13]),
                    7 if seed is None else rng.choice([3, 5, 8, 10]), True)


def play(args, agent, journey, skill, original, evidence, report):
    source, project = journey.source, journey.root
    changed = player_edits(args.seed)
    fmt = "Modern PDF" if args.format == "pdf" else "Word character sheet"
    invoke = ("Use $create-dnd-character-sheets." if args.discovery else
              f"Read and use the installed skill at {skill / 'SKILL.md'}. Use tools to complete the request.")
    turns = [
        (f"{invoke} My character is in {source}. "
         f"Use this as my character. Make me a {fmt} I can download. Keep my current stats and gear.",
         State()),
        ("Add 50 feet of hempen rope and send me the updated sheet.", changed),
        (f"{invoke} Add a lantern to Bob's gear and send me the updated sheet.",
         State(changed.hp, changed.gold, True, True)),
    ]
    for turn, (prompt, state) in enumerate(turns, 1):
        stage = evidence / f"turn-{turn}"
        stage.mkdir()
        report["turn"] = turn
        if turn == 2:
            edit_hp(journey.latest, changed.hp)
            edit_gold(journey.notes, changed.gold)
            check_sheet(journey.latest, State(changed.hp))
            journey.unchanged()
        before = inventory(project)
        (stage / "before.json").write_text(json.dumps(before, indent=2))
        print(f"Turn {turn}: {prompt}", flush=True)
        try:
            reply, commands, samples = agent.turn(prompt, stage, restart=turn == 3)
        finally:
            after = journey.unchanged()
            require(inventory(skill) == original, "Installed skill was modified")
            (stage / "after.json").write_text(json.dumps(after, indent=2))
        report["sessions"].append(agent.thread)
        if turn == 3:
            require(agent.thread != report["sessions"][0], "Restart reused the original session")
        if turn in (1, 3):
            guide = (skill / "SKILL.md").read_text()
            if not any(str(skill / "SKILL.md") in c["command"]
                       and guide[:100] in c.get("aggregated_output", "") for c in commands):
                report["open"].append(f"Turn {turn}: no proof the host loaded the installed guide")
                if before == after and not commands:
                    raise Blocked("Agent replied without successful tool calls or file changes. "
                                  "Could not verify skill activation.")
        draft = journey.check(reply, state, stage)
        gaps = trace_gaps(samples, commands, draft, turn == 1)
        report["open"].extend(f"Turn {turn}: {gap}" for gap in gaps)
        shutil.copyfile(draft, stage / draft.name)
        for path in (journey.notes, journey.notes.parent / "drafts" / (draft.stem + ".md")):
            shutil.copyfile(path, stage / path.name)
        report["checked"].append({"link": draft.name, "expected": asdict(state)})
        print(f"Verified {draft.name}", flush=True)
    if report["open"]:
        raise Blocked("; ".join(report["open"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Use Codex CLI and Ollama for the player turns")
    parser.add_argument("--discovery", action="store_true",
                        help="Invoke by skill name alone instead of pointing to the installed SKILL.md")
    parser.add_argument("--format", choices=("pdf", "docx"), default="pdf")
    parser.add_argument("--model", default="qwen2.5:7b")
    parser.add_argument("--context", type=int, default=32768)
    parser.add_argument("--timeout", type=int, default=300, help="seconds per turn")
    parser.add_argument("--seed", type=int, help="Vary HP and gold reproducibly")
    args = parser.parse_args()
    if not args.live and (args.discovery or args.format != "pdf"):
        parser.error("--discovery and Word output require --live")
    if args.context <= 0 or args.timeout <= 0 or args.model.startswith("-"):
        parser.error("Supply a positive timeout and a local model name")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    report = dict(commit=commit, host="Codex CLI + local Ollama" if args.live else "Offline packaged scripts", python=platform.python_version(),
                  pymupdf=pdf.VersionBind, options=vars(args), sessions=[], checked=[], open=[])
    destination = ROOT / "output/test/e2e" / (time.strftime("%Y%m%d-%H%M%S") + f"-{time.time_ns()}")
    with TemporaryDirectory(prefix="bob-evidence-") as tmp:
        evidence = Path(tmp)
        try:
            with TemporaryDirectory(prefix="bob-project-") as work:
                exercise(args, Path(work).resolve(), evidence, report)
            reason = "Live Bob journey completed" if args.live else "Packaged PDF workflow passed offline. Chat behavior untested."
            result, code = "PASS", 0
        except Failure as exc:
            result, reason, code = "FAIL", str(exc), 1
        except (OSError, Blocked, ValueError, subprocess.SubprocessError) as exc:
            result, reason, code = "BLOCKED", str(exc), 2
        report.update(result=result, reason=reason)
        (evidence / "report.json").write_text(json.dumps(report, indent=2))
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(evidence, destination)
        print(f"{result} {reason}\nEvidence: {destination}")
        return code


if __name__ == "__main__":
    raise SystemExit(main())
