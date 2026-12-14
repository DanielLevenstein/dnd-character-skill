# Change List

Newest first. Every change to the skill, its templates, scripts, tests or release goes here in the same change that makes it.

## Unreleased (develop, uncommitted)

### Context consolidation experiment docs
- Added `docs/specs/requirements-extraction.md`: Daniel's stage 1 requirements extraction document, saved verbatim from his message. The text as received ends mid-sentence in section 3.2.
- Added `docs/specs/requirements-extraction-prompt.md`: the stage 1 requirements-extraction prompt, copied verbatim (first saved in `docs/`, moved to `docs/specs/` by Daniel).
- Added `docs/changes/develop-changes-summary.md` (moved from `docs/` by Daniel): stage 2 summary of the develop changes (committed vs `origin/main` plus uncommitted work), written in multiple passes after the Offline Recurrence paper (arXiv:2605.26099) and ending in a persistent state of at most 350 tokens.

### Standalone appendix pages
- Added standalone fillable page templates in `assets/templates/`: `Page Classic Backstory v1.pdf`, `Page Spell List Dynamic v1.pdf` (Dynamic v1's four spell pages), `Page Spell List Fancy v1.pdf` (Fancy v4's two spell pages), `Page Character Abilities v1.pdf`, `Page Full Backstory v1.pdf` and `Page Equipment and Session Notes v1.pdf`. The full sheet downloads are unchanged.
- Added `build_page_templates.py` (repository root). It cuts five of them out of the full templates, so the full templates stay the source of truth, and draws Equipment & Session Notes.
- `release_skill.py` also copies the pages to `dist/templates/pages/`.
- Templates README: new "Standalone pages" section and table rows.
- The spell list module is the full spell appendix from Dynamic or Fancy (Daniel), not the Classic sheet's spell page.
- When the player doesn't pick a spell list, the skill chooses by spell count: Fancy (two pages) when the spells fit on two pages, some overflow allowed; Dynamic (a page per level) when Fancy would need a third page (Daniel).
- Updates to an existing sheet may pick and choose pages from different templates (new section "Add or swap pages when updating a sheet" at the end of sheet-export.md; SKILL.md "Update an existing character"). New character creation is unchanged: the template selection table, whole layouts, "Export a sheet" and the Fancy/Dynamic no-substitution rule are untouched (Daniel).
- Updates to a Dynamic sheet: the model picks which Dynamic sections to include, each with a minimum area (a quarter of the page's usable height, text no smaller than 7 pt). Updates only for now; new-character Dynamic exports are unchanged (pending Daniel's choice).
- SKILL.md "Update an existing character" and the Templates README: when pages are added or swapped, do a final pass that makes the page borders, box frames and page size consistent across the whole document before the player sees it (Daniel).

### Fancy v5 for blank downloads
- New `Character Template Fancy.v5.pdf`: Fancy v4 plus a Fancy-style Equipment & Session Notes page before Full Backstory (fields `Appendix_SessionNotes`, `Appendix_AdditionalEquipment`, `Appendix_MagicItems`; no coin boxes). Full Backstory's printed page number moves from 6 to 7. v4 is unchanged, and its pages are identical in v5.
- The blank `Classic-Fancy-Sheet.pdf` and `Modern-Fancy-Sheet.pdf` downloads now use v5 (`release_skill.py` and `generate_blank_sheets.py` defaults). Fancy exports for characters still use v4, and the templates README now names v4 explicitly for them (Daniel).
- `build_page_templates.py` builds v5 from v4.

### Equipment & Session Notes page
- New optional page for equipment and notes that no longer fit the sheet. Session notes and lore are on the left, Additional Equipment on the right and magic items at the bottom, all as plain fields. There are no coin boxes: currency stays on the base sheet.
- SKILL.md "Offer an Equipment & Session Notes page" (updates only, never during new character creation): the model asks with Daniel's wording, only when the sheet is getting tight, and appends the page only on yes.
- This page was drafted as "Campaign Loot & Lore" and renamed before release.

### Handwritten notes and level-ups
- SKILL.md "Handle handwritten notes": read every handwritten entry; classify each one as equipment, a new ability or a lore note; keep clearly placed entries without asking; look up names (API, house rules, web, allowing misspellings); ask about unknowns with Daniel's wording; never drop or move an entry silently.
- "Update an existing character" now reconciles handwritten updates and confirms the current level before levelling up, so a character is never levelled twice.
- Added the manual test case `tests/fixtures/existing_sheets/typhon-level-up.md`.

### File handling in every environment
- SKILL.md "File handling (every environment)":
  - Uploads are copied as-is to `input/uploads/`.
  - Every generated file goes to `output/` as a new numbered version. The highest number is current, and nothing is replaced in place, running notes included.
  - Word files are always filled from a template.
  - Nothing is published without the player's approval.
  - Content, template and version authority are kept separate.
- New `scripts/file_safety.py` (`init`, `store-upload`, `next-version`, `latest`, `new-version`). Every script that writes output uses `check_new_output`, which refuses to write into input folders or overwrite an existing file.
- `references/file-management.md` rewritten. The chat-workflow, sheet-export, extended-character-sheet and pdf-field-draft references now use `output/` everywhere.
- Rules text and the API cache moved under `output/`.
- New `tests/test_file_safety.py` (9 tests).
- README "Project inputs and outputs" rewritten.

### Earlier uncommitted edits
- No page numbers in source citations.
- Ren Larkin fixture edits.

## Emergency patch (released, PR #11 to main)
- The input/ and output/ file and versioning rules now apply in chat and fresh-folder installs, not only in a standalone project. Branch `patch/chat-file-versioning`.
- Not fixed in this patch: uploads going to `input/`. That fix is on develop.
