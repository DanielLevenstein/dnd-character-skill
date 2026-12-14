# Character consistency v2 branch changes

[Branch comparison](https://github.com/DanielLevenstein/dnd-character-skill/compare/d72cb9c...83b60d7) · 2026-12-14

The v2 experiment adds editable HP and currency trackers and documents how to update a player's existing sheets. The comparison covers one commit on `experiment/character-consistency-v2` (`83b60d7`) since `feature/character-consistency` (`d72cb9c`). It spans eight files, with 247 insertions and five deletions.

## Editable HP and currency

- The Character Notes JSON template adds `temp_hp`, `cp`, `sp`, `ep` and `pp` alongside the existing gold field. Unknown values stay blank. A confirmed zero displays as zero.
- The [export instructions](../../.agents/skills/create-dnd-character-sheets/references/sheet-export.md#editable-trackers) require independent maximum and temporary HP fields, separate from current HP, and one editable field per denomination shown.
- For custom PDFs, [editable_trackers.py](../../.agents/skills/create-dnd-character-sheets/scripts/editable_trackers.py) uses a reviewed map of field names or page coordinates. It can unlock fields, place editable boxes over printed values and split a shared currency box. An opaque background hides printed values without removing the underlying text.
- Appending Classic page two requires an explicit request. The original pages remain in the draft.

## Changes to skill instructions

The [skill](../../.agents/skills/create-dnd-character-sheets/SKILL.md) separates maintenance questions from new-character dialogue. These instructions guide model behavior and still need live verification.

- **Existing Word documents.** [Edit a copy](../../.agents/skills/create-dnd-character-sheets/references/file-management.md#existing-word-documents) and preserve styles, tables and page structure. Treat formatting examples as layout references only. Ask before replacing a document if preservation fails.
- **Rules and sources.** [Carry forward source approvals](../../.agents/skills/create-dnd-character-sheets/references/rule-lookup.md#third-party-options) and ask before consulting an unapproved third-party book. Keep named choices when an API search fails. Verify the correct edition and leave only dependent mechanics pending.
- **Recalculation.** Resolve conflicting annotations with the player. Check whether imported totals already include each confirmed increase, equipment modifier or temporary effect before applying it.

## Verification and open work

All three [tracker tests](../../tests/test_editable_trackers.py) passed on December 14, 2026. They cover bundled Classic and Modern sheets, a synthetic custom first page with Classic page two, and rejection of overlapping boxes.

Run from the repository root with the project environment active.

```sh
python -m unittest discover -s tests -p test_editable_trackers.py
```

The [roadmap](../../ROADMAP.md) leaves three checks open.

1. Verify Gaston’s actual Word formatting and custom PDF fields, including preservation of the first page when appending Classic page two.
2. Exercise third-party permissions, edition-specific lookups and recalculation in a live update.
3. Run fresh creation separately and check dialogue, layout selection, spell states, full sourced appendix text, draft review, overflow and editability.

See [v3 changes](changes-v3.md) for upload intake, approved copies and the handwritten level-up test.
