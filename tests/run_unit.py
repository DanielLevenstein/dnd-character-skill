"""Run only model-free tests. Fail accidental network and local model calls."""
from pathlib import Path
import sys
import unittest


def guard(event, args):
    if event == "socket.connect":
        raise RuntimeError("Unit tests cannot open network connections")
    if event in {"subprocess.Popen", "os.exec", "os.posix_spawn"}:
        if Path(args[0]).name in {"claude", "codex", "ollama", "llama-cli", "llama-completion", "llama-server"}:
            raise RuntimeError("Unit tests cannot launch model clients")


if __name__ == "__main__":
    sys.addaudithook(guard)
    tests = Path(__file__).resolve().parent
    unittest.main(module=None, argv=[sys.argv[0], "discover", "-s", str(tests / "unit"),
                                     "-t", str(tests), *sys.argv[1:]])
