# Fancy Modern leaves the second spell continuation page empty

**Open · PDF rendering · Reproduced December 20, 2026**

New Light, a level 2 Aasimar Druid with six cantrips and seven prepared spells, has all 13 names on the base sheet. The seven-page Fancy Modern export omits **Longstrider, Speak with Animals and Bless** from the detailed appendix. Page 6 retains the template's Level 2 and Level 3 labels, placeholder identity and empty spell columns. The backstory still appears on page 7.

The export used [render_fancy in the repository fixture helper](../../tests/fixture_population.py) with the bundled Fancy v4 template. Reproduction confirms this path. Other renderers and the standalone distribution have not been tested for this defect.

## Reproduce

From the repository root with the project Python environment, run

```sh
PYTHONPATH="tests:.agents/skills/create-dnd-character-sheets/scripts" python3 docs/bugs/evidence/new-light-fancy/reproduce.py
```

Verified at commit `179093a` on macOS with Python 3.11.9 and PyMuPDF 1.28.2. The [replay](evidence/new-light-fancy/reproduce.py) uses the surviving Fancy Modern notes, companion data and expanded ability fields alongside it. The New Year fixture alone lacks the full spell text needed for this pagination.

Each run prints a fresh path under `output/test/` and retains the PDF and rendered pages before validation. The failing run exits with `ValueError: Spell 'Longstrider' must appear in full in one appendix field.`

[Reproduced page 6](evidence/new-light-fancy/reproduced-page-6.png) shows the failure. The [original draft was overwritten](new-light-draft-overwrite.md). This image comes from a new render.

## Findings

- The renderer inserts the same continuation template twice. On the second insertion, PyMuPDF disambiguates duplicate field names. For example, the replay produced `Appendix_SpellContinuation_Left [1340]` where the value map expects `Appendix_SpellContinuation_Left`. The suffix can vary.
- Exact lookup skips the renamed fields. Only four of ten page 6 text fields contain values, all template defaults. Both spell columns are empty.
- In an isolated diagnostic run, matching the original names for filling restored all three missing spells to the rendered page. The validator still rejected Longstrider because its own full-name pattern excluded the renamed columns. The renderer and validator both need to recognize repeated pages.
- Regrouping spells into four columns avoided the second continuation in the delivered six-page draft. This workaround leaves the repeated-page defect open.

## Acceptance criteria

1. Exercise at least two insertions of the continuation template. Keep each PDF field independently editable, including after saving and reopening.
2. Verify all 13 detailed spell entries appear once, in full, with the correct headings, casting data and no leftover template text. Editing a later column must leave earlier columns unchanged.
3. Check stored values and visible text on every continuation. Verify that a deliberately emptied column still fails validation.
4. Confirm the final backstory, sources and page numbering remain intact. A shorter export alone does not exercise the failure.
