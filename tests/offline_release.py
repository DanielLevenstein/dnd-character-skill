"""Test a fresh release in isolation, without reading historical downloads."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/create-dnd-character-sheets"


def verify_candidate(candidate):
    templates = candidate / "templates"
    expected = {f"{base}-{layout}-Sheet.pdf" for base in ("Classic", "Modern")
                for layout in ("Default", "Dynamic", "Fancy")}
    expected.update({"Holiday-New-Year-Midnight-Chimes.pdf",
                     "Holiday-New-Year-Festivals.pdf", "Holiday-New-Year-New-Life.pdf"})
    actual = {path.name for path in templates.glob("*.pdf")}
    if actual != expected:
        raise ValueError(f"Unexpected or missing downloads: {actual ^ expected}")
    word_templates = {
        "Extended-Character-Notes.docx": "Character Notes Template v3.docx",
        "Extended-Character-Abilities.docx": "Appendix Template Extended v2.docx",
    }
    for download, source in word_templates.items():
        path = templates / download
        if path.read_bytes() != (SKILL / "assets/templates" / source).read_bytes():
            raise ValueError(f"Incorrect Word template for {download}")
        with ZipFile(path) as document:
            if document.testzip() or ElementTree.fromstring(document.read("word/document.xml")).find("{*}body") is None:
                raise ValueError(f"Invalid Word download: {download}")

    files = {"LICENSE.txt": ROOT / "LICENSE.txt", "SKILL.md": SKILL / "SKILL.md"}
    for folder in ("assets/examples", "assets/templates", "references", "scripts"):
        for path in (SKILL / folder).iterdir():
            if (path.is_file() and not path.name.startswith((".", "~$"))
                    and path.suffix in {".md", ".json", ".pdf", ".docx", ".py"}):
                files[str(path.relative_to(SKILL))] = path
    with ZipFile(candidate / f"{SKILL.name}.zip") as archive:
        if sorted(archive.namelist()) != sorted(f"{SKILL.name}/{name}" for name in files):
            raise ValueError("ZIP contents differ from the source inventory")
        for name, path in files.items():
            if archive.read(f"{SKILL.name}/{name}") != path.read_bytes():
                raise ValueError(f"ZIP differs from source: {name}")
        archive.extractall(candidate.parent / ".agents/skills")
    print(f"Verified {len(files)} ZIP entries and download inventory. Testing extracted skill.", flush=True)


def main():
    from e2e.bob import Failure, State, attachment
    from e2e.checks import Journey
    from e2e.offline import run_offline

    with tempfile.TemporaryDirectory(prefix="dnd-release-") as temp:
        work = Path(temp)
        candidate = work / "dist"
        subprocess.run([sys.executable, str(ROOT / "release_skill.py"), "--dist-dir", str(candidate)],
                       check=True, stdout=subprocess.DEVNULL)
        verify_candidate(candidate)
        shutil.copytree(ROOT / "tests", work / "tests", ignore=shutil.ignore_patterns("__pycache__"))
        evidence = Path("docs/bugs/evidence/new-light-fancy")
        shutil.copytree(ROOT / evidence, work / evidence)
        failed = []
        print("== Bob PDF versioning", flush=True)
        with tempfile.TemporaryDirectory(prefix="bob-release-") as folder:
            area = Path(folder).resolve()
            source = area / "attachment/img.pdf"
            attachment(source)
            source.chmod(0o444)
            (area / "player").mkdir()
            journey = Journey(area / "player", source, "pdf")
            try:
                run_offline(work / ".agents/skills" / SKILL.name, journey, area,
                            {"checked": []}, State(9, 7, True))
            except Failure as exc:
                print(f"Bob PDF versioning: {exc}", file=sys.stderr)
                failed.append("Bob PDF versioning")
        for name, command in [
            ("unit tests and blank downloads", ["tests/run_unit.py"]),
            ("Fixture population", ["tests/fixture_population.py"]),
            ("preset field questions", ["tests/fixture_questions.py"]),
        ]:
            print(f"== {name}", flush=True)
            if subprocess.run([sys.executable, *command], cwd=work).returncode:
                failed.append(name)
        if failed:
            print("Offline failures: " + ", ".join(failed), file=sys.stderr)
            return 1
        print("Offline candidate passed. No model behavior or live rule lookups tested.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
