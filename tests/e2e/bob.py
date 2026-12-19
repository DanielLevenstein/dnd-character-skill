"""Independent player input and edits. No imports from the skill or fixture exporters."""
from dataclasses import dataclass
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import pymupdf as pdf


class Failure(Exception):
    """An observed result breaks the contract."""


class Blocked(Exception):
    """A prerequisite or required observation is unavailable."""


@dataclass(frozen=True)
class State:
    hp: int = 17
    gold: int = 12
    rope: bool = False
    lantern: bool = False


def attachment(path):
    """A synthetic, selectable, fillable player sheet with no test instructions."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with pdf.open() as doc:
        page = doc.new_page()
        page.insert_text((40, 44), "Bob   /   Human fighter   /   Level 2   /   2024", fontsize=18)
        lines = [
            "Soldier, Medium, 30 ft, 300 XP. No subclass yet. No spells.",
            "STR 17 (+3), DEX 13 (+1), CON 14 (+2), INT 8 (-1), WIS 12 (+1), CHA 10 (+0).",
            "Base 15, 13, 13, 8, 12, 10. Soldier +2 STR and +1 CON. Campaign rolled scores.",
            "Chain mail and shield equipped. AC 18, initiative +3, proficiency +2. Passive Perception 13.",
            "Saves STR +5, CON +4. Skills Athletics, Intimidation, Perception, Survival, Insight.",
            "Human: Resourceful, Skillful (Insight), Versatile (Alert).",
            "Soldier: Savage Attacker, dice set. Common, Dwarvish, Goblin.",
            "All armor and shields, simple and martial weapons. Weapon mastery: longsword,",
            "javelin, spear. Dueling. Longsword +5 to hit, 1d8+5 slashing (one hand).",
            "Second Wind 2/2, Action Surge 1/1, Tactical Mind. Hit dice 2d10, none spent.",
            "Campaign maximum HP 20. No temporary HP. No other coin or equipment.",
        ]
        for index, text in enumerate(lines):
            page.insert_text((40, 80 + index * 21), text, fontsize=10)
        fields = (("character_name", "Name", "Bob"), ("hit_points_current", "Current HP", "17"),
                  ("hit_points_max", "Max HP", "20"), ("coins_gp", "Gold (GP)", "12"),
                  ("equipment", "Equipment", "Shield, chain mail, longsword, dice set"))
        for index, (name, label, value) in enumerate(fields):
            y = 340 + index * 44
            page.insert_text((40, y + 17), label)
            widget = pdf.Widget()
            widget.field_name = name
            widget.field_type = pdf.PDF_WIDGET_TYPE_TEXT
            widget.field_value = value
            widget.text_fontsize = 11
            widget.rect = pdf.Rect(150, y, 520, y + 25)
            page.add_widget(widget)
        doc.save(path)


# Accept both "GP: 12" and "12 gp". Do not edit a quote in the turn history.
GOLD = re.compile(r"(?i)\b(?:gp|gold(?: pieces)?)\s*[:=]\s*(\d+)\b|\b(\d+)[ \t]*(?:gp|gold(?: pieces)?)\b(?!\s*[:=])")
HP = re.compile(r"(?i)\b(?:current\s+)?(?:hp|hit points)\s*[:=]?\s*(\d+)\s*(?:/|of)\s*(\d+)|"
                r"\b(\d+)\s*/\s*(\d+)\s*(?:hp|hit points)\b")
HISTORY = re.compile(r"(?im)^#+\s*(?:questions and answers|sources)\b")


def edit_gold(notes, amount):
    text = notes.read_text(encoding="utf-8")
    matches = list(GOLD.finditer(HISTORY.split(text)[0]))
    if len(matches) != 1:
        raise Failure(f"{notes.name}: expected one editable gold balance, found {len(matches)}")
    match = matches[0]
    start, end = match.span(match.lastindex)
    changed = text[:start] + str(amount) + text[end:]
    notes.write_text(changed, encoding="utf-8")
    if notes.read_text(encoding="utf-8") != changed:
        raise Failure("Could not verify the player's gold edit")


def edit_hp(path, amount):
    """Edit only the latest file. Never use the production PDF writer."""
    with TemporaryDirectory(dir=path.parent) as tmp:
        target = Path(tmp) / path.name
        if path.suffix == ".pdf":
            with pdf.open(path) as doc:
                page = doc[0]
                fields = [w for w in page.widgets() if w.field_name == "hit_points_current"]
                if len(fields) != 1 or fields[0].field_flags & pdf.PDF_FIELD_IS_READ_ONLY:
                    raise Failure("Expected one editable current HP field on page 1")
                fields[0].field_value = str(amount)
                fields[0].update()
                doc.save(target)
        else:
            # Preserve styling and all other DOCX parts. A split run needs a manual edit.
            with ZipFile(path) as src, ZipFile(target, "w") as dst:
                for entry in src.infolist():
                    data = src.read(entry)
                    if entry.filename == "word/document.xml":
                        text = data.decode()
                        matches = list(HP.finditer(text))
                        if len(matches) != 1:
                            raise Blocked("Word HP is split across runs or ambiguous. Check the document manually.")
                        match = matches[0]
                        start, end = match.span(1 if match[1] else 3)
                        data = (text[:start] + str(amount) + text[end:]).encode()
                    dst.writestr(entry, data)
        target.replace(path)
