"""Verify the tracked release, then exercise only the installed code in a fresh project."""
from hashlib import sha256
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZipFile

import pymupdf as pdf
from release_skill import ROOT, SKILL, TEMPLATES, package_skill


def verify_files(project, dist):
    archive = dist / (SKILL.name + ".zip")
    print(platform.platform(), sys.version, "PyMuPDF", pdf.__version__)
    print("SHA256", sha256(archive.read_bytes()).hexdigest())
    expected = project / "expected.zip"
    package_skill(expected)
    with ZipFile(archive) as actual, ZipFile(expected) as source:
        if actual.namelist() != source.namelist() or len(set(actual.namelist())) != len(actual.namelist()):
            raise ValueError("Unexpected package inventory")
        for name in actual.namelist():
            if actual.read(name) != source.read(name):
                raise ValueError(f"Different packaged bytes for {name}")
        print("Verified members", len(actual.namelist()))
        actual.extractall(project / ".agents/skills")
    folder = dist / "templates"
    christmas = folder / "Character Template Christmas.pdf"
    if christmas.read_bytes() != (TEMPLATES / "Character Template Christmas v1.pdf").read_bytes():
        raise ValueError("Wrong Christmas template")
    counts = {"Classic": 3, "Modern": 2}
    for layout, extra in (("Default", 0), ("Fancy", 4), ("Dynamic", 6)):
        sheets = [(folder / f"{base}-{layout}-Sheet.pdf", count) for base, count in counts.items()]
        if layout == "Default":
            sheets.append((christmas, 3))
        for path, count in sheets:
            with pdf.open(path) as doc:
                if doc.is_repaired or len(doc) != count + extra:
                    raise ValueError(f"Check pages in {path}")
                for page in doc:
                    if not list(page.widgets()) or page.get_pixmap().is_unicolor:
                        raise ValueError(f"Check {path} page {page.number + 1}")
                print(path.name, len(doc), "pages rendered")
    word = folder / "Extended-Character-Notes.docx"
    if word.read_bytes() != (TEMPLATES / "Character Notes Template v1.docx").read_bytes():
        raise ValueError("Wrong Word template")
    with ZipFile(word) as doc:
        if doc.testzip():
            raise ValueError("Broken DOCX")
        for name in doc.namelist():
            if name.endswith(".xml"):
                ElementTree.fromstring(doc.read(name))
        print(word.name, "validated")


def verify(project):
    verify_files(project, ROOT / "dist")
    shutil.copytree(ROOT / "tests", project / "tests", ignore=shutil.ignore_patterns("__pycache__"))
    for args in (["-m", "unittest", "discover", "-s", "tests"], ["tests/e2e_fixture_questions.py"]):
        subprocess.run([sys.executable, *args], cwd=project, check=True)


if __name__ == "__main__":
    with TemporaryDirectory(prefix="dnd-candidate-") as tmp:
        verify(Path(tmp))
