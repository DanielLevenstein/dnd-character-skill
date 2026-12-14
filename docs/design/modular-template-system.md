# Modular template system design

14 December 2026 · Status: draft for review

This is the design for how character sheets are assembled from templates and pages: the full layouts, the standalone pages that can be added to an existing sheet, how pages combine, and how Dynamic sections and their minimum sizes work. Implementation should follow this document. Where the code disagrees with it, change the code or raise the difference, rather than improvising.

Every rule carries one of these labels:

- **Decided**: the project owner has settled it, or it is how the released templates and scripts already work.
- **Proposed**: a direction written down here, not yet agreed. Do not build it until it is marked Decided.
- **Open**: needs a decision from the project owner before anyone builds it.

Related: [ROADMAP](../../ROADMAP.md) (P2, Modular Template System) · [template README](../../.agents/skills/create-dnd-character-sheets/assets/templates/README.md) · [Dynamic spell pages](../../.agents/skills/create-dnd-character-sheets/references/dynamic-spells.md) · [sheet export](../../.agents/skills/create-dnd-character-sheets/references/sheet-export.md) · [requirements review v2](../specs/requirements-extraction-v2.md) · [changes v1](../changes/changes-v1.md)

## 1. Where the work stands

The standalone pages, `build_page_templates.py` and Fancy v5 exist on `experiment/character-consistency-v1` (see its `CHANGE_LIST.md`). They are **not** on `feature/character-consistency`, which has the full layouts only. Section choice and the quarter-page minimum are written as instructions on that branch but are not implemented in `layout_appendix.py` anywhere.

| Part | `experiment/character-consistency-v1` | `feature/character-consistency` |
| --- | --- | --- |
| Full layouts (Default, Fancy v4, Dynamic v0 to v2, Extended) | Yes | Yes |
| Six standalone pages and `build_page_templates.py` | Yes | No |
| Fancy v5 | Yes | No |
| Update rules for adding and swapping pages | Instructions only | No |
| Dynamic section choice and minimum area | Instructions only | No |
| 7 pt text floor in `layout_appendix.py` | Yes | Yes |

**Open.** Whether to bring the v1 experiment's template work onto this branch as it is, or rebuild it against this design.

## 2. Principles

**Decided.**

1. **Protect the player's sheet.** On an update, keep the player's existing pages and change only what the update needs. Tell the player which pages will be added, replaced or removed and why, and get agreement before replacing any page they have.
2. **New characters stay simple.** New-character creation keeps the existing dialogue and the template selection table, and gets one whole layout. Standalone pages and page mixing are for updates only. The new-character dialogue gains no update-only questions.
3. **Full templates are the source of truth.** Standalone pages are cut from the full templates by a script. Edit the full template and rebuild; never edit a cut page or a derived template (Fancy v5) directly.
4. **Every version is kept.** A new template version never deletes an older one. The skill uses the latest unless the player asks for an older one.
5. **Fields stay independent and editable.** Every page added to a sheet keeps working form fields, and no two pages in one PDF share a field by accident.
6. **Fancy and Dynamic are separate layouts.** Dynamic is not a variant of Fancy and is not called "Fancy Dynamic". For a new character the skill never substitutes one for the other.

## 3. Building blocks

### 3.1 Base sheets

**Decided.**

| Base | File | Pages | Page size |
| --- | --- | --- | --- |
| Classic (2014) | `dnd-5e-2014-character-sheet-fillable.pdf` | 3 (main, backstory and details, spells) | 612 × 792 |
| Modern (2024) | `dnd-5e-2024-character-sheet-fillable.pdf` | 2 | 603 × 774 |

### 3.2 Full layouts

**Decided.** These are the layouts a new character chooses from. Each is a base sheet plus, optionally, an appendix.

| Layout | Appendix | Used for |
| --- | --- | --- |
| Default Classic / Modern | None | Base sheet only |
| Fancy Classic / Modern | `Character Template Fancy.v4.pdf` (4 pages) | Populated Fancy exports |
| Dynamic Classic / Modern | `Appendix Template Dynamic` v2 for exports, v1 for blank downloads | See section 5 |
| Extended PDF | Rendered by `layout_appendix.py` from `Appendix Template Extended.docx`, styled after `Appendix Template Extended.pdf` | Long appendices in Extended style |
| Extended Word, Custom Word, Custom PDF | Word notes template or the player's file | Player-owned documents |

Fancy v4 pages: Character Abilities, two spell pages (cantrips and 1st level, then two continuation columns), Backstory and Sources. All Fancy pages are 603 × 774.

Fancy v5 (**Decided**, on the v1 experiment branch) is v4 plus a Fancy-style Equipment & Session Notes page before Full Backstory, with fields `Appendix_SessionNotes`, `Appendix_AdditionalEquipment` and `Appendix_MagicItems`. It is used only for the blank `Classic-Fancy-Sheet.pdf` and `Modern-Fancy-Sheet.pdf` downloads. Populated Fancy exports stay on v4. `build_page_templates.py` builds v5 from v4.

### 3.3 Standalone pages (modules)

**Decided.** Six reusable pages, used only when updating an existing character. Five are cut from full templates; the sixth is drawn by the script because no full template has it.

| Module | File | Cut from | Fields | Size |
| --- | --- | --- | --- | --- |
| Classic Backstory | `Page Classic Backstory v1.pdf` | Classic sheet, page 2 | Same as the Classic sheet: `backstory`, `appearance`, `treasure`, `allies_and_organizations`, ... | 612 × 792 |
| Spell List (Dynamic) | `Page Spell List Dynamic v1.pdf` | Dynamic v1, pages 2 to 5 (Cantrips, Levels 1 to 3) | `Dynamic_*` | 612 × 792 |
| Spell List (Fancy) | `Page Spell List Fancy v1.pdf` | Fancy v4, pages 2 to 3 | `Appendix_*` | 603 × 774 |
| Character Abilities | `Page Character Abilities v1.pdf` | Dynamic v1, page 1 | `Dynamic_*` | 612 × 792 |
| Full Backstory | `Page Full Backstory v1.pdf` | Dynamic v1, page 6 | `Dynamic_FullBackstory`, `Dynamic_Sources` | 612 × 792 |
| Equipment & Session Notes | `Page Equipment and Session Notes v1.pdf` | Drawn by `build_page_templates.py` | `EquipmentNotes_*` | 612 × 792 |

A spell list module is the whole Dynamic or Fancy spell appendix, not the Classic sheet's spell page. The release copies every page into `dist/templates/pages/`; the full blank downloads do not change.

**Open.** The Character Abilities and Full Backstory modules are cut from Dynamic, so they always look like Dynamic. Should a Fancy sheet get Fancy-styled versions of these pages instead?

## 4. Composing a sheet

### 4.1 New characters

**Decided.** One whole layout from the template selection table. No standalone pages, no page mixing, no switch from Fancy to Dynamic even when the spells would need a third Fancy page. The only exception is a layout the player names explicitly.

### 4.2 Updates to an existing character

**Decided.** The model may add or swap individual pages from any template, as the update needs:

| Need | Rule |
| --- | --- |
| More room for equipment or notes | Offer Equipment & Session Notes (section 6). |
| Spells, no spell pages yet | The spell list the player named. Otherwise Fancy when all spells fit on its two pages (some overflow between columns is fine), Dynamic when Fancy would need a third page. |
| Spells, sheet already has Fancy spell pages that would now need a third page | Replace them with the Dynamic spell list, with the player's agreement. |
| Character Abilities, Classic Backstory or Full Backstory | Add the page when the sheet lacks it and the update has content for it. |
| Dynamic sheet | The model chooses which Dynamic sections to include (section 5.5). |

Steps, in order:

1. Decide the pages to add, replace or remove, and tell the player why.
2. Get the player's agreement for any page that replaces one they have.
3. Rename fields with a `_2` suffix when an added page shares field names with a page already in the sheet. (A page that keeps its full template's field names shares values with that template when both are in one PDF.)
4. Append pages into the opened sheet with `insert_pdf`. Inserting into an empty document drops the widgets.
5. Do the final border pass (4.4).
6. Save as the next numbered draft and follow the normal approval workflow.

### 4.3 Page order

**Decided** for full layouts: base sheet, Character Abilities, spell pages, then Backstory and Sources last. In Fancy v5 the Equipment & Session Notes page goes before Full Backstory.

**Proposed** for mixed sheets, following the same pattern: base sheet pages (with Classic Backstory where the Classic sheet would have it), Character Abilities, spell list, Equipment & Session Notes, Full Backstory and Sources. The v1 experiment instead appends Equipment & Session Notes after the last page, so these two rules need reconciling.

### 4.4 Final border pass

**Decided.** Pages from different templates look different: the Classic sheet has its own art, Dynamic pages use plain double rounded boxes, and Fancy pages have a coloured page frame and the Modern page size. Before the player sees an assembled sheet, render every page and make page borders, box frames and page size consistent across the document.

**Open.** What "consistent" means in practice: which page size wins when Fancy (603 × 774) pages join a Classic (612 × 792) sheet, and whether borders are redrawn to match the base or the majority of pages.

## 5. Dynamic layout

### 5.1 Purpose

**Decided.** Dynamic gives every spell its own field: a bold name field and a description field per spell, so one spell can be edited, replaced or removed without disturbing the others. It also holds the character's abilities, editable slot trackers, and the backstory with sources.

### 5.2 Versions

**Decided.**

| Version | File | Pages | Role |
| --- | --- | --- | --- |
| v0 | `Appendix Template Dynamic v0.pdf` | 2 | The original 7 December layout. Kept for reference, on request only. Not used by the scripts. |
| v1 | `Appendix Template Dynamic v1.pdf` | 6 | A static page per spell level. Blank `dist` downloads, the standalone pages, and `"spell_layout": "pages"`. |
| v2 | `Appendix Template Dynamic v2.pdf` | 3 | Flowing spell levels. Populated exports (`"spell_layout": "flow"`, the default). |

v1 and v2 use the same field names.

### 5.3 Pages

**Decided.** The v1 template has, in order:

1. **Character Abilities**, in Fancy's arrangement drawn in Dynamic's style: Racial Abilities above Background on the left, Class Abilities on the right, Feats & Magic Items across the bottom.
2. **Cantrips.**
3. **Level 1.**
4. **Level 2.**
5. **Level 3.** The Level 1 to Level 3 pages are reused for higher levels.
6. **Backstory & Sources**: Full Backstory, then Sources.

One template set serves both Classic and Modern. A subtitle field (`_Base`) reads `Classic base layout` or `Modern base layout`. Dynamic spell pages go after Character Abilities and before Full Backstory; when neither spell entries nor slot pools apply, they are left out.

### 5.4 Spell level blocks

**Decided.** Each level starts with the full **DETAILED SPELLS - CANTRIPS** or **DETAILED SPELLS - LEVEL N** header, carrying Spellcasting Ability, Spell Save DC, Spell Attack Bonus and the base subtitle. Every leveled spell level has one editable **Slots Total** and **Slots Expended** pair; cantrips have none.

- Give a slot count when it is known; otherwise leave the fields blank and editable, including for a level with no slots of its own (a Warlock's Level 1 spells cast with Pact Magic slots).
- Free once-per-rest castings count as slots of their level. Pact Magic gets its own pair in the panel matching its slot level.
- Preserve recorded expenditure, use 0 on a fresh sheet, and leave an unknown existing count unset.

The blank template has one Spells field per level page for players writing by hand. When the skill renders a character, `layout_appendix.py` splits that area into a bold name field and a description field per spell. Prepared spells come before unprepared spells within a level, each with its complete sourced text.

**v1 (static)** gives each spell level a full page, so blank downloads leave room to write. **v2 (flowing)** starts each level's header directly below the previous level's last spell, and is used for every populated export.

### 5.5 Choosing sections and minimum sizes

**Decided (14 December).** On a Dynamic sheet, the model chooses which sections to include: Character Abilities, each spell level, Equipment & Session Notes, Full Backstory and Sources. It includes a section when the character has content for it and leaves out empty ones.

**Decided.** Every included section area has a minimum size so it stays usable for writing by hand:

- at least a quarter of the page's usable height, and
- text never below 7 pt.

The 7 pt floor is already enforced: `layout_appendix.py` shrinks body text toward `MIN_SIZE = 7` and reports an overflow instead of going smaller. The quarter-page minimum is not implemented yet.

**Open.** Whether section choice and the minimum area also apply to new characters, or only to updates. They are limited to updates "for now". Questions to settle:

1. Does a new character's Dynamic export choose its own sections, or always include every applicable section?
2. If new characters are included, does the quarter-page minimum apply the same way?
3. For a section that holds several blocks (for example a long spell level), is the minimum measured for the section as a whole or for each block?

**Proposed.** Until decided, keep both rules limited to updates, so new characters keep one whole layout with every applicable section.

## 6. Equipment & Session Notes page

This page was drafted as "Campaign Loot & Lore" and renamed before release.

**Decided.**

- Offered only when updating an existing character, never during creation, and only when the sheet is getting tight: entries would have to shrink below a readable size, spill past their box, or already sit in margins or other sections.
- Asked once per update, in the project owner's wording: "I noticed space on your current character sheet is getting a bit tight. Would you like me to append a fresh page to it to keep track of campaign loot and lore information?" Appended only on yes.
- Layout: session notes and lore on the left (`EquipmentNotes_SessionNotes`), additional equipment on the right, one item per line (`EquipmentNotes_AdditionalEquipment`), magic items across the bottom (`EquipmentNotes_MagicItems`), and the character name in the header (`EquipmentNotes_Character`). Every box is a plain multiline field.
- Currency stays only in the base sheet's coin boxes. The page has no coin boxes.
- Before moving entries already on the sheet, say what will move and get agreement. Leave a "See Equipment & Session Notes page" note in the sheet's Equipment box.
- A second copy for overflow gets `_2` field names.

**Open.** An earlier description of the Fancy v5 page put coins and loot on the right. The released design has no coin boxes. Confirm that currency stays only on the base sheet.

## 7. Building and releasing templates

**Decided.**

- `build_page_templates.py` (repository root) cuts the five standalone pages from the full templates, draws Equipment & Session Notes, and builds Fancy v5 from v4. Cut pages keep their form fields: the script uses `select()` and rebuilds the AcroForm field list, because inserting into an empty document drops widgets.
- After editing a full template, re-run the script. Never edit a `Page ... v1.pdf` or Fancy v5 directly.
- `release_skill.py` builds the ZIP, runs `generate_blank_sheets.py` for the seven blank downloads, and copies the standalone pages to `dist/templates/pages/`.
- Blank downloads: Default, Fancy and Dynamic for each base, plus `Extended-Character-Notes.docx`. Dynamic downloads use v1.

## 8. Verification

**Decided.** For every assembled or exported sheet:

- Reopen the PDF. Check every spell name, heading and paragraph against the source, including higher-level and cantrip-scaling text, and check for clipping.
- Type into a base field and an appendix field in a disposable copy, save, reopen, and confirm both persist and are independent. Do the same for every slot tracker and every `_2` page.
- Check page sizes and borders after the final border pass.
- For a release, check all seven blank downloads and every standalone page, and confirm the ZIP contains the current skill and scripts.

The roadmap item "Validate the six standalone update modules" covers explicit selections, replacements, field independence, borders and page sizes.

## 9. Open decisions

| # | Decision | Section |
| --- | --- | --- |
| 1 | Do section choice and the quarter-page minimum apply to new characters, or only updates? | 5.5 |
| 2 | How is the minimum measured for a section holding several blocks? | 5.5 |
| 3 | Bring the v1 experiment's template work onto this branch as is, or rebuild against this design? | 1 |
| 4 | Page order in mixed sheets, especially where Equipment & Session Notes goes | 4.3 |
| 5 | What the final border pass standardizes on (page size, border style) | 4.4 |
| 6 | Fancy-styled Character Abilities and Full Backstory modules for Fancy sheets? | 3.3 |
| 7 | Confirm currency never appears on the Equipment & Session Notes page | 6 |
