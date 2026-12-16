#!/usr/bin/env python3
"""Final pass: keep the model's internal notes out of the text printed on a character sheet.

Character Notes are the record, so they may say where a value came from ("handwritten",
"from the transcription"), what is unconfirmed, or what to ask the player. None of that belongs on
the sheet the player holds. Every filled field goes through clean_sheet_text() before it is
written, and check_sheet() reopens a finished PDF and reports any internal note that is left.

    python3 scripts/sheet_text.py check SHEET.pdf    # exit 1 and list the fields that still have notes
    python3 scripts/sheet_text.py check SHEET.pdf --notes NOTES.md   # also check the Model Notes

The Character Notes keep such notes in one place: the "## Model Notes" section and the JSON
"model_notes" list, one entry per note, each naming the entry it is about. No renderer reads them.
With --notes, the check also fails when a model note's text is on the sheet, or when an entry a
note is about is missing from the sheet (cleaning must drop the note, never the entry).

Removal works on whole pieces: a parenthetical such as "(level 8, handwritten)", a clause between
semicolons, or a sentence. The entry the note was about stays, so "Love Bites (level 8,
handwritten): a third-party feat; source ... unconfirmed" prints as "Love Bites: a third-party feat."
A note that is the whole value leaves the field empty. The model still reviews the rendered sheet;
this pass is the safety net, not a replacement (SKILL.md, "Final pass for internal notes").
"""

import argparse
import re
import sys

# Phrases that only the model's bookkeeping uses. Keep them specific: a match removes text.
INTERNAL = re.compile(
    r"\bhandwrit(?:ten|ing)\b|\btranscri(?:bed|ption)\b|\bunconfirmed\b|\bnot (?:yet )?confirmed\b"
    r"|\b(?:still )?(?:to be|needs?|needing) confirm(?:ed|ing|ation)?\b|\bconfirm (?:it |this |them )?with the (?:player|DM)\b"
    r"|\btext pending\b|\bpending\b(?=[^.;]*\b(?:source|confirm|text|player|DM|lookup)\b)"
    r"|\bkept (?:exactly )?as (?:written|recorded)\b|\bsource unknown\b|\bunknown (?:to the player|source)\b"
    r"|\b(?:an |the )?agent\b|\bsimulated\b|\bfixture\b|\btentative(?:ly)?\b"
    r"|\bask (?:the )?(?:DM|player|GM)\b|\bopen question|\bOpen at level\b|\bno effect on the numbers\b"
    r"|\bnever write (?:it|this|them) from memory\b|\bno original source was reachable\b"
    r"|\bfrom the (?:paper|printed|uploaded) sheet\b|\bon the (?:paper|printed) sheet\b"
    r"|\bstruck (?:through|out)\b|\bcrossed out\b|\bpencil(?:led)? (?:note|correction)\b|\bred (?:ink|pen)\b"
    r"|\bchange summary\b|\bmodel notes?\b|\bDaniel\b",
    re.IGNORECASE,
)
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'])")


def _drop_parentheticals(line, removed):
    """Remove each outermost (...) group, nested ones included, that holds an internal note."""
    out, depth, start = [], 0, 0
    for i, ch in enumerate(line):
        if ch == "(":
            if depth == 0:
                out.append(line[start:i])
                start = i
            depth += 1
        elif ch == ")" and depth:
            depth -= 1
            if depth == 0:
                group = line[start:i + 1]
                if INTERNAL.search(group):
                    removed.append(group)
                    out[-1] = out[-1].rstrip(" ")
                else:
                    out.append(group)
                start = i + 1
    out.append(line[start:])
    return "".join(out)


def _clean_line(line):
    removed = []

    line = _drop_parentheticals(line, removed)
    kept_sentences = []
    for sentence in SENTENCE.split(line):
        if not INTERNAL.search(sentence):
            kept_sentences.append(sentence)
            continue
        clauses = [c for c in re.split(r"\s*;\s*", sentence)]
        keep = [c for c in clauses if not INTERNAL.search(c)]
        removed += [c for c in clauses if INTERNAL.search(c)]
        if keep and keep[0] is clauses[0]:
            text = "; ".join(keep).rstrip(" ,:;")
            if not text.endswith((".", "!", "?")):
                text += "."
            kept_sentences.append(text)
    return " ".join(s for s in kept_sentences if s.strip()), removed


def clean_sheet_text(text):
    """Return (text without internal notes, list of the pieces removed)."""
    if not isinstance(text, str) or not INTERNAL.search(text):
        return text, []
    lines, removed = [], []
    for line in text.splitlines():
        cleaned, gone = _clean_line(line)
        removed += gone
        if cleaned.strip() or not line.strip():
            lines.append(cleaned.rstrip())
    return "\n".join(lines).strip(), removed


def clean_values(values):
    """Clean every text value; return (cleaned values, {field: removed pieces})."""
    cleaned, report = {}, {}
    for key, value in values.items():
        new, removed = clean_sheet_text(value)
        cleaned[key] = new
        if removed:
            report[key] = removed
    return cleaned, report


# A named entry starts with its name and a colon: "Hex Warrior: ...", "Alert (Criminal): ...".
ENTRY_HEAD = re.compile(r"^[A-Z][\w'’&/ -]{0,40}(?: \([^()]*\))?:\s")
PARAGRAPH = 200  # characters; longer text breaks between sentences into paragraphs about this long


def break_text(text):
    """Lay out a multi-line text box so it isn't a wall of text (Daniel, 2026-12-16).

    Each named entry ("Hungry Jaws: ...") starts its own line. Text longer than PARAGRAPH characters,
    such as a long feature or a backstory, breaks between sentences into paragraphs of about that
    length. Line breaks already in the text are kept, blank lines are dropped, and a sentence is
    never split."""
    if not isinstance(text, str):
        return text
    lines = []
    for line in text.splitlines():
        if not line.strip():
            continue  # Markdown's blank line between paragraphs; a sheet box needs only the line break
        entries = []
        for sentence in SENTENCE.split(line.strip()):
            if not entries or ENTRY_HEAD.match(sentence):
                entries.append([sentence])
            else:
                entries[-1].append(sentence)
        for entry in entries:
            current = ""
            for sentence in entry:
                if current and len(current) + 1 + len(sentence) > PARAGRAPH:
                    lines.append(current)
                    current = sentence
                else:
                    current = f"{current} {sentence}" if current else sentence
            lines.append(current)
    return "\n".join(lines)


PLAIN_LINE = re.compile(r"^(?!\s*(?:#|[-*+] |\d+[.)] |\||>|```|~~~)).*\S")


def spaced_markdown(text):
    """Put a blank line between two lines of plain text, so a Markdown viewer keeps the break
    (Daniel, 2026-12-16: a single line break disappears in Markdown). Headings, list items, tables,
    quotes and fenced blocks already keep their lines and are left alone. Exports drop the blank
    lines again (break_text). Running it twice changes nothing."""
    out, fenced = [], False
    for line in text.split("\n"):
        starts_fence = line.lstrip().startswith(("```", "~~~"))
        if (not fenced and not starts_fence and out and PLAIN_LINE.match(line) and PLAIN_LINE.match(out[-1])
                and not out[-1].endswith("  ")):
            out.append("")
        out.append(line)
        if starts_fence:
            fenced = not fenced
    return "\n".join(out)


def find_internal_notes(values):
    """Return {field: [matched phrase, ...]} for values that still contain internal notes."""
    found = {}
    for key, value in values.items():
        if isinstance(value, str):
            hits = [m[0] for m in INTERNAL.finditer(value)]
            if hits:
                found[key] = hits
    return found


def sheet_values(path):
    import pymupdf as pdf
    with pdf.open(path) as doc:
        return {w.field_name: w.field_value for page in doc for w in page.widgets()
                if w.field_type == pdf.PDF_WIDGET_TYPE_TEXT and w.field_value}


def check_sheet(path):
    return find_internal_notes(sheet_values(path))


def model_notes(data=None, note=None):
    """Return [(about, note)] from the JSON "model_notes" list and the notes' Model Notes section.

    A section line is "- About: note"; "None." and blank lines are skipped."""
    found = []
    for item in (data or {}).get("model_notes") or []:
        found.append((str(item.get("about", "")).strip(), str(item.get("note", "")).strip()))
    match = re.search(r"^## Model Notes[ \t]*\n(.*?)(?=^#{1,2} |\Z)", note or "", re.M | re.S | re.I)
    for line in (match[1].splitlines() if match else []):
        line = line.strip().removeprefix("- ").strip()
        if not line or line == "None.":
            continue
        about, _, text = line.partition(": ")
        found.append((about.strip("* ").strip(), text.strip()))
    return [pair for pair in dict.fromkeys(found) if any(pair)]


def _squash(text):
    return " ".join(text.split()).casefold()


def check_model_notes(values, notes):
    """Return {"leaked": [note, ...], "missing": [about, ...]} for a sheet's text values."""
    text = _squash("\n".join(v for v in values.values() if isinstance(v, str)))
    leaked, missing = [], []
    for about, note in notes:
        pieces = [note] + [p for p in re.split(r"[;.]\s*", note) if len(p.strip()) >= 12]
        if note and any(_squash(p) in text for p in pieces if p.strip()):
            leaked.append(note)
        if about and _squash(about) not in text:
            missing.append(about)
    return {k: v for k, v in (("leaked", leaked), ("missing", missing)) if v}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("check",))
    parser.add_argument("sheet")
    parser.add_argument("--notes", help="Character Notes .md whose Model Notes (and JSON model_notes) to check")
    args = parser.parse_args(argv)
    values = sheet_values(args.sheet)
    found = find_internal_notes(values)
    for field, hits in sorted(found.items()):
        print(f"{field}: {', '.join(hits)}")
    problems = {}
    if args.notes:
        from fill_base_sheet import load_notes
        problems = check_model_notes(values, model_notes(*load_notes(args.notes)))
        for note in problems.get("leaked", []):
            print(f"Model note on the sheet: {note}")
        for about in problems.get("missing", []):
            print(f"Entry missing from the sheet: {about}")
    if found or problems:
        print("Internal notes are still on the sheet, or an entry was lost. Fix the sheet text (not the "
              "notes) and render a new version.", file=sys.stderr)
        return 1
    print("No internal notes found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
