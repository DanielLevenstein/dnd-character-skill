# R16 — Modern PDF export accepts conflicting spell groups

**Open · High priority · Reproduced 21 December 2026 · `feature/new-year`**

A player can receive a sheet that lists an unprepared spell and omits a prepared one. The Markdown and hidden companion can disagree even when the number of prepared spells stays the same.

## Observed behavior

I rendered two Default Modern PDFs with the [Wired Wizard fixture](../../tests/fixtures/character_notes/v1/wired-wizard.md). Both runs used identical Markdown. I changed only the companion’s spell lists for the second run. Both field generation and PDF export exited successfully. I reopened the PDFs and compared the stored spell-name fields.

| Run | Markdown spellbook | JSON prepared | JSON unprepared | PDF included | PDF omitted |
| --- | --- | --- | --- | --- | --- |
| Control | Mage Armor unprepared | Magic Missile | Mage Armor | Magic Missile | Mage Armor |
| Conflicting companion | Mage Armor unprepared | Mage Armor | Magic Missile | Mage Armor | Magic Missile |

This tests the renderer directly. It does not establish how often a live model creates inconsistent files. The [New Light continuation bug](new-light-empty-spell-page.md) is separate. In that case the correct names reached the base sheet and descriptions disappeared in the appendix.

## Expected behavior

[R16](../specs/working_requirements.md) requires an automatic comparison before exporting any draft or final sheet. Identify the conflicting spells and groups, preserve the working files and existing downloads, and block export until the corrected files pass. Ask the player when their edits conflict. A matching spell count alone cannot prove agreement.

## Reproduce

Run from the skill repository root using the project interpreter. The script uses temporary copies, normalizes the legacy unprepared heading for both runs and reads the saved PDF widgets.

```sh
PYTHONPATH=.agents/skills/create-dnd-character-sheets/scripts ../.venv/bin/python3 -B - <<'PYTHON'
from pathlib import Path
from tempfile import TemporaryDirectory
import json, subprocess, sys
import fill_base_sheet as base
import pymupdf as pdf

data, note = base.load_notes(Path("tests/fixtures/character_notes/v1/wired-wizard.md"))
data["layout"] = "Default Modern"
for mismatch in (False, True):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        md = root / "Wizard.md"
        md.write_text(note.replace("### Spellbook (not prepared)", "### Unprepared Spells"))
        companion = root / ".json/Wizard.json"
        companion.parent.mkdir()
        if mismatch:
            data["prepared"][0] = "Mage Armor"
            data["unprepared"][0] = "Magic Missile"
        companion.write_text(json.dumps(data))
        fields, sheet = root / "fields.json", root / "Wizard.pdf"
        cmd = [sys.executable, "-B", base.__file__, md]
        subprocess.run([*cmd, "--field-template", fields], check=True)
        subprocess.run([*cmd, sheet, "--fields", fields], check=True)
        with pdf.open(sheet) as doc:
            names = {w.field_value for page in doc for w in page.widgets()
                     if w.field_name.startswith("spell_") and w.field_name.endswith("_name")}
            print(mismatch, names & {"Magic Missile", "Mage Armor"})
PYTHON
```

## Where the mismatch is lost

In [fill_base_sheet.py](../../.agents/skills/create-dnd-character-sheets/scripts/fill_base_sheet.py), `spell_entries()` skips group headings. `base_sheet_spells()` selects prepared entries using the JSON list. Neither step checks whether the Markdown assigns a spell to the same group. The instructions require an automatic check, but the bundled export path still lacks that safeguard.

## Acceptance checks

- [ ] A matching pair exports normally. The same-count swap above fails before creating a new PDF or changing current.
- [ ] Detect a spell moved, dropped or added in only one file across cantrips, prepared and unprepared groups.
- [ ] Check always-prepared grants against the prepared list and their recorded grants. Keep them outside the selectable preparation limit.
- [ ] Report unresolved or ambiguous group data explicitly. Do not silently trust one file or rewrite the other.
- [ ] After correction, rerun the comparison and confirm the expected entries on the saved sheet. Retain separate checks for missing rendered descriptions.
