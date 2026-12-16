# Modular appendix: design

16 December 2026 · First draft for review · Target: a release after Christmas 2026

Input: the draft section 10 written for `modular-template-system.md` on 16 December and then taken back out (registry, `compose_sheet.py`, measured overflow, migration, tests). Its content is folded in here, so that doc stays unchanged.

Related: [Modular template system](modular-template-system.md) (the rules: which pages exist, when they are offered, page order, minimum sizes) · [ROADMAP](../../ROADMAP.md) P2 · [sheet export](../../.agents/skills/create-dnd-character-sheets/references/sheet-export.md) · [Fancy appendix workflow](../../.agents/skills/create-dnd-character-sheets/references/editable-appendix.md)

## How this document differs from the template system doc

`modular-template-system.md` says **what** the skill must do: the layouts and pages, when each is used, the order of pages, the 7 pt floor and quarter-page minimum, and what the player is asked. It is close to a specification, and its rules carry Decided, Proposed and Open labels.

This document says **how** to build it: the components, the interfaces between them, how data flows from the Character Notes to the finished PDF, what we considered and rejected, how to get there from today's code without breaking existing sheets, and what could go wrong. Where the two disagree on a rule, the template system doc wins. Where this document proposes a rule the other doesn't have, it is listed under Open questions instead of being decided here.

## 1. Summary

Today each appendix (Extended, Fancy, Dynamic) is a whole, fixed template with its own code path. This design breaks every appendix into **modules**: a page or group of pages with its own fields, its own content source and its own renderer. A sheet becomes a **sheet plan**, the base sheet plus an ordered list of modules. One new script, `compose_sheet.py`, reads the plan and assembles the PDF. Today's full layouts become fixed plans, so new characters get exactly the same sheets they get now. Updates can then add, swap or repeat single modules, which is what overflow, the Equipment & Session Notes page and spell list swaps need.

## 2. Background

### 2.1 Why now

- **Updates outgrow the sheet.** A character gains spells, loot and notes over a campaign. The Modern sheet has no Treasure box, so extra items go under Equipment (Daniel, 16 December) and the appendix pages are meant to absorb what doesn't fit. Nothing today can add one page to an existing sheet.
- **Pages can't be reused.** The Dec 14 standalone pages (Loot & Lore, renamed Equipment & Session Notes, plus five pages cut from the full templates) were made by `build_page_templates.py` on the v1 experiment branch. They work as files, but no script knows how to place them, rename their fields or order them.
- **Section choice has nowhere to live.** The decided rule that a Dynamic sheet includes only the sections a character has content for, each at least a quarter page, is written as an instruction to the model. No code enforces it.

### 2.2 What was deferred

Daniel deferred the refactor past the Christmas 2026 release (16 December). The release ships the full layouts as they are. This document is the plan for the release after.

## 3. Goals and non-goals

### Goals

1. A single way to assemble any appendix: base sheet plus an ordered list of modules.
2. Add, replace or repeat one module on an existing sheet without touching the player's other pages or fields.
3. Overflow is measured by code, not guessed by the model, so the skill knows when to offer an extra page.
4. Rules that are now only instructions (section choice, quarter-page minimum, page order, `_2` field names) are enforced in one place.
5. No change for new characters: every existing layout renders field-for-field the same.
6. Adding a new page type means adding a template, a registry entry and at most one renderer, not editing three scripts.

### Non-goals

- Appendices on Christmas or custom templates. They are whole sheets and stay that way (Daniel, 16 December).
- Changing Word output (Extended Word, Custom Word, Character Notes).
- Redesigning any template's look. Modules reuse the existing artwork.
- Letting new characters mix pages. New characters still pick one whole layout.
- A general PDF layout engine. Renderers stay specific to the styles we ship.

## 4. Current architecture

### 4.1 Components

| Component | Role today | Appendix knowledge it holds |
| --- | --- | --- |
| `fill_base_sheet.py` | Fills Classic, Modern or Christmas from the notes and JSON | Shrinks multiline text down to 6 pt silently; Modern overflow goes into Equipment (`modern_treasure()`) |
| `layout_appendix.py` | Draws a model-written page spec on the Dynamic (v1 or v2) or Extended style | `"template"` switch in `Writer.render`; template paths, page numbers (`DYNAMIC_CANTRIPS_PAGE`, `DYNAMIC_BACKSTORY_PAGE`) and geometry (`width, room, extra`) are constants; fields named `appendix_001...` or kept from the template (`Dynamic_*`) |
| Fancy v4 appendix | Filled by the model following `editable-appendix.md` | No skill script. Only the test suite has a filler (`render_fancy` in `tests/e2e_fixture_v1.py`) |
| `pdf_spell_names.py` | Bold spell names, split spell fields | Separate Fancy (rich text) and Dynamic/Extended (split fields) paths |
| `generate_blank_sheets.py` | Blank downloads: base plus appendix, with footer page numbers fixed | Which appendix version goes with which download |
| `build_page_templates.py` (v1 experiment branch only) | Cuts standalone pages, draws Equipment & Session Notes, builds Fancy v5 | Page ranges per source template |
| `sheet_text.py`, `file_safety.py` | Remove internal notes; numbered, never-overwritten saves | None (shared by every path) |

### 4.2 Data flow

```
Character Notes (.md) + JSON companion
        |
        v
fill_base_sheet.py ---------------------------> filled base PDF
        |                                             |
        |   model writes appendix spec (JSON)         |
        |          |                                  |
        |          v                                  v
        |   layout_appendix.py (Dynamic / Extended) --+--> sheet + appendix PDF
        |                                             |
        |   model fills Fancy v4 by hand -------------+--> sheet + Fancy PDF
```

The layout name in the JSON (`Dynamic Modern`, `Fancy Classic`, ...) decides which branch runs. The model is the only thing that knows the whole sheet.

### 4.3 Problems with the current shape

1. **Three appendix paths.** Dynamic and Extended share a renderer, Fancy has none in the skill, and blank downloads have a third assembly step. A fix to one (page numbering, field rebuild, border handling) has to be made three times.
2. **The renderer is keyed by layout, not by page.** `Writer` decides everything from `spec["template"]`. It can't draw "a Dynamic spell list after a Fancy abilities page".
3. **Field names can collide.** Pages that keep their template's names (`Dynamic_*`, `Appendix_*`) share values with another copy of the same page in one PDF. Generated names restart at `appendix_001` on every run, so a second appendix added on a later update would collide with the first.
4. **Overflow is invisible on the base sheet.** `fill_base_sheet.py` shrinks to 6 pt and carries on, while the appendix floor is 7 pt and raises `Overflow`. The skill has no signal that a base-sheet box is too full.
5. **Geometry is buried.** Page sizes, usable heights and box positions are literals in the code, so the quarter-page minimum has no number to be measured against.

## 5. Proposed design

### 5.1 Concepts

- **Module.** A reusable unit of appendix: one or more template pages, the fields on them, the Character Notes content that fills them, and the renderer that draws it. Examples: `abilities-dynamic`, `spells-dynamic`, `spells-fancy`, `equipment-notes`, `full-backstory`, `classic-backstory`, `extended-text`.
- **Module instance.** One use of a module in one sheet. A module can appear more than once (a second Equipment & Session Notes page); each instance has an index starting at 1.
- **Sheet plan.** The base sheet plus an ordered list of module instances, with their content. It is the single input to assembly.
- **Layout.** A named, fixed sheet plan recipe. `Dynamic Modern` = Modern base + `abilities-dynamic` + `spells-dynamic` + `full-backstory`. Every layout in the template selection table becomes one.
- **Style.** The visual family a module belongs to (Dynamic, Fancy, Extended, Classic), used by the border pass and by the rule that a sheet's added pages match its existing style where a matching module exists.

### 5.2 Components

```
                 modules.json (registry)
                        |
Notes + JSON --> plan builder --> sheet plan (JSON) --> compose_sheet.py
   (model or      (layout recipe,                         |  for each instance:
    fixed recipe)  or model on update)                    |    renderer.measure()
                                                          |    renderer.render()
                                                          |    rename fields
                                                          |    append pages
                                                          v
                                               border pass -> sheet_text check
                                                          -> file_safety save
```

**Module registry: `assets/templates/modules.json`.** Data, not code. One entry per module:

```json
{
  "id": "spells-dynamic",
  "style": "dynamic",
  "source": {"template": "Appendix Template Dynamic v2.pdf", "pages": [0, 2]},
  "renderer": "dynamic_spells",
  "field_prefix": "Dynamic_",
  "content": ["spells"],
  "page_size": [612, 792],
  "usable": {"top": 92, "bottom": 742},
  "min_section_height": 0.25,
  "repeatable": true,
  "new_character": true
}
```

The registry replaces the template constants in `layout_appendix.py`, the page ranges in `build_page_templates.py` and the version choices in `generate_blank_sheets.py`. Layout recipes live in the same file under `"layouts"`.

**Renderers.** Each draws one module style. They are carved out of today's code, not rewritten:

| Renderer | From | Draws |
| --- | --- | --- |
| `dynamic_abilities` | `Writer.dynamic_boxes`, `dynamic_page` | Character Abilities boxes and continuations |
| `dynamic_spells` | `Writer.flow_spell_page`, `dynamic_spell_page` | v2 flowing or v1 per-level spell pages with slot pairs |
| `dynamic_backstory` | `Writer.dynamic_backstory_page` | Full Backstory and Sources |
| `extended_text` | `Writer.extended_page` | Extended-style banded sections |
| `fancy` | `render_fancy` in `tests/e2e_fixture_v1.py` | Fancy v4 abilities, spell columns, backstory |
| `fixed_fields` | new, small | Pages whose layout never changes (Equipment & Session Notes, Classic Backstory): fill named fields only |

All renderers share one interface:

```python
class Renderer(Protocol):
    def measure(self, content: ModuleContent, geometry: Geometry) -> Measure:
        """Pages needed, height per section, and any section that would go below 7 pt.
        Pure: opens no output file."""

    def render(self, document: pymupdf.Document, content: ModuleContent,
               instance: Instance) -> list[int]:
        """Append this instance's pages to the open sheet and return their page numbers.
        Field names come from instance.field_name(local_name)."""
```

`measure` is new and is what makes overflow visible. It reuses the height code already in `layout_appendix.py` (`appendix_height`, `pagination_blocks`).

**Composer: `scripts/compose_sheet.py`.** Takes the filled base PDF, a sheet plan and the notes; writes the next numbered draft. Steps:

1. Validate the plan against the registry: known modules, allowed on this base (never on Christmas or custom), allowed for a new character, non-empty content, order rule.
2. `measure` every instance. Stop with a report if a section would go below 7 pt or below its minimum height, naming the module and section (same exit code 2 as `layout_appendix.py` today).
3. `render` each instance into the opened base document. Insert with `insert_pdf` into the opened sheet, never into an empty document, which drops widgets.
4. Rename fields for instances 2 and up, and give generated fields a per-instance prefix (5.4).
5. Rebuild the AcroForm field list (`register_widgets`), fix footer page numbers (from `generate_blank_sheets.py`), run the border pass.
6. Run `sheet_text.py` cleaning and check, then save through `file_safety.py`.

**Base-sheet overflow report.** `fill_base_sheet.py` gains a `--report` output: for each multiline field, the size it had to shrink to and whether it fell below 7 pt. It still fills the sheet as today. The report is what lets the skill make the one-time Equipment & Session Notes offer from evidence.

**Border pass.** One function, run last, that makes page size and frame consistent. Its policy is open decision 5 in the template system doc (section 4.4); the design only fixes where it runs and that it reads `page_size` and `style` from the registry.

### 5.3 The sheet plan

```json
{
  "name": "Gaston",
  "base": "modern",
  "layout": "Dynamic Modern",
  "mode": "update",
  "existing_pages": 4,
  "modules": [
    {"id": "spells-dynamic", "instance": 1, "action": "keep"},
    {"id": "equipment-notes", "instance": 1, "action": "add",
     "content": {"session_notes": "...", "additional_equipment": "...", "magic_items": "..."}}
  ]
}
```

- `mode: "new"` plans come from the layout recipe. The model only supplies content, as it does today.
- `mode: "update"` plans are written by the model after the player agrees to the change. `action` is `keep` (leave the player's existing pages untouched), `add`, `replace` or `remove`. The composer refuses `replace` and `remove` unless the plan carries `"approved": true`, which the skill sets only after the player says yes.
- Content uses the same section shape the `layout_appendix.py` spec uses today (`heading`, `text`, `spell_names`, `slots`, `box`), so the model's writing job doesn't change.

### 5.4 Field naming

Every field gets a name that is unique in the sheet and stable across saves:

- **Instance 1 keeps today's names** (`Dynamic_FullBackstory`, `EquipmentNotes_SessionNotes`, `Appendix_*`). Existing sheets, tests and the blank downloads keep working.
- **Instance 2 and up** add the decided `_2`, `_3` suffix, using `field_prefix` to find the fields to rename.
- **Generated fields** (today `appendix_001`) become `{module}_{instance}_{nnn}`, for example `spells-dynamic_1_014`. They no longer restart at 001 on a later update.

### 5.5 Updating an existing sheet

1. Read the player's PDF. Identify which modules it already has by field names and page titles (a small `identify` helper next to the registry). Pages that match nothing are kept as they are and never renumbered or restyled.
2. Fill the base sheet with `--report`. If any box falls below 7 pt, or the model sees entries in margins on a photo, the skill makes the one-time offer in Daniel's wording.
3. On yes, the model writes an update plan. `compose_sheet.py` measures it and either assembles it or reports what doesn't fit.
4. The player reviews the numbered draft through the normal approval flow.

### 5.6 What happens to `layout_appendix.py`

It stays as a thin wrapper for one release. Its spec is converted to a sheet plan (`template: dynamic` becomes the Dynamic recipe, `extended` the Extended recipe) and passed to `compose_sheet.py`. SKILL.md and `sheet-export.md` switch to the new command in the same change. The wrapper is removed in the release after.

## 6. Alternatives considered

| Alternative | Why not |
| --- | --- |
| **Keep whole templates and add variants** (Dynamic with Equipment page, Fancy v5, Fancy with Dynamic spells, ...) | The number of templates multiplies with every page type, and it still can't add one page to an existing sheet. Fancy v5 already showed the cost. |
| **Pre-cut page PDFs only** (`build_page_templates.py` as it is, the model places pages) | Solves reuse of artwork but not field collisions, ordering, measurement or the minimum size. The model would do the bookkeeping, which is where errors have come from. |
| **Let the model lay out every page** (extend the spec format to cover Fancy and base sheets) | Keeps one path but puts geometry, field naming and page order in the prompt, which can't be tested without a model. The tests are meant to check PDF filling, not inference. |
| **Fully namespaced fields everywhere** (`m1.Dynamic_Sources`) | Cleanest, but breaks every existing sheet, the blank downloads and the tests at once. Keeping instance 1's names gets the same safety for new pages. |
| **Render through Word or HTML and convert to PDF** | Tried for Extended and rolled back on 8 December: LibreOffice pagination isn't reliable and the result loses form fields. |
| **One module per section instead of per page** | Finer, but the templates are drawn per page and the quarter-page minimum is per page. Sections stay inside a module's renderer. |

## 7. Migration plan

Each step is its own change, with its own CHANGE_LIST entry and tests, and leaves the skill releasable.

1. **Registry, no behaviour change.** Write `modules.json` for today's modules and layouts. `layout_appendix.py` and `generate_blank_sheets.py` read paths and page numbers from it instead of constants.
2. **Renderer split.** Move `Writer`'s style-specific methods into the renderer classes behind the interface, and promote the Fancy filler out of the test file. Add `measure`.
3. **Composer for new characters.** Add `compose_sheet.py`; full layouts render through their recipes. Gate: every fixture export is field-for-field the same as before (values, names, page count), and rendered pages match.
4. **Base-sheet report.** `fill_base_sheet.py --report`. No change to filled output.
5. **Update plans.** Bring the six standalone pages and `build_page_templates.py` over from `experiment/character-consistency-v1` (or rebuild them from the registry, open question 3 in the template system doc). Turn on `add`, `replace`, `remove`, field renaming and the Equipment & Session Notes offer.
6. **Section choice and minimum size** for Dynamic, enforced in `measure`.
7. **Fancy v5 for blank downloads** built from modules. Remove the `layout_appendix.py` wrapper the release after.

## 8. Testing

- **Equivalence (step 3 gate).** Every v1 fixture in every layout: same field names, same values, same page count, and page images within a small pixel tolerance of the pre-refactor output. Rendered once before step 1 and kept as golden files.
- **Renderer unit tests.** `measure` against known heights; a section one line too long reports overflow; the quarter-page minimum rejects a too-small section.
- **Composer tests.** Unknown module, module on a Christmas sheet, empty content, `replace` without approval: each refused with a clear message.
- **Field independence.** Two Equipment & Session Notes instances in one PDF: type into each in a disposable copy, save, reopen, values stay separate. Same for every slot tracker.
- **Update scenario.** Gaston level 9 on Modern with an Equipment box that overflows: one Equipment & Session Notes page is added, the overflow moves, the Equipment box gets the "See Equipment & Session Notes page" note, nothing is lost, and the player's other pages are byte-identical.
- **Hygiene.** No module output contains internal notes or Model Notes (`sheet_text.py check`). Every save is a new numbered file.
- **Release.** The ZIP contains `modules.json` and `compose_sheet.py`, and the offline suite runs from the extracted ZIP.

## 9. Risks

| Risk | Mitigation |
| --- | --- |
| Equivalence breaks quietly (a font size or box height shifts by a point) | Golden files taken before step 1; image diff, not only field diff |
| Identifying modules in a player's existing PDF fails (renamed fields, flattened pages, a sheet from another tool) | Unmatched pages are kept as they are and never edited; the plan only adds after them |
| PyMuPDF behaviour around widgets (`insert_pdf` into an empty document, parent `/Ff` flags, border width on reload) | Keep the existing workarounds in one shared helper; the composer is the only place that inserts pages |
| The model writes a bad update plan | The composer validates against the registry and refuses rather than guesses |
| Scope creep into a general layout engine | Renderers stay per style; new page types need a template first |
| Mixed page sizes look wrong | Border pass policy decided before step 5 |

## 10. Open questions

Open decisions 1 to 7 in `modular-template-system.md` (section 9) still apply, especially page order for Equipment & Session Notes (4), the border pass policy (5) and Fancy-styled abilities and backstory pages (6). New ones from this design:

1. Should the Fancy filler become a real skill renderer (step 2)? Today the model fills Fancy by hand, so this would change how Fancy exports are made, even if the output is the same.
2. Should the base-sheet floor move from 6 pt to 7 pt to match the appendix, or should 6 pt stay with 7 pt only as the trigger for the overflow offer?
3. On an update, if the player's sheet has a page we can't identify, is "keep it and add after it" always right, or should the skill ask?
4. Is the `"approved": true` flag in the plan enough as a guard on `replace` and `remove`, or should the composer require the player's answer to be recorded in the Character Notes Questions and Answers log first?
5. Should new characters be able to use `repeatable` modules (a second Equipment page on a fresh sheet), or is that update-only like the rest?
6. Should `modules.json` ship in the ZIP with the templates, or stay with the build scripts only? This design assumes it ships, because `compose_sheet.py` reads it at run time.
7. When Modern Equipment overflows and the player agrees to a new page, does the overflow move as a block, or does the player choose each item?
8. Which release gets this refactor?
