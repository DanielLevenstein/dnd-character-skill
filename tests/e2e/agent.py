"""Local Codex CLI + Ollama only. Use an empty home and an explicit session ID."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time
import uuid

from .bob import Blocked, Failure
from .checks import allowed_json, inventory


class LocalAgent:
    def __init__(self, home, project, model, timeout, context):
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:/-]*", model) or model.endswith("cloud"):
            raise Blocked("Choose an installed local model name.")
        self.home, self.project = home, project
        self.model, self.timeout = model, timeout
        self.context = context
        self.thread = None
        self.binary = shutil.which("codex")
        if not self.binary or not shutil.which("ollama"):
            raise Blocked("Install Codex CLI and Ollama for the live test.")
        self.env = {
            "PATH": str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"],
            "HOME": str(home), "CODEX_HOME": str(home / ".codex"),
            "TMPDIR": str(home / "scratch"), "PYTHONDONTWRITEBYTECODE": "1",
            "OLLAMA_HOST": "http://127.0.0.1:11434", "LANG": "en_US.UTF-8",
        }
        for key in ("CODEX_HOME", "TMPDIR"):
            Path(self.env[key]).mkdir(exist_ok=True)
        try:
            available = subprocess.run(["ollama", "show", model], env=self.env, cwd=home,
                                       capture_output=True, text=True, timeout=10)
        except subprocess.TimeoutExpired as exc:
            raise Blocked("Local Ollama did not answer.") from exc
        if available.returncode or "tools" not in available.stdout:
            raise Blocked(f"Need a running local Ollama with a tool-capable {model} already installed.")

    @contextmanager
    def session(self):
        # The Responses endpoint resets a warmed runner to the model default.
        # A unique local tag sets that default without changing the base model.
        tag = "bob-e2e-" + uuid.uuid4().hex + ":test"
        config = self.home / "Modelfile"
        config.write_text(f"FROM {self.model}\nPARAMETER num_ctx {self.context}\n")
        result = subprocess.run(["ollama", "create", tag, "-f", str(config)], cwd=self.home,
                                env=self.env, capture_output=True, text=True, timeout=60)
        if result.returncode:
            raise Blocked("Cannot configure local context: " + result.stderr[-300:])
        self.tag = tag
        try:
            yield self
        finally:
            subprocess.run(["ollama", "rm", tag], cwd=self.home, env=self.env,
                           capture_output=True, check=True, timeout=30)

    def turn(self, prompt, evidence, restart=False):
        if restart:
            self.thread = None
        command = [self.binary, "exec", "-c", 'model_provider="ollama"',
                   "-c", 'web_search="disabled"', "-c", "features.multi_agent=false",
                   "--model", self.tag, "-c", f"model_context_window={self.context}", "--sandbox", "workspace-write",
                   "--skip-git-repo-check", "--ignore-user-config", "--json",
                   "--cd", str(self.project)]
        if self.thread:
            command.extend(["resume", self.thread])
        command.append(prompt)
        (evidence / "prompt.txt").write_text(prompt)
        start = time.monotonic()
        with (evidence / "events.jsonl").open("w") as log, (evidence / "stderr.log").open("w") as err:
            proc = subprocess.Popen(command, cwd=self.project, env=self.env, stdin=subprocess.DEVNULL,
                                    stdout=log, stderr=err, start_new_session=True)
            try:
                samples = []
                with (evidence / "changes.jsonl").open("w") as changes:
                    while True:
                        done = proc.poll() is not None
                        try:
                            files = inventory(self.project)
                        except FileNotFoundError:
                            # Atomic saves can remove a temp file during the scan.
                            if done:
                                raise
                        else:
                            if not samples or files != samples[-1]:
                                samples.append(files)
                                changes.write(json.dumps({"elapsed": time.monotonic() - start,
                                                          "files": files}) + "\n")
                                changes.flush()
                                for path in files:
                                    if not allowed_json(path) and path.lower().endswith((".json", ".jsonl")):
                                        raise Failure(f"JSON in the player project: {path}")
                        if done:
                            break
                        if time.monotonic() - start > self.timeout:
                            raise subprocess.TimeoutExpired(command, self.timeout)
                        time.sleep(0.1)
            except BaseException as exc:
                if proc.poll() is None:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()
                if not isinstance(exc, subprocess.TimeoutExpired):
                    raise
                raise Blocked(f"Agent timed out after {self.timeout}s") from exc
        lines = (evidence / "events.jsonl").read_text().splitlines()
        reply, complete, errors, commands = "", False, [], []
        reported_thread = None
        for line in lines:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            kind = event.get("type")
            if kind == "thread.started":
                new = event["thread_id"]
                reported_thread = new
                if self.thread and self.thread != new:
                    raise Blocked("Host did not resume the same thread")
                self.thread = new
            if kind in {"turn.failed", "error"}:
                errors.append(str(event.get("message") or event.get("error")))
            if kind == "turn.completed":
                complete = True
            if kind == "item.completed":
                item = event.get("item", {})
                if item.get("type") == "agent_message":
                    reply = item["text"]
                if item.get("type") == "command_execution" and item.get("exit_code") == 0:
                    commands.append(item)
        (evidence / "reply.md").write_text(reply)
        if proc.returncode or not reported_thread or not complete or not reply:
            reason = errors[-1] if errors else (evidence / "stderr.log").read_text()[-500:]
            raise Blocked(f"Host did not complete a turn: {reason[:500]}")
        print(f"Live reply in {time.monotonic()-start:.1f}s, {len(commands)} successful commands", flush=True)
        return reply, commands, samples
