"""Build the Stage 5 question list from large empty widgets on every PDF page."""

import json
from pathlib import Path

from review_inventory import large_text_review


PROMPTS = {
    "personality_traits": "Which habits or mannerisms should appear under personality traits?",
    "ideals": "What principle guides this character's decisions?",
    "bonds": "Which person, place, or promise matters most to this character?",
    "flaws": "What tends to get this character into trouble?",
    "attacks_and_spellcasting": "What attack or spellcasting reminders would you like at the table?",
    "allies_and_organizations": "Which allies or organizations should the sheet mention?",
    "faction_notes": "What notes would you like to keep about this organization?",
    "treasure": "Which treasures or keepsakes should be listed?",
    "backstory": "Which parts of the character's history would you like on the sheet?",
}


def question_targets(sheet, fields, declined):
    targets = {}
    repairs = []
    for row in large_text_review(sheet, fields):
        key = row["field"]
        if row["action"].startswith("Repair"):
            repairs.append(row)
        elif key not in declined:
            targets.setdefault(key, row)
    return targets, repairs


def default_questions(targets):
    return {key: PROMPTS.get(key, f"What would you like to record under {row['label'].replace('_', ' ')}?")
            for key, row in targets.items()}


def model_prompt(targets, context):
    template = Path(__file__).resolve().parents[1] / "assets/templates/question_template.md"
    stage = template.read_text(encoding="utf-8").split("## Stage 5 ", 1)[1].split("\n## Stage 6 ", 1)[0]
    return ("Write only the player questions for this review. Use the Stage 5 guidance below. "
            "Return a JSON object mapping each supplied field ID to one specific question. "
            "Use the notes to tailor the wording. Do not answer the questions or populate the sheet.\n"
            + stage + "\nFields: " + json.dumps({k: v['label'] for k, v in targets.items()})
            + "\nCharacter context:\n" + context)


def check_questions(targets, questions):
    if not isinstance(questions, dict):
        raise ValueError("Expected a JSON object of field IDs and questions.")
    missing = sorted(targets.keys() - questions.keys())
    extra = sorted(questions.keys() - targets.keys())
    if missing or extra:
        raise ValueError(f"Question coverage mismatch. Missing {missing}. Unexpected {extra}.")
    for key, question in questions.items():
        if not isinstance(question, str) or not question.strip().endswith("?"):
            raise ValueError(f"Missing question text for {key}.")


def save_questions(path, targets, questions, repairs, sheet):
    check_questions(targets, questions)
    lines = ["# Stage 5 field questions", "", f"Reviewed {sheet.name}.",
             "You can answer, delegate, or skip each choice.", ""]
    for i, (key, row) in enumerate(targets.items(), 1):
        lines.append(f"{i}. **{row['label'].replace('_', ' ')}** (page {row['page']}, `{key}`) — {questions[key]}")
    if not questions:
        lines.append("No large empty text fields require a player decision.")
    if repairs:
        lines += ["", "## Fields to repair from saved values", ""]
        lines.extend(f"- Page {r['page']}, `{r['field']}`" for r in repairs)
    from file_safety import check_new_output, write_text
    check_new_output(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_text(path, "\n".join(lines) + "\n", encoding="utf-8")
