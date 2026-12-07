"""Run the installed character sheet skill against all bundled PDF layouts."""

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import mkdtemp

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[1]
SKILLS = Path(".agents/skills")
SKILL = SKILLS / "create-dnd-character-sheets"
DEFAULT_MODEL = "gpt-6.2-sol"
NAME = "Mira Testwood"
BACKSTORY = "Mira tends the lighthouse at North Point."
LAYOUTS = ("Default", "Extended", "Fancy", "Fancy Dynamic")
BASES = {
    "Classic": (3, (0, "character_name"), (0, "armor_class"), (1, "backstory"), (2, "spellcasting_ability")),
    "Modern": (2, (0, "character_name"), (0, "armor_class"), (1, "backstory"), (1, "spellcasting_ability")),
}
FIXTURE = f"""# Confirmed character for the export test

{NAME}, level 1 Human Bard, Charlatan, 2024 fifth-edition rules.
Medium, speed 30 feet, proficiency +2, initiative +5, passive Perception 13.
STR 8, DEX 16, CON 13, INT 10, WIS 12, CHA 17. Dexterity and Charisma saves.
AC 14 in leather armor, current and maximum HP 9, 1d8 Hit Dice remaining.
Dagger +5 to hit, 1d4+3 piercing, finesse, thrown 20/60.
Skill proficiencies: Acrobatics, Deception, Insight, Performance, Persuasion,
Sleight of Hand, Stealth, Investigation, and Perception.
Light armor, simple weapons, lute, flute, drum, forgery kit.
Languages: Common, Elvish, Goblin.
Species traits: Resourceful, Skillful (Insight), Versatile (Alert).
Alert adds proficiency to Initiative, so the confirmed initiative is +5.
Charlatan grants Skilled (Stealth, Investigation, Perception).
Equipment: leather armor, two daggers, lute, entertainer's pack, forgery kit,
costume, fine clothes, and 34 GP.
Bardic Inspiration: d6, 3 uses per Long Rest, bonus action, ally within 60 feet.
Charisma spellcasting, +5 spell attack, save DC 13, two 1st-level slots, none spent.
Cantrips: Minor Illusion (action, 30 ft., S/M, 1 minute),
Vicious Mockery (action, 60 ft., V, instantaneous, Wisdom save, 1d6 psychic).
Prepared level 1 spells: Command (action, 60 ft., V, Wisdom save, brief command),
Dissonant Whispers (action, 60 ft., V, Wisdom save, 3d6 psychic and movement on failure),
Faerie Fire (action, 60 ft., V, concentration up to 1 minute, Dexterity save),
Silent Image (action, 60 ft., V/S/M, concentration up to 10 minutes, visual illusion).
Sources: 2024 Player's Handbook and 2024 Basic Rules.
Full Backstory: {BACKSTORY}
"""


def validate_form_index(document):
    """Check that the interactive form can reach every visible page widget."""
    def references(xref, key):
        kind, value = document.xref_get_key(xref, key)
        if kind == "xref":
            value = document.xref_object(int(value.split()[0]))
        return [int(ref) for ref in re.findall(r"(\d+) \d+ R", value)]

    pending = references(document.pdf_catalog(), "AcroForm/Fields")
    reachable = set()
    while pending:
        xref = pending.pop()
        if xref not in reachable:
            reachable.add(xref)
            pending.extend(references(xref, "Kids"))
    for page in document:
        for widget in page.widgets():
            if widget.xref not in reachable:
                raise AssertionError(f"Page {page.number + 1} field {widget.field_name!r} is missing from the form index.")


def validate(path, layout, base):
    base_pages, name, armor, backstory, casting = BASES[base]
    with pdf.open(path) as document:
        if document.is_repaired:
            raise AssertionError("The PDF reader had to repair the output.")
        if layout == "Default":
            if len(document) != base_pages:
                raise AssertionError("Default output has unexpected pages.")
        elif len(document) <= base_pages:
            raise AssertionError("The requested appendix is missing.")

        validate_form_index(document)
        for (index, field), expected in ((name, NAME), (armor, "14"), (backstory, "North Point"), (casting, "Charisma")):
            page = document[index]
            widgets = [widget for widget in page.widgets() if widget.field_name == field]
            if len(widgets) != 1 or widgets[0].field_flags & pdf.PDF_FIELD_IS_READ_ONLY:
                raise AssertionError(f"Expected an editable {field} field on page {index + 1}.")
            widget = widgets[0]
            if expected not in (widget.field_value or "") or expected not in page.get_textbox(widget.rect):
                raise AssertionError(f"{field} must store and render {expected!r}.")

        for page in document:
            page.get_pixmap()
        if layout != "Default":
            pages = list(document)[base_pages:]
            text = " ".join(" ".join(page.get_text().split()) for page in pages).casefold()
            for entry in ("dissonant whispers", "north point"):
                if entry not in text:
                    raise AssertionError(f"The appendix must display {entry!r}.")
            fields = [widget for page in pages for widget in page.widgets()]
            if layout == "Fancy":
                for name in ("Appendix_FullBackstory", "Appendix_DetailedSpells_Left"):
                    if not any(
                        widget.field_name == name and not widget.field_flags & pdf.PDF_FIELD_IS_READ_ONLY
                        for widget in fields
                    ):
                        raise AssertionError(f"Fancy appendix is missing editable field {name}.")
            elif layout == "Fancy Dynamic":
                expected = {"Dynamic_Level1_SlotsTotal": "2", "Dynamic_Level1_SlotsExpended": "0"}
                for name, value in expected.items():
                    matches = [(page, widget) for page in pages for widget in page.widgets() if widget.field_name == name]
                    if len(matches) != 1 or matches[0][1].field_flags & pdf.PDF_FIELD_IS_READ_ONLY:
                        raise AssertionError(f"Expected one editable {name} field.")
                    page, widget = matches[0]
                    if widget.field_value != value or value not in page.get_textbox(widget.rect):
                        raise AssertionError(f"{name} must store and render {value!r}.")
            elif fields:
                raise AssertionError("Expected a static appendix.")


def run_layout(args, directory, layout, base):
    directory.mkdir()
    for skill in (SKILL, SKILLS / "pdf"):
        if (ROOT / skill).is_dir():
            shutil.copytree(ROOT / skill, directory / skill, ignore=shutil.ignore_patterns("~$*", "__pycache__"))
    notes = directory / "input/character_notes"
    notes.mkdir(parents=True)
    (notes / f"{NAME}.md").write_text(FIXTURE, encoding="utf-8")

    suffix = f"{layout} {base}" if layout in ("Default", "Fancy", "Fancy Dynamic") else layout
    filename = f"{NAME} Character Sheet - {suffix}.pdf"
    prompt = (
        f"Use the create-dnd-character-sheets skill in {SKILL / 'SKILL.md'}. "
        f"Export the existing confirmed character from input/character_notes/{NAME}.md "
        f"as the {layout} PDF layout with the {base} base. "
        "Use the recorded 2024 rules. The file contains the confirmed choices and backstory. "
        "Produce the final PDF in this project using the skill's default output path."
    )
    run_codex(args, directory, prompt, directory / "codex.log")
    validate(directory / "output/character_sheets" / filename, layout, base)



def run_codex(args, directory, prompt, log_path):
    command = [args.codex, "exec", "--skip-git-repo-check", "--sandbox", "workspace-write",
               "-C", str(directory)]
    command.extend(("--model", args.model))
    environment = os.environ.copy()
    environment["PATH"] = os.pathsep.join((str(Path(sys.executable).parent), environment.get("PATH", os.defpath)))
    with log_path.open("w", encoding="utf-8") as log:
        subprocess.run(
            command + [prompt],
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
            timeout=args.timeout,
            env=environment,
        )

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", default=os.environ.get("CODEX_BIN") or shutil.which("codex"))
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Codex model (default: {DEFAULT_MODEL}).")
    parser.add_argument("--layout", choices=LAYOUTS, action="append", help="Repeat to select layouts.")
    parser.add_argument("--base", choices=BASES, action="append", help="Repeat to select base designs.")
    parser.add_argument("--timeout", type=int, default=600, help="Seconds allowed per export.")
    args = parser.parse_args()
    if not args.codex:
        parser.error("Install and sign in to Codex CLI, or set CODEX_BIN to its executable.")
    output = ROOT / "output/test-character-exports"
    output.mkdir(parents=True, exist_ok=True)
    run = Path(mkdtemp(prefix=".release-", dir=output))
    print(f"Export test artifacts: {run}", flush=True)
    passed = True
    for layout in args.layout or LAYOUTS:
        for base in args.base or BASES:
            directory = run / f"{layout.lower().replace(' ', '-')}-{base.lower()}"
            try:
                run_layout(args, directory, layout, base)
            except subprocess.CalledProcessError as error:
                print(f"FAIL {layout} / {base}: Codex exited {error.returncode}. See {directory / 'codex.log'}.",
                      file=sys.stderr)
                passed = False
            except (AssertionError, OSError, RuntimeError, subprocess.TimeoutExpired) as error:
                print(f"FAIL {layout} / {base}: {error}. See {directory / 'codex.log'}.", file=sys.stderr)
                passed = False
            else:
                print(f"PASS {layout} / {base}", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
