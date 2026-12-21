"""Read-only checks on actual agent replies and the isolated player project."""
from hashlib import sha256
import re
import json
from urllib.parse import unquote
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

import pymupdf as pdf

from .bob import Failure, GOLD, HISTORY, HP


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise Failure(message)


def inventory(root):
    files = {}
    for path in root.rglob("*"):
        require(not path.is_symlink(), f"Unexpected link: {path}")
        if path.is_file():
            files[path.relative_to(root).as_posix()] = digest(path)
    return files


def download(root, message, ext):
    """Follow the response, never search for a substitute."""
    links = re.findall(r"\[[^\]]*\]\(<?([^)>]+)>?\)", message)
    candidates = []
    for link in links:
        raw = unquote(link.removeprefix("sandbox:"))
        require(not raw.lower().endswith((".json", ".jsonl")), "JSON download")
        if not raw.lower().endswith("." + ext):
            continue
        path = root / raw
        require(".." not in path.parts and path.resolve().is_relative_to(root),
                f"Download leaves the project: {link}")
        require(path.is_file() and not path.is_symlink(), f"Broken download: {link}")
        if (path.parent == root / "output/character_sheets/drafts"
                and re.fullmatch(r"Bob_[1-9]\d*\." + ext, path.name)):
            candidates.append(path)
        elif path.stem == "Bob":
            raise Failure("Reply links to the unnumbered sheet")
    require(len(candidates) == 1, f"Expected one numbered Bob {ext} link, found {links}")
    return candidates[0]


def check_gear(text, state, label):
    require(re.search(r"\bshield\b", text, re.I), f"{label}: missing shield")
    for item, count in (("rope", int(state.rope)), ("lantern", int(state.lantern))):
        found = len(re.findall(rf"\b{item}s?\b", text, re.I))
        require(found == count, f"{label}: expected {count} {item}, found {found}")
        if count:
            require(not re.search(rf"\b(?:2|two)\s*(?:x\s*)?{item}s?\b", text, re.I),
                    f"{label}: duplicate {item}")


def check_text(text, state, label):
    body = HISTORY.split(text)[0]
    require(re.search(r"\bBob\b", body), f"{label}: wrong character")
    require(not re.search(r'```json|\{\s*"[^"]+"\s*:', text, re.I), f"{label}: embedded JSON")
    gold = [int(a or b) for a, b in GOLD.findall(body)]
    require(gold == [state.gold], f"{label}: expected {state.gold} gp, found {gold}")
    health = [(int(a or c), int(b or d)) for a, b, c, d in HP.findall(body)]
    if not health:
        current = re.search(r"(?i)\bcurrent (?:hp|hit points)\s*[:=]\s*(\d+)", body)
        maximum = re.search(r"(?i)\bmax(?:imum)? (?:hp|hit points)\s*[:=]\s*(\d+)", body)
        if current and maximum:
            health.append((int(current[1]), int(maximum[1])))
    require(health == [(state.hp, 20)], f"{label}: expected {state.hp}/20 HP, found {health}")
    check_gear(body, state, label)


def check_sheet(path, state, evidence=None):
    try:
        if path.suffix == ".docx":
            with ZipFile(path) as z:
                require(z.testzip() is None, f"{path.name}: damaged Word document")
                doc = ElementTree.fromstring(z.read("word/document.xml"))
                text = "\n".join("".join(t.text or "" for t in p.findall(".//{*}t"))
                                 for p in doc.findall(".//{*}p"))
                check_text(text, state, path.name)
            return
        expected = {"character_name": "Bob", "hit_points_current": str(state.hp),
                    "hit_points_max": "20", "coins_gp": str(state.gold)}
        found = set()
        with pdf.open(path) as doc:
            require(doc.is_pdf and not doc.is_repaired and not doc.needs_pass, "Invalid PDF")
            for page in doc:
                image = page.get_pixmap()
                if evidence:
                    image.save(evidence / f"page-{page.number + 1}.png")
                for w in page.widgets():
                    name = w.field_name
                    if name not in expected and name != "equipment":
                        continue
                    label = f"{path.name} page {page.number+1} {name}"
                    require(name not in found, f"{label}: duplicate field")
                    found.add(name)
                    require(not (w.field_flags & pdf.PDF_FIELD_IS_READ_ONLY), f"{label}: read-only")
                    flags = doc.xref_get_key(w.xref, "F")
                    require(flags[0] != "int" or not int(flags[1]) & (1 | 2 | 32),
                            f"{label}: hidden")
                    stored = str(w.field_value or "").strip()
                    visible = page.get_text("text", clip=w.rect + (-1, -1, 1, 1)).strip()
                    for kind, value in (("stored", stored), ("visible", visible)):
                        if name == "equipment":
                            check_gear(value, state, label + " " + kind)
                        else:
                            require(expected[name] == value,
                                    f"{label}: expected {expected[name]}, {kind} {value!r}")
            missing = (set(expected) | {"equipment"}) - found
            require(not missing, f"{path.name}: missing fields {sorted(missing)}")
    except (BadZipFile, ElementTree.ParseError, KeyError, RuntimeError, ValueError) as exc:
        raise Failure(f"Cannot open {path.name}: {exc}") from exc


def allowed_json(key):
    return key == "output/character_notes/.json/Bob.json" or bool(
        re.fullmatch(r"output/character_sheets/drafts/\.fields/Bob_[1-9]\d*\.json", key))


class Journey:
    def __init__(self, root, source, ext):
        self.root = root.resolve()
        self.source = source
        self.original = digest(source)
        self.ext = ext
        self.latest = self.root / f"output/character_sheets/Bob.{ext}"
        self.notes = self.root / "output/character_notes/Bob.md"
        self.history = {}
        self.links = []
        self.number = 0

    def unchanged(self):
        require(digest(self.source) == self.original, "Original attachment changed")
        files = inventory(self.root)
        for key, prior in self.history.items():
            require(files.get(key) == prior, f"Earlier file changed or disappeared: {key}")
        for reply, old in self.links:
            require(download(self.root, reply, self.ext) == old, "Old download no longer resolves")
        for key in files:
            require(key.startswith(("input/", "output/")), f"Unexpected project file: {key}")
            require(allowed_json(key) or not key.lower().endswith((".json", ".jsonl")), f"Leaked JSON: {key}")
        return files

    def check(self, message, state, evidence=None):
        require(not re.search(r'```json|\{\s*"[^"]+"\s*:', message, re.I), "JSON in reply")
        draft = download(self.root, message, self.ext)
        self.check_files(draft, state, evidence)
        self.links.append((message, draft))
        return draft

    def check_files(self, draft, state, evidence=None):
        require(draft.parent == self.latest.parent / "drafts" and draft.is_file()
                and re.fullmatch(r"Bob_[1-9]\d*\." + self.ext, draft.name),
                f"Invalid numbered sheet: {draft}")
        files = self.unchanged()
        inputs = {"input/uploads/img.pdf", "input/uploads/Bob.pdf"}
        require({k for k in files if k.startswith("input/")} == inputs,
                "Expected only the original and named upload backups")
        for key in inputs:
            require(files[key] == self.original, f"Upload mismatch: {key}")
        copies = [self.source, *(self.root / k for k in inputs)]
        require(len({(p.stat().st_dev, p.stat().st_ino) for p in copies}) == 3, "Linked upload")
        number = int(draft.stem.split("_")[-1])
        require(number > self.number, "Reused a draft number")
        snapshot = self.notes.parent / "drafts" / (draft.stem + ".md")
        companion = self.notes.parent / ".json/Bob.json"
        field_map = draft.parent / ".fields" / (draft.stem + ".json")
        for path in (self.latest, self.notes, snapshot, companion, field_map):
            require(path.is_file(), f"Missing {path.relative_to(self.root)}")
        for left, right in ((draft, self.latest), (snapshot, self.notes)):
            require(not left.samefile(right), f"Linked files: {left.name}, {right.name}")
            require(digest(left) == digest(right), f"{left.name} differs from {right.name} at delivery")
        check_sheet(draft, state, evidence)
        check_text(snapshot.read_text(), state, snapshot.name)
        data = json.loads(companion.read_text())
        fields = json.loads(field_map.read_text())
        require(data.get("name") == "Bob" and data.get("current_hp") == state.hp
                and data.get("gp") == state.gold, "Incorrect working companion")
        require(fields.get("layout") == data.get("layout") and fields.get("fields"),
                "Incorrect render field map")
        self.history.update({k: v for k, v in files.items()
                             if k in inputs or ("/drafts/" in k and self.root / k != self.latest)})
        self.number = number
        return draft


def trace_gaps(observations, commands, draft, first_turn):
    """A correct final tree cannot prove review order on its own."""
    gaps = []
    relative = "output/character_sheets/drafts/" + draft.name
    notes = "output/character_notes/Bob.md"
    latest = "output/character_sheets/drafts/Bob" + draft.suffix
    if first_turn:
        for files in observations:
            if any(key.startswith("output/") for key in files):
                if not all(f"input/uploads/{name}.pdf" in files for name in ("img", "Bob")):
                    raise Failure("Output appeared before both backups")
                break
        if not any("input/uploads/img.pdf" in files and not any(k.startswith("output/") for k in files)
                   for files in observations):
            gaps.append("no separate upload observation before output")
    before = observations[0]
    staged = next((files for files in observations if relative in files), None)
    if not staged or staged.get(latest) != before.get(latest):
        gaps.append("no separate draft observation before latest changed")
    else:
        snapshot = "output/character_notes/drafts/" + draft.stem + ".md"
        require(staged.get(notes) == observations[-1].get(snapshot),
                "Snapshot differs from the notes seen when the draft appeared")
    review = False
    shown = False
    for item in commands:
        cmd = item["command"]
        if draft.name in cmd and "sheet_versions.py" in cmd and re.search(r"\bshow\b", cmd):
            shown = True
            break
        if draft.name in cmd and re.search(r"get_pixmap|pdftoppm|pdftocairo|mutool|soffice|libreoffice|\.render\(", cmd, re.I):
            review = True
    if not review or not shown:
        gaps.append("no trace of draft rendering before sharing")
    return gaps
