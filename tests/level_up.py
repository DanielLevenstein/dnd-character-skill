"""Gaston's level 8 to 9 update from the red handwriting on his printed sheet (Daniel, 2026-12-16).

Three steps, kept apart so a failure says which one broke:

1. Read the marks. Live: a vision model on Ollama lists every handwritten mark (read_marks_ollama),
   one enlarged area at a time, subtracting the print of the level 8 sheet (tests/sheet_marks.py).
   The marks are found by comparing with the previous sheet, not by ink color. Scripted: the answer key in tests/fixtures/existing_sheets/gaston-level-9-marks.json.
   score_marks() compares a reading with the answer key: missed, misread and extra marks.
2. Apply them (apply_marks). Handwritten values win; values that follow from the new proficiency
   bonus are recalculated and listed as "calculated, not on the sheet". Tentative marks and questions
   change nothing and go to model_notes. Spell text comes from the API, never from a model.
3. Compare the result with the expected level 9 record (compare_with_expected).

Used by tests/e2e_handwriting.py, tests/e2e_level_up.py and tests/test_level_up.py (scripted, unit tests).
"""

import base64
import copy
import json
import re
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/create-dnd-character-sheets/scripts"))

from fill_base_sheet import SKILLS  # noqa: E402

SHEETS = ROOT / "tests/fixtures/existing_sheets"
LEVEL_8 = ROOT / "tests/fixtures/character_notes/v1/gaston.md"
EXPECTED = SHEETS / "gaston-level-9-expected.md"
ANSWER_KEY = SHEETS / "gaston-level-9-marks.json"
BEFORE = [SHEETS / "gaston-level-8/page-1.png", SHEETS / "gaston-level-8/page-2.png"]
# The same 22 marks in two inks: red so people can see what is tested, pencil so the reader can't rely on
# color. v2 marks are larger and clear of borders (v1, gaston-level-9-handwritten/, stays as it was).
VARIANTS = {"red": "gaston-level-9-handwritten-v2", "pencil": "gaston-level-9-pencil-v2"}
# The hard example (Daniel, 2026-12-16): v1, the same 22 marks smaller and running over box borders and
# print, as real players often write. Kept for later; not part of the default run (--ink hard).
HARD = {"hard": "gaston-level-9-handwritten"}
MARKED = {ink: [SHEETS / folder / "page-1.png", SHEETS / folder / "page-2.png"]
          for ink, folder in {**VARIANTS, **HARD}.items()}
# Gaston's sheet is Default Modern, printed from this form; its fields say where each box is.
MODERN_FORM = ROOT / ".agents/skills/create-dnd-character-sheets/assets/templates/dnd-5e-2024-character-sheet-fillable.pdf"
FIXTURE_DPI = 150  # tests/build_handwritten_fixture.py renders the pages at 150 dpi
PAGES = MARKED["red"]

KINDS = ["change", "add", "remove", "tentative", "question", "note"]
FIELDS = ["level", "xp", "hp_max", "hp_current", "hit_dice_total", "hit_dice_spent", "proficiency_bonus",
          "attack_bonus", "class_feature", "ability_score", "spell_save_dc", "spell_attack_bonus",
          "spell_slots", "prepared_spell", "equipment", "gp", "sp", "cp", "other"]
# Record keys a correct update must match exactly.
COMPARED = ["level", "xp", "pb", "hp", "current_hp", "hd_spent", "hit_dice_total", "hit_dice_remaining",
            "init", "passive", "save_mods", "skill_mods", "attacks", "dc", "attack", "slots", "slots_used",
            "prepared", "prepared_limit", "gp", "sp", "cp", "scores"]


def norm(text):
    """Compare readings loosely: case, spaces, punctuation and a leading + don't matter."""
    return re.sub(r"[^a-z0-9?]+", "", str(text).casefold().replace("feet", "ft"))


def score_marks(found, key):
    """Return {"missed": [...], "misread": [...], "extra": [...]} comparing a reading with the key."""
    unused = list(found)
    missed, misread = [], []
    for mark in key:
        same = [m for m in unused if m.get("kind") == mark["kind"] and m.get("field") == mark["field"]
                and (not mark["item"] or norm(mark["item"]) in norm(m.get("item", "")) + norm(m.get("new", "")))]
        if not same:
            missed.append(mark)
            continue
        hit = next((m for m in same if norm(m.get("new", "")) == norm(mark["new"])
                    or (mark["kind"] in ("note", "question") and norm(mark["new"])[:12] in norm(m.get("new", "")))), None)
        if hit is None:
            misread.append({"expected": mark, "read": same[0]})
            unused.remove(same[0])
        else:
            unused.remove(hit)
    return {k: v for k, v in (("missed", missed), ("misread", misread), ("extra", unused)) if v}


def _int(text):
    return int(re.sub(r"[^\d-]", "", str(text)))


def _has_int(text):
    return bool(re.search(r"\d", str(text or "")))


def _signed(value):
    return f"{value:+d}"


def apply_marks(data, note, marks, *, spell_markdown, prepared_limit):
    """Apply a reading of the marks to the level 8 record. Returns (data, note, changes).

    spell_markdown(name) returns the API's Markdown entry for a spell; prepared_limit(cls, level)
    the class table's prepared spell count. changes lists (what, old, new, source)."""
    data, changes = copy.deepcopy(data), []

    def change(key, new, source="handwriting"):
        if data.get(key) != new:
            changes.append((key, data.get(key), new, source))
            data[key] = new

    by_field = {}
    numeric = {"level", "xp", "hp_max", "hp_current", "hit_dice_spent", "gp", "sp", "cp", "proficiency_bonus",
               "spell_save_dc", "spell_attack_bonus", "attack_bonus", "hit_dice_total"}
    for mark in marks:
        # A reading with no number where one is needed (an empty slot, a struck value with nothing
        # written) changes nothing; spell slot marks also need the slot level.
        if mark["kind"] in ("change", "add") and mark["field"] in numeric | {"spell_slots"} and not _has_int(mark.get("new")):
            continue
        if mark["field"] == "spell_slots" and not _has_int(mark.get("item")):
            continue
        by_field.setdefault((mark["kind"], mark["field"]), []).append(mark)
    get = lambda kind, field: by_field.get((kind, field), [])  # noqa: E731

    levels = set()
    for mark in get("change", "level"):
        value = str(mark["new"]).strip()
        if not re.fullmatch(r"[0-9]{1,2}", value) or not 1 <= int(value) <= 20:
            raise ValueError(f"Invalid character level {value!r}, check the Level box")
        levels.add(int(value))
    if len(levels) > 1:
        raise ValueError(f"Conflicting character levels {sorted(levels)}")

    for field, key in (("level", "level"), ("xp", "xp"), ("hp_max", "hp"), ("hp_current", "current_hp"),
                       ("hit_dice_spent", "hd_spent"), ("gp", "gp"), ("sp", "sp"), ("cp", "cp")):
        for mark in get("change", field):
            change(key, _int(mark["new"]))
    for mark in get("change", "hit_dice_total"):
        change("hit_dice_total", mark["new"].strip())

    # The proficiency bonus moves everything that adds it; the player rewrote only some of it.
    old_pb = data["pb"]
    for mark in get("change", "proficiency_bonus"):
        change("pb", _int(mark["new"]))
    delta = data["pb"] - old_pb
    if delta:
        saves = {int(d) for d in str(data.get("saves") or "")}
        change("save_mods", [m + delta if i in saves else m for i, m in enumerate(data["save_mods"])], "calculated")
        trained = {re.sub(r"[^a-z]+", "_", s.lower()) for s in data.get("skills") or []}
        expert = {re.sub(r"[^a-z]+", "_", s.lower()) for s in data.get("expertise") or []}
        change("skill_mods", [m + delta * (2 if s in expert else 1 if s in trained else 0)
                              for s, m in zip(SKILLS, data["skill_mods"], strict=True)], "calculated")
        if "alert" in str(data.get("feat", "")).casefold():
            change("init", data["init"] + delta, "calculated")
        if "perception" in trained:
            change("passive", data["passive"] + delta, "calculated")
        change("dc", data["dc"] + delta, "calculated")
        change("attack", data["attack"] + delta, "calculated")
        # Every attack row on the sheet is a proficient one (weapons, cantrip, natural weapon).
        change("attacks", [[row[0], _signed(_int(row[1]) + delta), *row[2:]] for row in data["attacks"]], "calculated")
    for mark in get("change", "spell_save_dc"):
        change("dc", _int(mark["new"]))
    for mark in get("change", "spell_attack_bonus"):
        change("attack", _int(mark["new"]))
    for mark in get("change", "attack_bonus"):
        rows = [list(row) for row in data["attacks"]]
        for row in rows:
            if norm(mark["item"]).startswith(norm(row[0])[:8]) or norm(row[0]).startswith(norm(mark["item"])[:8]):
                row[1] = _signed(_int(mark["new"]))
                break
        change("attacks", rows)

    total = _int(re.match(r"\d+", data["hit_dice_total"])[0])
    change("hit_dice_remaining", f"{total - data['hd_spent']}{data['hd']}", "calculated")

    slots = list(data.get("slots") or [])
    for kind in ("remove", "change", "add"):
        for mark in get(kind, "spell_slots"):
            level = _int(mark["item"])
            if not 1 <= level <= 9:
                raise ValueError(f"Invalid spell slot level {level}")
            slots += [0] * (level - len(slots))
            slots[level - 1] = 0 if kind == "remove" else _int(mark["new"])
    if slots != data.get("slots"):
        change("slots", slots)
        change("slots_used", [0] * len(slots), "calculated")
        pact = next((i for i in range(len(slots), 0, -1) if slots[i - 1]), None)
        if pact:
            change("class_text", re.sub(r"(two|\d+) level \d slots", rf"\1 level {pact} slots", data["class_text"]),
                   "calculated")

    for mark in get("add", "class_feature"):
        name = re.sub(r"\s*\(.*", "", mark["new"]).strip()
        text = data["class_text"]
        if "invocation" in mark["new"].casefold():
            text = re.sub(r"Eldritch Invocations \((\d+)\): ([^.]*)",
                          lambda m: f"Eldritch Invocations ({int(m[1]) + 1}): {m[2]}, {name}", text, count=1)
        else:
            text = f"{text.rstrip()} {name}."
        change("class_text", text)
        data.setdefault("model_notes", []).append(
            {"about": name, "note": "Written by hand at level 9; look up its text in the Player's Handbook (2024)."})

    for mark in get("add", "prepared_spell"):
        name = mark["item"].strip()
        if name not in data["prepared"]:
            change("prepared", [*data["prepared"], name])
            note = note.replace("\n## Full Backstory", "\n" + spell_markdown(name).rstrip() + "\n\n## Full Backstory", 1)
    limit = prepared_limit(data["cls"], data["level"])
    if limit is not None:
        change("prepared_limit", limit, "class table")

    gear = data["gear"]
    for mark in get("remove", "equipment"):
        words = [w for w in re.split(r"[\s.]+", mark["item"]) if w]
        pattern = r",?\s*" + r"[\s.]*".join(re.escape(w) for w in words)
        gear = re.sub(pattern, "", gear, count=1, flags=re.I)
    added = [m["new"].strip() for m in get("add", "equipment")]
    if added:
        gear = gear.rstrip(". ") + ", " + ", ".join(added) + "."
    change("gear", gear)

    for mark in get("tentative", "ability_score") + get("question", "other"):
        about = mark.get("item") or mark["field"]
        data.setdefault("model_notes", []).append({"about": about, "note": f'Open at level 9: "{mark["new"]}".'})
        changes.append((about, None, None, "no change: " + mark["kind"]))
    return data, note, changes


def compare_with_expected(data, expected):
    """Return a list of differences on COMPARED keys plus the entries that must survive."""
    problems = [f"{key}: expected {expected.get(key)!r}, got {data.get(key)!r}"
                for key in COMPARED if data.get(key) != expected.get(key)]
    gear = norm(data["gear"])
    for item in ("Ring of Swimming", "silk rope", "thermol cube", "flask of fire breathing"):
        if norm(item) not in gear:
            problems.append(f"gear: {item} missing")
    if norm("15 ft. of rope") in gear:
        problems.append("gear: the struck rope is still there")
    for entry in ("Contact Patron", "Gift of the Depths", "level 5 slots"):
        if entry not in data["class_text"]:
            problems.append(f"class_text: {entry} missing")
    for entry in ("Love Bites",):
        if entry not in data["feat"]:
            problems.append(f"feat: {entry} lost")
    return problems


MARK_PROPERTIES = {"location": {"type": "string"}, "kind": {"enum": KINDS}, "field": {"enum": FIELDS},
                   "item": {"type": "string"}, "old": {"type": "string"}, "new": {"type": "string"}}
MARK_GUIDE = (
    "kind: change (a printed value struck through by hand with a replacement written beside or below "
    "it), add (something new written by hand, often after a '+'; the item is the words after the '+'), "
    "remove (printed text struck with no replacement), tentative (a value with a question mark), "
    "question (a note asking something), note (any other writing). "
    "field: one of the listed names; attack_bonus for a weapon row, class_feature, prepared_spell, "
    "equipment, spell_slots with item = the slot level, ability_score with item = the ability, other. "
    "item: the weapon, feature, spell, item or ability name, else empty. old: the printed value that is "
    "struck, else empty. new: exactly what is handwritten (for a prepared spell, its level). Copy what "
    "is written. Do no arithmetic and fill in nothing that isn't handwritten.")


ABILITIES = ["strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"]


def box_for_field(name, rect):
    """The Box for one form field of the Modern sheet, or None for a field no mark in the key changes."""
    from sheet_marks import Box
    simple = {"level": ("level", "Level"), "experience_points": ("xp", "XP"),
              "hit_points_max": ("hp_max", "Hit Points, maximum"), "hit_points_current": ("hp_current", "Hit Points, current"),
              "hit_dice_total": ("hit_dice_total", "Hit Dice, max"), "hit_dice_spent": ("hit_dice_spent", "Hit Dice, spent"),
              "proficiency_bonus": ("proficiency_bonus", "Proficiency Bonus"),
              "spell_save_dc": ("spell_save_dc", "Spell Save DC"), "spell_attack_bonus": ("spell_attack_bonus", "Spell Attack Bonus"),
              "class_features": ("class_feature", "Class Features"), "subclass_features": ("class_feature", "Class Features"),
              "equipment": ("equipment", "Equipment"), "coins_gp": ("gp", "Coins, GP"), "coins_sp": ("sp", "Coins, SP"),
              "coins_cp": ("cp", "Coins, CP")}
    if name in simple:
        field, label = simple[name]
        return Box(field, "", label, rect)
    if m := re.fullmatch(r"attack_(\d+)_\w+", name):
        return Box("attack_bonus", "", f"Weapons & Damage Cantrips, row {m[1]}", rect, m[1])
    if m := re.fullmatch(r"spell_slots_(\d)_\w+", name):
        return Box("spell_slots", m[1], f"Spell Slots, Level {m[1]}", rect)
    if m := re.fullmatch(r"spell_(\d\d)_\w+", name):
        return Box("prepared_spell", "", f"Spells, row {int(m[1])}", rect, m[1])
    if m := re.fullmatch(rf"({'|'.join(ABILITIES)})_(score|modifier)", name):
        return Box("ability_score", m[1].capitalize(), m[1].capitalize(), rect)
    if name.startswith("attuned_item_"):
        return Box("equipment", "", "Equipment (attuned items)", rect)
    return None


def page_boxes(form=MODERN_FORM, dpi=FIXTURE_DPI):
    """[[Box, ...] per page] for a sheet printed from form at dpi."""
    import pymupdf
    scale = dpi / 72
    pages = []
    with pymupdf.open(form) as doc:
        for page in doc:
            boxes = []
            for widget in page.widgets():
                rect = tuple(round(v * scale) for v in widget.rect)
                if box := box_for_field(widget.field_name, rect):
                    boxes.append(box)
            pages.append(boxes)
    return pages


def ollama_chat(url, model, prompt, images, schema, *, timeout=600):
    """One /api/chat call with base64 images and a JSON schema; returns the parsed answer.

    An answer that isn't valid JSON (a small model that repeats itself until num_predict cuts it off)
    is asked once more; if it is still broken, ValueError carries the text."""
    content = ""
    for attempt in range(2):
        content = _chat_once(url, model, prompt if not attempt else prompt + "\nList each mark once; at most 6 marks.",
                             images, schema, timeout=timeout)
        try:
            return content, json.loads(content)
        except json.JSONDecodeError:
            continue
    raise ValueError(f"not valid JSON after a retry: {content[:200]!r}")


def _chat_once(url, model, prompt, images, schema, *, timeout=600):
    payload = {"model": model, "stream": False, "format": schema,
               "messages": [{"role": "user", "content": prompt, "images": images}],
               "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 1024}}
    request = Request(url.rstrip("/") + "/api/chat", data=json.dumps(payload).encode("utf-8"),
                      headers={"Content-Type": "application/json"}, method="POST")
    try:
        with build_opener(ProxyHandler({})).open(request, timeout=timeout) as response:
            envelope = json.loads(response.read())
    except HTTPError as error:
        raise RuntimeError(f"Ollama returned HTTP {error.code}: {error.read().decode('utf-8', 'replace')[:300]}") from error
    except (URLError, TimeoutError) as error:
        raise RuntimeError(f"Could not reach Ollama at {url}: {error}") from error
    return envelope["message"]["content"]


def png64(image):
    from io import BytesIO
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def read_marks_ollama(url, model, *, timeout=180, log=None, reader="compare", pages=None, before=None,
                      crops_dir=None, cache=None):
    """Ask a vision model on a local Ollama to list every handwritten mark.

    reader="compare" (default): transcribe only changed ink and use the previous record for print.
    reader="paired": the areas that differ from the previous sheet (any ink), one call per
    area, with the same area before the marks beside it. Falls back to tone contrast for a page that doesn't
    line up with the previous sheet.
    reader="contrast": as for a photo that doesn't line up: areas found by tone contrast against the
    page (sheet_marks.contrast_regions), no before image and no box layout.
    reader="tiles": every overlapping tile of the page.
    crops_dir keeps the images sent to the model; cache (a folder) reuses an answer when the same model
    gets the same images and prompt again.
    reader="pages": the first version, both whole pages in one call (kept to compare).
    """
    pages = pages or PAGES
    before = before or BEFORE
    if reader == "pages":
        return read_whole_pages(url, model, pages, timeout=timeout, log=log)
    import time
    from PIL import Image
    import hashlib
    from sheet_marks import contrast_regions, crops, regions, tiles
    for folder in (crops_dir, cache):
        if folder:
            Path(folder).mkdir(parents=True, exist_ok=True)
    layout = page_boxes() if reader in ("compare", "paired") else None
    if reader == "compare":
        from fill_base_sheet import load_notes
        from sheet_marks import changed_mask, isolate_writing, lines_up
        previous, previous_note = load_notes(LEVEL_8)
    marks = []
    if log:  # written as each area is read, so a crash or timeout keeps what was read
        Path(log).write_text(f"model: {model}\nreader: {reader}\n\n", encoding="utf-8")

    def note(line):
        if log:
            with open(log, "a", encoding="utf-8") as handle:
                handle.write(line + "\n")

    for number, (path, old_path) in enumerate(zip(pages, before), 1):
        image = Image.open(path)
        old = Image.open(old_path) if old_path and Path(old_path).exists() else None
        boxes = layout[number - 1] if layout else None
        if reader == "tiles":
            areas = tiles(image, number)
        elif reader == "contrast":
            old, areas = None, contrast_regions(image, number)
        else:
            areas = regions(image, old, number, boxes)
        mask = changed_mask(old, image) if reader == "compare" and lines_up(old, image) else None
        for index, area in enumerate(areas, 1):
            target = area.target
            if mask is not None:
                now, strikes = isolate_writing(mask, area)
                then = None
                label = target.label if target else "margin"
                prompt = (f"Transcribe the handwriting in the {label} on page {number}. "
                          "Copy only visible characters. Return an empty list if unreadable. "
                          "One string per line, in reading order. Do not explain or add labels.")
                if target and target.field == "hit_dice_total":
                    prompt += " The value is dice notation, a count followed by d and the die size."
                elif target and target.field == "level":
                    prompt += " Read the single character level (one or two digits)."
                elif target and target.field == "prepared_spell":
                    prompt += " Include both the level digit on the left and the spell name."
                elif target and target.field not in ("equipment", "class_feature"):
                    prompt += " This is a single numeric value. Preserve any trailing question mark."
                schema = {"type": "object", "properties": {"lines": {"type": "array", "items": {"type": "string"}}},
                          "required": ["lines"], "additionalProperties": False}
            else:
                now, then = crops(image, old, area)
                prompt = area_prompt(number, outlined=bool(area.pixels), compared=bool(then), target=target)
                schema = mark_schema(target)
            images = [png64(im) for im in (now, then) if im is not None]
            started = time.monotonic()
            where = f"page {number} area {index}/{len(areas)} {area.box}" + (f" [{target.label}]" if target else "")
            if crops_dir and now is not None:
                now.save(Path(crops_dir) / f"page{number}-area{index:02d}-now.png")
                if then:
                    then.save(Path(crops_dir) / f"page{number}-area{index:02d}-before.png")
            digest = hashlib.sha256((model + prompt + json.dumps(schema) + "".join(images)).encode()).hexdigest()[:24]
            cached = Path(cache) / f"{digest}.json" if cache else None
            if not images:  # strike only, nothing to transcribe
                content, answer = '{"lines":[]}', {"lines": []}
            elif cached and cached.exists():
                content = cached.read_text(encoding="utf-8")
                answer, where = json.loads(content), where + " (cached)"
            else:
                try:
                    content, answer = ollama_chat(url, model, prompt, images, schema, timeout=timeout)
                except ValueError as error:  # one unreadable answer loses one area, not the whole copy
                    note(f"{where}: SKIPPED, {error}")
                    print(f"  {where}: skipped ({error})", file=sys.stderr, flush=True)
                    continue
            note(f"{where}: {content}")
            found = answer.get("marks", [])
            if mask is not None:
                try:
                    found = interpret_writing(area, answer["lines"], strikes, previous, previous_note)
                except ValueError as error:
                    note(f"{where}: {error}, retrying original crop")
                    cached = None  # The retry uses a different image and prompt.
                    print(f"  {where}: {error}, retrying original crop", file=sys.stderr, flush=True)
                    original = image.crop(area.padded(image.size, pad=6))
                    original = original.resize((original.width * 6, original.height * 6), Image.LANCZOS)
                    if crops_dir:
                        original.save(Path(crops_dir) / f"page{number}-area{index:02d}-retry.png")
                    try:
                        content, answer = ollama_chat(
                            url, model, prompt + " Ignore printed and crossed-out values.",
                            [png64(original)], schema, timeout=timeout)
                        note(f"{where} retry: {content}")
                        found = interpret_writing(area, answer["lines"], strikes, previous, previous_note)
                    except ValueError as retry_error:
                        note(f"{where}: SKIPPED, {retry_error}")
                        print(f"  {where}: skipped ({retry_error})", file=sys.stderr, flush=True)
                        continue
            elif target:  # the box decides the field; the model only reads what is written
                found = [{**m, "field": target.field, "item": target.item or m.get("item", ""),
                          "location": target.label} for m in found]
            if cached and images and not cached.exists():
                cached.write_text(content, encoding="utf-8")
            found = [m for m in found if (m.get("new") or m.get("old") or "").strip()]
            for mark in found:  # a short value with a question mark is never a change
                new = str(mark.get("new", "")).strip()
                if new.endswith("?") and len(new) <= 6 and mark.get("kind") not in ("question", "note"):
                    mark["kind"] = "tentative"
            print(f"  {where}: {len(found)} mark(s), {time.monotonic() - started:.0f}s", file=sys.stderr, flush=True)
            marks += [{"page": number, **m} for m in found]
    marks = unique_marks(marks)
    note("\n" + json.dumps(marks, indent=2))
    return marks


def struck_equipment(data, note, strikes):
    """Match strokes to word centers on the original print, including wrapped items."""
    from tempfile import TemporaryDirectory
    import pymupdf
    from fill_base_sheet import base_for, fill, values_from_notes

    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "output/character_sheets/drafts/Previous_1.pdf"
        fill(base_for(data), values_from_notes(data, note), path, casting=True)
        with pymupdf.open(path) as doc:
            words = doc[1].get_text("words")
    scale = FIXTURE_DPI / 72
    crossed = []
    for left, top, right, bottom, word, *_ in words:
        x, y = (left + right) * scale / 2, (top + bottom) * scale / 2
        if any(a <= x <= c and b - 4 <= y <= d + 4 for a, b, c, d in strikes):
            crossed.append(word)
    items = [item.strip() for item in " ".join(crossed).strip(",. ").split(",")]
    gear = {norm(item): item.strip() for item in data["gear"].rstrip(".").split(",")}
    if not all(norm(item) in gear for item in items):
        raise ValueError(f"Unresolved equipment strike through {crossed!r}")
    return [gear[norm(item)] for item in items]


def interpret_writing(area, lines, strikes, data, note):
    """Use the printed box and stroke geometry for meaning. Only transcription comes from OCR."""
    target = area.target
    field = target.field if target else "other"
    location = target.label if target else "margin"
    lines = [line.strip() for line in lines if line.strip()]

    def mark(kind, new, item="", old=""):
        return dict(location=location, field=field, kind=kind, item=item, old=str(old), new=new)

    if field == "other":
        return [mark("question" if line.endswith("?") else "note", line) for line in lines]
    if field in ("equipment", "class_feature"):
        removed = struck_equipment(data, note, strikes) if field == "equipment" and strikes else []
        result = [mark("remove", "", item, item) for item in removed]
        for line in lines:
            text = line.lstrip("+ ").strip()
            if text:
                result.append(mark("add", text, text.split(" (")[0]))
        return result
    text = " ".join(lines)
    if field == "prepared_spell":
        match = re.fullmatch(r"([1-9])\s*(.+)", text)
        if not match:
            raise ValueError(f"Expected a spell level and name in {location}, read {text!r}")
        return [mark("add", match[1], match[2].strip())]
    text = re.sub(r"\s+", "", text)
    if field == "level" and not re.fullmatch(r"(?:[1-9]|1[0-9]|20)", text):
        raise ValueError(f"Invalid {location} reading {text!r}")
    if field == "hit_dice_total" and not re.fullmatch(r"[1-9]\d*[dD][1-9]\d*", text):
        raise ValueError(f"Invalid {location} reading {text!r}")
    if field == "spell_slots":
        level = int(target.item)
        old = data["slots"][level - 1] if level <= len(data["slots"]) else 0
        if strikes and not text and old:
            return [mark("remove", "", target.item, old)]
        return [mark("change" if old else "add", text, target.item, old or "")] if text else []
    if not text:
        return []
    item = target.item
    if field == "attack_bonus":
        item, old = data["attacks"][int(target.group) - 1][:2]
    elif field == "ability_score":
        old = data["scores"][ABILITIES.index(item.lower())]
    else:
        key = {"hp_max": "hp", "hp_current": "current_hp", "hit_dice_spent": "hd_spent",
               "proficiency_bonus": "pb", "spell_save_dc": "dc", "spell_attack_bonus": "attack"}.get(field, field)
        old = data[key]
    pattern = r"\d+[dD]\d+" if field == "hit_dice_total" else r"[+-]?\d+"
    if not re.fullmatch(pattern, text.removesuffix("?")):
        raise ValueError(f"Invalid {location} reading {text!r}")
    return [mark("tentative" if text.endswith("?") else "change", text, item, old)]


def mark_schema(target=None):
    """JSON schema for one area's answer. For a known box the field (and a fixed item) are given."""
    properties = dict(MARK_PROPERTIES)
    if target:
        properties["field"] = {"enum": [target.field]}
        if target.item:
            properties["item"] = {"enum": [target.item]}
    return {"type": "object", "required": ["marks"], "additionalProperties": False, "properties": {"marks": {
        "type": "array", "items": {"type": "object", "additionalProperties": False,
                                   "required": list(properties), "properties": properties}}}}


def area_prompt(page, *, outlined, compared, target=None):
    text = (f"Image 1 is part of page {page} of a printed D&D 5e character sheet (2024 layout) that the player "
            "has marked up by hand, in pen or pencil of any color. ")
    if compared:
        text += ("Image 2 is the same part of the sheet as it was printed, before the player wrote on it. "
                 "Everything in image 1 that is not in image 2 is a handwritten mark: writing, and lines crossing "
                 "out printed values. Everything that is in both is print, not a mark. ")
    else:
        text += "Typed print is the sheet itself, not a mark. "
    if target:
        return text + (f"The marks inside the blue outline belong to the sheet's \"{target.label}\" box: written in it, "
                       "over it or beside it. Read only those; marks outside the outline are read separately. "
                       "Use the print to tell which printed value a line strikes.\n"
                       f"List each handwritten mark. For each give: location \"{target.label}\"; {MARK_GUIDE}")
    if outlined:
        text += ("Read only the marks inside the blue box; marks outside it are read separately. "
                 "Use the print to tell which box a mark belongs to and which printed value a line strikes. ")
    else:
        text += "If this part has no handwriting, return no marks. "
    return text + ("\nList each handwritten mark. For each give: location (the printed label of the box it is "
                   f"in, or 'top margin', 'bottom margin', 'beside BOX'); {MARK_GUIDE}")


def unique_marks(marks):
    """Drop a mark another area already reported (crops and tiles overlap, so one mark can show up twice)."""
    seen, kept = set(), []
    for mark in marks:
        key = (mark.get("field"), norm(mark.get("item", "")), norm(mark.get("new", "")) or norm(mark.get("old", "")))
        if key in seen:
            continue
        seen.add(key)
        kept.append(mark)
    return kept


def read_whole_pages(url, model, pages, *, timeout=600, log=None):
    schema = {"type": "object", "required": ["marks"], "additionalProperties": False, "properties": {"marks": {
        "type": "array", "items": {"type": "object", "additionalProperties": False,
                                   "required": ["page", *MARK_PROPERTIES],
                                   "properties": {"page": {"type": "integer"}, **MARK_PROPERTIES}}}}}
    prompt = (
        "These are the two pages of a printed D&D 5e character sheet (2024 layout). The player marked it up "
        "by hand. List every handwritten mark, and nothing that is printed.\n"
        f"For each mark give: page (1 or 2); location (the box or margin); {MARK_GUIDE}")
    images = [base64.b64encode(Path(page).read_bytes()).decode("ascii") for page in pages]
    content, answer = ollama_chat(url, model, prompt, images, schema, timeout=timeout)
    if log:
        Path(log).write_text(f"model: {model}\nreader: pages\n\n{content}\n", encoding="utf-8")
    return answer["marks"]


def answer_key():
    return json.loads(ANSWER_KEY.read_text(encoding="utf-8"))["marks"]
