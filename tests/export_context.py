"""Read the production export guide from the skill under test, including extracted ZIPs."""
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".agents/skills/create-dnd-character-sheets"
EXPORT = "references/sheet-export.md"


def with_export_guide(instructions, skill_dir=SKILL):
    # Preserve whitespace, line endings and the complete final section.
    guide = (skill_dir / EXPORT).read_bytes().decode("utf-8")
    if not guide.strip():
        raise ValueError(f"Empty export guide: {skill_dir / EXPORT}")
    return f"{instructions}\n\n# {EXPORT}\n{guide}"
