# Skill links to example PDFs that were removed

**Found:** 2026-12-19 · `develop` (working tree)\
**Status:** Fixed on `develop` in the working tree. The ZIP was rebuilt from source.

## Resolution

Removed links to the deleted examples from the Fancy workflow, export instructions and template inventory. The [shared appendix guide](../../.agents/skills/create-dnd-character-sheets/references/export/appendix.md) now includes the detailed spell rules. The [export core](../../.agents/skills/create-dnd-character-sheets/references/export/core.md#first-draft) preserves the main-sheet backstory rule. The packager and candidate verifier walk nested references without depending on the examples directory. [Regression tests](../../tests/unit/test_skill_links.py) check relative destinations, headings, layout routing and byte limits.

## What happened

On 2026-12-19 Daniel decided to delete the four Fancy example sheets from `assets/examples/` to reduce the skill's size. They were 1.10 MB of the 2.38 MB ZIP (46%). The PDFs are deleted. The original report identified three files that sent the model to them.

| File | Line | Dangling reference |
| --- | ---: | --- |
| `assets/examples/README.md` | 7–10, 12 | Links to all four PDFs; also mentions "the Mara samples" and "Fancy v3 sheets", which were already missing |
| `references/editable-appendix.md` | 33 | "See [Bera's Fancy v3 example](../assets/examples/Bera-Stonewick-Character-Sheet-Fancy.pdf)" |
| `references/sheet-export.md` | 27 | "[sample spell sections](../assets/examples/README.md)" — the README now only points at missing files |

## How to reproduce

1. Install the skill from source on `develop` after the deletion.
2. Ask for a Fancy sheet for a level 3 cleric with enough spells to overflow the first appendix page.
3. When the model reaches the Fancy appendix step it follows `editable-appendix.md` step 2 and tries to open `Bera-Stonewick-Character-Sheet-Fancy.pdf`.

**Expected:** the instructions describe the layout on their own and name no missing file.\
**Before the fix:** the model makes a failed file read (an extra round trip) and may stop to report the missing example.
