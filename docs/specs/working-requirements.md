# Character Creator – Working requirements

**Updated 21 December 2026.** This document governs product behavior. The original v0 extraction of `092a69431705ce86ede04363048ecfe8c95d1320` describes the v0.2.0 source baseline. This working copy incorporates later decisions. Section 6 distinguishes the sources. Archived extractions, implementation notes, and test expectations do not override these requirements.

## 1. Product overview

**R1 · REQUIREMENT** — Help a player turn a concept, partial answers, completed character, or existing sheet into verified fifth-edition character data and requested documents. Support 2014 and 2024 rules, campaign rulings, and approved homebrew. Support guided creation, explicitly delegated creation, corrections, advancement, reformatting, and blank sheets in hosted chat and standalone projects.

## 2. Functional requirements

### Conversation and player control

- **R2 · REQUIREMENT** — Start from supplied choices. Ask the next relevant prerequisite in plain language. Offer eligible options with play consequences and accept alternatives. Group related questions, recap naturally, and allow optional skips. Keep internal stages invisible. Ask for a name early and record a name or clearly marked placeholder before saving.
- **R3 · REQUIREMENT** — Accept direct choices, clear acceptance, and specifically delegated decisions. A goal guides recommendations. Silence, skipped questions, and suggestions confer no authority. Only explicit whole-build delegation permits choosing everything. Preserve constraints, verify, and summarize delegated results. Go directly to export when supplied data suffices.
- **R4 · REQUIREMENT** — Cover concept and campaign, then eligible subclass before dependent abilities and spells, highest available spell level first, then backstory, starting equipment and format. Skip answered or inapplicable questions. Check the rendered draft for population errors and fix them before delivery. Show the first reviewed draft before asking the player about genuinely unanswered fields. Ask about remaining player choices, DM rulings, live state, and optional details separately. Save proposals so later approval refers to specific values. Apply answers to the actual fields and verify again.

### Rules, progression, and play state

- **R5 · REQUIREMENT** — Announce 2024 as the default for a new unspecified build. Preserve an existing edition. Ask about conflicts and revalidate anything affected by an edition change. Default to the 2024 Player’s Handbook for 2024 options. Use matching Basic Rules and SRD, the 2024 DMG for granted items and 2025 Monster Manual for required creatures. Respect campaign restrictions and prior approvals. Check supplied rules, official sources, and errata for named supplements. Verify compatibility and approval for legacy options. Prefer revised options unless the campaign directs otherwise.
- **R6 · REQUIREMENT** — Record starting or target level, advancement method, tracked XP, ordered multiclass levels, species, background, subclasses, feats, languages, proficiencies, expertise, and granted choices. Use authorized score and HP methods and actual rolls. Trace each increase to its grant and source. Preserve imported final scores without inventing a breakdown or applying bonuses twice.
- **R7 · REQUIREMENT** — Whenever a mechanical input changes, including a partial assignment, recalculate affected values and update dependent sections before continuing. A purely cosmetic change such as a name correction does not trigger recalculation. Verify all calculations before every export, including drafts. Check all six modifiers and saves, 18 skills, passive scores, proficiency, initiative, AC, size, movement, HP, Hit Dice by type, senses, defenses and casting totals. Keep conditional effects with their triggers. Reopen dependent choices after changes. Start new characters at maximum HP with no Hit Dice spent unless directed otherwise. Preserve current trackers during revision and advancement unless reset is requested.
- **R8 · REQUIREMENT** — Track packages or purchases, funds, inventory, equipped armor and shield, magic items and attunement. Record attack or save values, applicable damage alternatives and types, reach or range, properties, and mastery for relevant attacks. Check affordability, duplicate grants and missing equipment as answers arrive.

### Spells and abilities

- **R9 · REQUIREMENT** — Obtain cantrip and prepared or known limits from the edition’s class table at the relevant level. Record each grant. Separate cantrips, prepared and unprepared spells. Include always-prepared grants in both prepared and always-prepared lists while excluding them from the limit. Keep excess Wizard spellbook entries unprepared. Track limited free castings separately in notes and represent each use at its spell level on the sheet even without class slots.
- **R10 · REQUIREMENT** — Retrieve matching-edition spell entries through the D&D 5e API. For missing or unreachable entries use original publisher or official SRD text. Use the original matching-edition entry as the source. Never rely on another edition, memory, a summary, or fan text as rules evidence. If unavailable, identify the gap, request a source or text, and continue other work. Restore missing 2014 reaction triggers from the original source before export.
- **R11 · REQUIREMENT** — Record explicit level, source, school, casting time, range, components, and duration per spell. Mark rituals and put triggers on a separate line, including triggered bonus actions. Keep character-specific effects separate. Only compact fields may use a concise summary of verified spell text. Preserve the spell’s mechanics. Include complete sourced spell and ability text in detailed outputs. Keep spell names bold, descriptions regular and entries together on a page. Consolidate citations, campaign rulings, and applicable SRD attribution in Sources. Reuse verified feature text locally and exclude non-SRD book entries from public copies.

### Outputs

**R12 · REQUIREMENT** — When a choice is needed, show Current first with Christmas, the three New Year designs, and Other. Show the Other menu only on request. Accept any named option directly. Skip confirmation once the choice is resolved. Default a new sheet with no preference to Default Modern. Classic or Modern alone selects that Default base. Preserve the existing layout on revision unless changed. For Fancy or Dynamic, use the requested base, then the existing Classic or Modern base, then Modern without another question. Keep rules edition independent of layout. Ask which New Year design or which Extended or Custom format if unspecified. Record each requested format separately. When the current layout is selected or changed, update both working files as specified in R16.

| Layout | Deliverable and selection rules |
| --- | --- |
| Christmas | Christmas holiday PDF. |
| New Year | Midnight Chimes, Festivals or New Life. Each is a separate design. |
| Default | Fillable Classic or Modern base PDF without appendix. Classic lists all spells and marks prepared circles. Modern lists cantrips and prepared spells only. Apply these base rules across layouts. |
| Extended | Editable Word notes or PDF with editable standard appendix. Group cantrips and prepared spells by level, then separate unprepared sections by level. Include full ability entries. |
| Fancy | Classic or Modern plus fixed editable Fancy v4 appendix. Include cantrips and prepared spells only. Duplicate matching pages for overflow. Verify that each detailed spell appears in the rendered appendix and that repeated editable fields are independent. |
| Dynamic | Classic or Modern plus flowing Dynamic v2 appendix. Include every spell by level, prepared first within each level. Give spells independent name and description fields and applicable editable slot trackers. |
| Custom | Clarify Word or PDF. Use an example for Word styling or provide editable notes and abilities. Require the supplied PDF for custom PDF population. Ask before substituting a layout or format. |

- **R13 · REQUIREMENT** — For blank requests, use the bundled generator or documented manual assembly and blank-specific versions. Return requested selections from the six Classic/Modern Default, Fancy and Dynamic PDFs, holiday PDFs and Word notes and abilities. Blank Dynamic uses v1, one page per level.
- **R14 · REQUIREMENT** — Preserve supplied typography, spacing, columns, borders, line weights, and editable controls. Keep independent multiline sections and continuation fields. Recalculate wrapping within usable width. Retain Fancy box dimensions and dividers. Summarize confirmed backstory faithfully on the base and preserve it in full in the appendix. Omit the full section when absent. Check campaign canon when drafting lore.

## 3. Architectural and behavioral constraints

- **R15 · REQUIREMENT** — Preserve each incoming upload under its original name in `input/uploads/` before processing it. Verify byte equality and stop on failure. Use a fresh suffix for collisions. After preserving the original, clarify an uncertain purpose before importing data or making a named copy. For character content, also save a verified copy under the character name with the original extension. Ask if the name is unclear. Rules and layout uploads need only the original backup. Only incoming uploads may add files to input. Keep existing inputs read-only. For layout only, remove sample values from form fields and embedded text in a private copy. Verify appearance and field contents. If cleaning would damage the design, request a blank original or offer a bundled alternative.
- **R16 · REQUIREMENT** — Once named, maintain one working pair per character across layouts, e.g. `output/character_notes/Bob.md` and `output/character_notes/.json/Bob.json`. Save and reopen both across turns. Keep JSON out of visible notes, replies, and player downloads. Preserve template sections and keys. Notes hold selections and prose. Display the current layout in the Markdown notes and keep it synchronized with the layout in the working JSON. Record export history in the log. The working companion stores base fields and calculated values. Never create numbered character JSON snapshots. Apply direct player edits to the working data first, including zeros, cleared fields, and unchecked boxes. Ask about incompatible player edits to the same value before resolving it. After resolving edits, apply R7 to mechanical changes and synchronize the working pair. Use Pending and JSON null for unresolved values. Before export, automatically compare the Markdown and working JSON spell groups, including always-prepared grants. Block export on a mismatch until the groups agree and the check passes. Log questions, actual player words, external origins, skips, recorded changes, and defaults separately. Never populate from the log or attribute generated answers to the player.
  - When the player changes Rowan’s name to Robin, keep both original files and copy the confirmed data into an independent Robin pair. Update the name in both Robin files. Add “Rowan was renamed to Robin.” to both working Markdown logs. Leave Rowan’s other data unchanged and continue with Robin. Never delete or overwrite an existing character to perform a rename. Later edits to either character must leave the other unchanged.
- **R17 · REQUIREMENT** — Update working files in place throughout creation and revision. Freeze numbered history separately. Keep sources and feedback under character_notes and deliverables under character_sheets, beneath output in the project or available chat workspace. Keep JSON and logs hidden. Generate the separate Character Abilities document only when a detailed export requires it or the player explicitly requests it. Generate fresh field data for each layout. Preserve an immutable hidden field map for every numbered render before review, including failed and unshared attempts. Match the render name and number, for example `output/character_sheets/drafts/.fields/Bob_3.json` for `Bob_3.pdf`. The map records the values used for that render independently of the working character companion. Link requested files and disclose unsupported deliverables or edition details that do not fit.
- **R18 · REQUIREMENT** — Reread inputs, working files, current outputs, and the last shared draft with its matching notes before revising. Check legacy paths. If current is missing, use the last shared draft. Ask if its identity is unclear. Resume unshared proposals only on request. Preserve player edits. Number each completed render before review, e.g. `output/character_sheets/drafts/Bob_3.pdf`. Increment by stem and extension. Keep Extended PDFs aligned with their linked abilities version. Skip any number already taken by a related snapshot, field map, or failure report. Never overwrite a numbered file, including a failed attempt. Save a failed review report in `output/character_notes/drafts/failed/Bob_3.md` with the error and references to the render and field map. A failure report is a diagnostic record. Omit the working notes snapshot on failure. Retry under a fresh number. Use separate sheet names for different layouts. Inspect Word via a PDF preview and deliver the Word file. Apply the same rules in chat and local projects.
  - Only when sharing a draft, freeze the Markdown used for that render at `output/character_notes/drafts/Bob_3.md`. On sharing a reviewed draft, refresh the independent editable current sheet at `output/character_sheets/Bob.pdf` and link the numbered draft at `output/character_sheets/drafts/Bob_3.pdf` in the same operation. No separate approval is required to replace current. Keep current unchanged for failed or unshared drafts.
  - Recheck for intervening edits before publishing. Reconcile changes and review again if needed. Replace current atomically, verify identical bytes at delivery, and inspect interrupted saves before retrying.

- **R19 · REQUIREMENT** — Verify consistency and calculations across saved files. Reopen PDFs and inspect rendered values and editability. Deliver a requested export in the same turn when ready. Wait for missing required answers before finalizing. Leave unresolved initial fields and dependent totals blank, identify pending items in requested drafts, and respect optional skips. Present feedback in chat and provide Word feedback on request. Apply equivalent checks in hosted chat, provide downloads, and ask players to retain files for later sessions.

## 4. Design decisions and rationale

These rationales explain the requirements. They add no new obligations.

| Related requirements | INFERENCE |
| --- | --- |
| R2–R4 | Bounded delegation lets players request help with one choice while retaining control over the rest. |
| R5, R12 | Separating rules from presentation lets players keep a preferred sheet across editions. |
| R6–R7, R16 | Recording grants separately from final values makes totals explainable and avoids double counting imports. |
| R15–R18 | Separating originals, current copies and proposals protects direct edits and keeps prior downloads reproducible. |

## 5. Exceptions and edge cases

- **R20 · REQUIREMENT** — Remove a wholly redundant or empty final page only if unrequested and free of unique data, required fields, usable trackers, and continuation content. Preserve required base pages and intentional breaks. Rebuild form indexing, correct numbering, and recheck remaining fields.
- **R3, R7** — A narrow score correction skips unrelated creation questions and exports. Unknown grants keep affected totals pending.
- **R9, R20** — Lack of class slots alone cannot establish that a spell tracker is disposable.
- **R18** — If a current file appears during drafting, inspect it and reconcile its edits before sharing. Hosted revisions continue numbering when prior versions are available.

## 6. Requirements provenance

The table traces the original R identifiers to the pinned v0.2.0 source. Paths are relative to the skill root. Reference filenames are under `references/`.

Later decisions reflected here include the holiday menu and Fancy/Dynamic defaults (R12–R13), uploaded originals, protected draft history and review before delivery (R15–R18). On 21 December the owner confirmed hidden working JSON, separate Rowan and Robin records, and an unnumbered current sheet directly under `output/character_sheets/` refreshed when sharing a reviewed draft. See the [implementation review](../observations/2026-12-21-file-management-review.md) for outstanding differences.

| IDs | Source and passage |
| --- | --- |
| R1–R3 | SKILL.md — description, Guide character creation, Explicitly delegated builds, Choose the workflow |
| R4 | SKILL.md — Follow-up question templates and Resolve choices before exporting. assets/templates/question_template.md — stages 1–5 |
| R5 | SKILL.md — References. rule-lookup.md — Homebrew Rules and Expansions |
| R6–R8 | character-data.md — Input datasets, Output checklist, Trace ability score increases and Imported final ability scores. SKILL.md — consistency checks and starting HP |
| R9–R11 | SKILL.md — Spell text comes from a source, Follow-up question templates and Running character notes. sheet-export.md — Detailed spells |
| R12–R14 | sheet-export.md — Template selection, Generated files, Preserve the supplied template and Create D&D character sheets. SKILL.md — Generate blank character sheets and spell groups |
| R15 | sheet-export.md — Classify uploaded character sheets and Generated files |
| R16–R17 | SKILL.md — Running character notes. sheet-export.md — First draft and Generated files. file-management.md — File organization |
| R18 | file-management.md — Versioning workflow. chat-workflow.md — hosted revisions |
| R19–R20 | SKILL.md — Resolve choices before exporting. sheet-export.md — first draft, review and whole-page removal. chat-workflow.md — downloads |

## 7. Review checks

The owner resolved all ten questions on 21 December 2026. These examples illustrate the decisions in sections 2 and 3.

| Requirements | Example | Expected result |
| --- | --- | --- |
| R12, R16 | Switch from Fancy Modern to Dynamic Classic. | Markdown and JSON both show Dynamic Classic. Earlier exports retain their original layout. |
| R10–R11 | A spell description exceeds a compact field. | The field may summarize the verified text. The detailed appendix still contains the complete sourced entry. |
| R17 | Update notes, then request a detailed export requiring Character Abilities. | The notes edit alone creates no abilities document. Prepare it for the export. |
| R7 | Change only a name, then change Dexterity. | The name change needs no recalculation. Refresh affected values after the Dexterity change and verify all calculations before export. |

## 8. Excluded or unverified information

Behavioral requirements do not establish implementation completeness or measured performance. Record blocked API checks as unverified when the environment prevents access. Keep release history in the [changelog](../../CHANGELOG.md).

## Requirements to preserve through compression

Preserve player authority, narrow delegation, campaign rules, and edition. Verify sources and grants, recalculate dependencies, and preserve imported scores and live state. Keep prose, structured values, and actual answers distinct. Protect originals and direct edits. Distinguish content from templates, rules from layout, and blank from populated versions. Preserve spell states, full sourced details, and editable fields. Show the draft before reviewing blanks. Resolve required gaps, verify saved outputs, and refresh current when sharing a reviewed draft.
