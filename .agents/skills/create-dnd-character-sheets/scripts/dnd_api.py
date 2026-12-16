#!/usr/bin/env python3
"""Look up D&D rules data from the dnd5eapi.co API, 2024 or 2014 rules.

The model must never write spell text from memory. Use this script to get
each spell's real text and the sheet-ready header line:

    python scripts/dnd_api.py spell "Eldritch Blast" "Hellish Rebuke"
    python scripts/dnd_api.py spell hex --json
    python scripts/dnd_api.py class-spells warlock --level 1
    python scripts/dnd_api.py class-level wizard 5    # cantrips, prepared spells, slots
    python scripts/dnd_api.py list species            # or classes, backgrounds, skills, alignments...
    python scripts/dnd_api.py get backgrounds sage
    python scripts/dnd_api.py --edition 2014 spell "Hellish Rebuke"   # 2014 character

Pick --edition from the character's rules edition (default 2024). There is no
automatic fallback between editions: the 2014 and 2024 texts differ, so a spell
missing from one edition is reported as missing, not filled from the other.

The 2024 API serves the 2024 System Reference Document (SRD 5.2.1) only, and the
2014 API serves SRD 5.1 only. A spell,
species, background or subclass from the Player's Handbook that is not in the
SRD (for example Toll the Dead, the Archfey patron or the Charlatan background)
returns "not found": then follow SKILL.md's fallback, a web search that reaches
the original source, and never write the text from memory.

The 2014 API drops the trigger from Reaction casting times ("1 reaction"). For
those spells the script prints no Trigger line and exits 4: copy the trigger from
the original source's casting time and add it as "Trigger: ..." yourself.

Exit codes: 0 all found, 2 at least one name not in the API, 3 API unreachable,
4 found but a 2014 Reaction trigger must be added from the original source.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

APIS = {"2024": "https://www.dnd5eapi.co/api/2024", "2014": "https://www.dnd5eapi.co/api/2014"}
SOURCES = {"2024": "System Reference Document 5.2.1 (2024 rules)",
           "2014": "System Reference Document 5.1 (2014 rules)"}
SPELL_PAGES = {"2024": "https://www.dndbeyond.com/sources/dnd/br-2024/spell-descriptions",
               "2014": "https://www.dndbeyond.com/srd (SRD 5.1)"}
EDITION = "2024"  # set by --edition
API = APIS[EDITION]
API_SOURCE = SOURCES[EDITION]
CATALOGS = ("species", "subspecies", "races", "subraces", "classes", "subclasses", "backgrounds", "feats",
            "skills", "alignments", "languages", "spells", "equipment", "magic-items", "conditions",
            "weapon-mastery-properties", "weapon-properties", "proficiencies", "traits", "features")
# The 2014 API calls species "races".
CATALOG_NAMES = {"2014": {"species": "races", "subspecies": "subraces"},
                 "2024": {"races": "species", "subraces": "subspecies"}}
CLASS_RULES = "https://www.dndbeyond.com/sources/dnd/br-2024/character-classes"
ORIGIN_RULES = "https://www.dndbeyond.com/sources/dnd/br-2024/character-origins"
SPELL_RULES = "https://www.dndbeyond.com/sources/dnd/br-2024/spells"


def set_edition(edition: str) -> None:
    global EDITION, API, API_SOURCE
    EDITION, API, API_SOURCE = edition, APIS[edition], SOURCES[edition]

# Must match fill_base_sheet.CASTING_TIMES.
CASTING_TIMES = ("Action", "Bonus Action", "Reaction", "1 minute", "10 minutes", "1 hour",
                 "8 hours", "12 hours", "24 hours")


class NotFound(Exception):
    pass


class Unreachable(Exception):
    pass


def slug(name: str) -> str:
    text = name.strip().lower().replace("’", "'").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


CERT_HINT = ("no trusted certificates found for Python. Run "
             "'/Applications/Python 3.x/Install Certificates.command' "
             "or 'pip install certifi'")


def ssl_context() -> ssl.SSLContext | None:
    """Default TLS context, or one built on certifi when Python has no CA store.

    python.org builds on macOS ship without system certificates until
    'Install Certificates.command' runs, so every HTTPS call fails with
    CERTIFICATE_VERIFY_FAILED. Use certifi's bundle in that case.
    """
    if os.environ.get("SSL_CERT_FILE") or os.environ.get("SSL_CERT_DIR"):
        return None
    paths = ssl.get_default_verify_paths()
    if (paths.cafile and Path(paths.cafile).exists()) or (
            paths.capath and Path(paths.capath).is_dir() and any(Path(paths.capath).iterdir())):
        return None
    try:
        import certifi
    except ImportError:
        return None
    return ssl.create_default_context(cafile=certifi.where())


def fetch(path: str, cache: Path | None = None) -> dict:
    """GET API/path as JSON, using an optional on-disk cache."""
    cached = cache / EDITION / (path.strip("/").replace("?", "__") + ".json") if cache else None
    if cached:
        from file_safety import check_new_output
        check_new_output(cached, allow_existing=True)
    if cached and cached.exists():
        return json.loads(cached.read_text(encoding="utf-8"))
    request = urllib.request.Request(f"{API}/{path.lstrip('/')}",
                                     headers={"Accept": "application/json",
                                              "User-Agent": "create-dnd-character-sheets"})
    try:
        with urllib.request.urlopen(request, timeout=30, context=ssl_context()) as response:
            data = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            raise NotFound(path) from None
        raise Unreachable(f"{API}/{path}: HTTP {error.code}") from None
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        if "CERTIFICATE_VERIFY_FAILED" in str(error):
            raise Unreachable(f"{API}/{path}: {CERT_HINT}") from None
        raise Unreachable(f"{API}/{path}: {error}") from None
    if cached:
        check_new_output(cached)
        cached.parent.mkdir(parents=True, exist_ok=True)
        with cached.open("x", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2, ensure_ascii=False)
    return data


def find_spell(name: str, cache: Path | None = None) -> dict:
    try:
        return fetch(f"spells/{slug(name)}", cache)
    except NotFound:
        pass
    # Fall back to the API's name search for spellings that don't match the index.
    query = urllib.parse.quote(name.strip())
    results = fetch(f"spells?name={query}", None).get("results", [])
    exact = [r for r in results if r["name"].casefold() == name.strip().casefold()]
    if len(exact) == 1 or len(results) == 1:
        return fetch(f"spells/{(exact or results)[0]['index']}", cache)
    raise NotFound(name)


def split_casting_time(raw: str) -> tuple[str, str | None, str | None]:
    """Map the API casting time onto CASTING_TIMES.

    Returns (casting_time, trigger_line, casting_note). The trigger line goes right under the
    header; the note, for spells with more than one casting time, goes first in the text.
    """
    raw = raw.strip()
    # 2014 API spelling: "1 action", "1 bonus action", "1 reaction".
    raw = re.sub(r"^1 (action|bonus action|reaction)\b", lambda m: m.group(1).title(), raw, flags=re.I)
    if raw in CASTING_TIMES:
        return raw, None, None
    match = re.match(r"^(Reaction|Bonus Action|Action),\s*which you take\s+(.*?)\.?$", raw, re.I)
    if match:
        base = next(c for c in CASTING_TIMES if c.casefold() == match.group(1).casefold())
        condition = match.group(2)
        condition = re.sub(r"^in response to taking\b", "when you take", condition, flags=re.I)
        condition = condition[0].upper() + condition[1:]
        if base == "Action":  # the sheet allows triggers only on Reaction and Bonus Action
            return base, None, f"Casting time: {raw}."
        return base, f"Trigger: {condition}.", None
    # Several casting times, e.g. Plant Growth "Action (Overgrowth) or 8 hours (Enrichment)":
    # use the first allowed one in the header and keep the full wording as a note.
    first = re.match(r"^(" + "|".join(sorted(map(re.escape, CASTING_TIMES), key=len, reverse=True))
                     + r")\b", raw, re.I)
    if first:
        base = next(c for c in CASTING_TIMES if c.casefold() == first.group(1).casefold())
        return base, None, f"Casting time: {raw}."
    raise ValueError(f"Unrecognized casting time {raw!r}; add a mapping in dnd_api.py.")


def spell_entry(data: dict) -> dict:
    casting, trigger, note = split_casting_time(data["casting_time"])
    needs_trigger = casting == "Reaction" and not trigger
    edition = "2014" if "/api/2014/" in data.get("url", "") else "2024"
    if data.get("ritual"):
        casting += " or Ritual"
    components = ", ".join(data.get("components", []))
    if data.get("material"):
        components = components.replace("M", f"M ({data['material']})", 1)
    duration = data["duration"]
    if data.get("concentration"):  # 2024 "up to 1 hour", 2014 "Up to 1 hour"
        duration = "Concentration, " + duration[0].lower() + duration[1:]
    duration = duration[0].upper() + duration[1:]
    if "description" in data:  # 2024: one string
        # The API joins list items into one paragraph with " • "; give each its own line.
        description = re.sub(r"\s+•\s+", "\n• ", str(data["description"]))
        paragraphs = [p.strip() for p in description.split("\n") if p.strip()]
        higher = data.get("higher_level") or ""
        if higher.strip():
            paragraphs.append("Using a Higher-Level Spell Slot. " + higher.strip())
    else:  # 2014: lists of paragraphs
        paragraphs = [p.strip() for p in data.get("desc", []) if p.strip()]
        higher = " ".join(p.strip() for p in data.get("higher_level") or [] if p.strip())
        if higher:
            paragraphs.append("At Higher Levels. " + higher)
    if note:
        paragraphs.insert(0, note)
    header = " | ".join([data["school"]["name"], casting, data["range"], components, duration])
    level = "Cantrip" if data["level"] == 0 else str(data["level"])
    return {
        "name": data["name"], "index": data["index"], "level": level,
        "school": data["school"]["name"], "casting_time": casting, "trigger": trigger,
        "range": data["range"], "components": components, "duration": duration,
        "concentration": bool(data.get("concentration")), "ritual": bool(data.get("ritual")),
        "header": header, "text": paragraphs,
        "classes": [c["name"] for c in data.get("classes", [])],
        "edition": edition, "source": SOURCES[edition], "api_url": f"https://www.dnd5eapi.co{data['url']}",
        "api_casting_time": data["casting_time"], "needs_trigger": needs_trigger,
    }


def spell_markdown(entry: dict) -> str:
    lines = [f"### {entry['name']}", "", f"Spell level: {entry['level']}", "",
             f"Source: {entry['source']}", "", entry["header"]]
    if entry["trigger"]:
        lines.append(entry["trigger"])
    lines.extend(entry["text"])
    return "\n".join(lines) + "\n"


def class_level_text(data: dict) -> str:
    """Spell counts from a class level entry: cantrips, prepared spells (2024) or spells known (2014), slots."""
    casting = data.get("spellcasting") or {}
    lines = [f'{data.get("name", "")}: proficiency bonus +{data.get("prof_bonus", "?")}']
    if not casting:
        return "\n".join(lines + ["No spellcasting at this level."])
    for key, label in (("cantrips_known", "Cantrips"), ("prepared_spells", "Prepared spells"),
                       ("spells_known", "Spells known")):
        if casting.get(key) is not None:
            lines.append(f"{label}: {casting[key]}")
    slots = [casting.get(f"spell_slots_level_{level}") or 0 for level in range(1, 10)]
    while slots and not slots[-1]:
        slots.pop()
    lines.append("Spell slots: " + (" / ".join(f"L{n}: {count}" for n, count in enumerate(slots, 1)) or "none"))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--edition", choices=sorted(APIS), default="2024",
                        help="Rules edition of the character (default 2024)")
    parser.add_argument("--cache", type=Path, help="Directory to cache API responses, e.g. output/.cache/dnd5eapi")
    sub = parser.add_subparsers(dest="command", required=True)
    spell = sub.add_parser("spell", help="Print sheet-ready spell entries")
    spell.add_argument("names", nargs="+")
    spell.add_argument("--json", action="store_true", help="Print JSON instead of Markdown")
    class_spells = sub.add_parser("class-spells", help="List a class's 2024 SRD spells")
    class_spells.add_argument("cls")
    class_spells.add_argument("--level", type=int)
    class_level = sub.add_parser("class-level", help="Print a class's spell counts and slots at a level")
    class_level.add_argument("cls")
    class_level.add_argument("level", type=int)
    listing = sub.add_parser("list", help="List a catalog")
    listing.add_argument("catalog", choices=CATALOGS)
    get = sub.add_parser("get", help="Print one catalog entry as JSON")
    get.add_argument("catalog", choices=CATALOGS)
    get.add_argument("name")
    args = parser.parse_args(argv)
    set_edition(args.edition)
    spell_page = SPELL_PAGES[args.edition]
    if getattr(args, "catalog", None):
        args.catalog = CATALOG_NAMES[args.edition].get(args.catalog, args.catalog)

    try:
        if args.command == "spell":
            entries, missing = [], []
            for name in args.names:
                try:
                    entries.append(spell_entry(find_spell(name, args.cache)))
                except NotFound:
                    missing.append(name)
            if args.json:
                print(json.dumps(entries, indent=2, ensure_ascii=False))
            else:
                print("\n".join(spell_markdown(e) for e in entries), end="")
            for name in missing:
                print(f"NOT IN API: {name!r} is not in the {API_SOURCE}. Get its text from the original "
                      f"source by web search (start at {spell_page} or the book that prints it); "
                      "never write it from memory or take it from the other edition.", file=sys.stderr)
            no_trigger = [e["name"] for e in entries if e["needs_trigger"]]
            for name in no_trigger:
                print(f"TRIGGER MISSING: the {args.edition} API gives {name!r} only as '1 reaction'. Copy the "
                      f"trigger from the original source's casting time ({spell_page}) onto a 'Trigger: ...' "
                      "line under the header.", file=sys.stderr)
            return 2 if missing else 4 if no_trigger else 0
        if args.command == "class-spells":
            path = f"classes/{slug(args.cls)}/spells" + (f"?level={args.level}" if args.level is not None else "")
            for row in fetch(path, args.cache).get("results", []):
                print(f"{row['level']}\t{row['name']}")
            return 0
        if args.command == "class-level":
            print(class_level_text(fetch(f"classes/{slug(args.cls)}/levels/{args.level}", args.cache)))
            return 0
        if args.command == "list":
            for row in fetch(args.catalog, args.cache).get("results", []):
                print(f"{row['index']}\t{row['name']}")
            return 0
        if args.command == "get":
            print(json.dumps(fetch(f"{args.catalog}/{slug(args.name)}", args.cache), indent=2, ensure_ascii=False))
            return 0
    except NotFound as error:
        print(f"NOT IN API: {error}. Use the original source; never write rules text from memory.", file=sys.stderr)
        return 2
    except Unreachable as error:
        print(f"API UNREACHABLE: {error}. Fall back to a web search that reaches the original source "
              f"(for spells, {spell_page}); never write spell text from memory.", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
