"""Read the interview section for the next player decision."""
from pathlib import Path
import re

GUIDE = Path(__file__).resolve().parents[1] / "references/character-interview.md"
HEADINGS = {
    1: "Stage 1 Concept and campaign rules",
    2: "Stage 2 Spells and character abilities",
    3: "Stage 3 Backstory",
    4: "Stage 4 Starting equipment and sheet format",
    5: "Stage 5 Review the first draft",
}


def interview_section(stage, path=GUIDE):
    text = path.read_text(encoding="utf-8")
    sections = re.split(r"(?m)(?=^##[ \t]+)", text)
    heading = HEADINGS[stage]
    matches = [section for section in sections if section.startswith(f"## Stage {stage} ")]
    if len(matches) != 1 or matches[0].splitlines()[0].strip() != "## " + heading:
        raise ValueError(f"{path}: expected exactly one H2 '{heading}', found {len(matches)} matching stage numbers")
    return matches[0].strip()
