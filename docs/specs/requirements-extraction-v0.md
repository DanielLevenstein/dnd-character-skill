# Character Creator – Requirements Extraction v0

**Baseline** — Local `main`, v0.2.0, commit `092a69431705ce86ede04363048ecfe8c95d1320`
**Evidence** — Written instructions under `.agents/skills/create-dnd-character-sheets/` at that commit. The extraction prompt supplies the structure. The v1 extraction is a separate record.

Here v0 identifies the baseline for comparison. It does not mean the first release. REQUIREMENT identifies an explicit instruction in this snapshot. The snapshot alone cannot establish who requested it, when it was introduced, or whether the user later changed it. INFERENCE identifies an interpretation. UNRESOLVED identifies a gap or conflict. Section 6 maps the identifiers to evidence.

## 1. Product overview

**R1 · REQUIREMENT** — Help a player turn a concept, partial answers, completed character or existing sheet into verified fifth-edition character data and requested documents. Support 2014 and 2024 rules, campaign rulings and approved homebrew. Support guided creation, explicitly delegated creation, corrections, advancement, reformatting and blank sheets in hosted chat and standalone projects.

## 2. Functional requirements

### Conversation and player control

- **R2 · REQUIREMENT** — Start from supplied choices. Ask the next relevant prerequisite in plain language. Offer eligible options with play consequences and accept alternatives. Group related questions, recap naturally and allow optional skips. Keep internal stages invisible. Ask for a name early and record a name or clearly marked placeholder before saving.
- **R3 · REQUIREMENT** — Accept direct choices, clear acceptance and specifically delegated decisions. A goal guides recommendations. Silence, skipped questions and suggestions confer no authority. Only explicit whole-build delegation permits choosing everything. Preserve constraints, verify and summarize delegated results. Go directly to export when supplied data suffices.
- **R4 · REQUIREMENT** — Cover concept and campaign, then eligible subclass before dependent abilities and spells, highest available spell level first, then backstory, starting equipment and format. Skip answered or inapplicable questions. Show the first draft before reviewing blanks. Fix population errors first. Ask about remaining player choices, DM rulings, live state and optional details separately. Save proposals so later approval refers to specific values. Apply answers to the actual fields and verify again.

### Rules, progression and play state

- **R5 · REQUIREMENT** — Announce 2024 as the default for a new unspecified build. Preserve an existing edition. Ask about conflicts and revalidate anything affected by an edition change. Default to the 2024 Player’s Handbook for 2024 options. Use matching Basic Rules and SRD, the 2024 DMG for granted items and 2025 Monster Manual for required creatures. Respect campaign restrictions and prior approvals. Check supplied rules, official sources and errata for named supplements. Verify compatibility and approval for legacy options. Prefer revised options unless the campaign directs otherwise.
- **R6 · REQUIREMENT** — Record starting or target level, advancement method, tracked XP, ordered multiclass levels, species, background, subclasses, feats, languages, proficiencies, expertise and granted choices. Use authorized score and HP methods and actual rolls. Trace each increase to its grant and source. Preserve imported final scores without inventing a breakdown or applying bonuses twice.
- **R7 · REQUIREMENT** — Recalculate once per answer or batch, including partial assignments. Update affected sections before continuing. Check all six modifiers and saves, 18 skills, passive scores, proficiency, initiative, AC, size, movement, HP, Hit Dice by type, senses, defenses and casting totals. Keep conditional effects with their triggers. Reopen dependent choices after changes. Start new characters at maximum HP with no Hit Dice spent unless directed otherwise. Preserve current trackers during revision and advancement unless reset is requested.
- **R8 · REQUIREMENT** — Track packages or purchases, funds, inventory, equipped armor and shield, magic items and attunement. Record attack or save values, applicable damage alternatives and types, reach or range, properties and mastery for relevant attacks. Check affordability, duplicate grants and missing equipment as answers arrive.

### Spells and abilities

- **R9 · REQUIREMENT** — Obtain cantrip and prepared or known limits from the edition’s class table at the relevant level. Record each grant. Separate cantrips, prepared and unprepared spells. Include always-prepared grants in both prepared and always-prepared lists while excluding them from the limit. Keep excess Wizard spellbook entries unprepared. Track limited free castings separately in notes and represent each use at its spell level on the sheet even without class slots.
- **R10 · REQUIREMENT** — Retrieve matching-edition spell entries through the D&D 5e API. For missing or unreachable entries use original publisher or official SRD text. Never substitute another edition, memory, summaries or fan text. If unavailable, identify the gap, request a source or text and continue other work. Restore missing 2014 reaction triggers from the original source before export.
- **R11 · REQUIREMENT** — Record explicit level, source, school, casting time, range, components and duration per spell. Mark rituals and put triggers on a separate line, including triggered bonus actions. Keep character-specific effects separate. Expand short working entries to complete sourced spell and ability text for detailed outputs. Keep spell names bold, descriptions regular and entries together on a page. Consolidate citations, campaign rulings and applicable SRD attribution in Sources. Reuse verified feature text locally and exclude non-SRD book entries from public copies.

### Outputs

**R12 · REQUIREMENT** — Offer five layouts when undecided. Default to Default Modern for a new sheet without a preference. Keep edition independent of design. Preserve the existing base and appendix on revision unless changed. Ask when multiple variants fit. Record multiple requested formats separately.

| Layout | Deliverable and selection rules |
| --- | --- |
| Default | Fillable Classic or Modern base PDF without appendix. Classic lists all spells and marks prepared circles. Modern lists cantrips and prepared spells only. Apply these base rules across layouts. |
| Extended | Editable Word notes or PDF with editable standard appendix. Group cantrips and prepared spells by level, then separate unprepared sections by level. Include full ability entries. |
| Fancy | Classic or Modern plus fixed editable Fancy v4 appendix. Include cantrips and prepared spells only. Duplicate matching pages for overflow. |
| Dynamic | Classic or Modern plus flowing Dynamic v2 appendix. Include every spell by level, prepared first within each level. Give spells independent name and description fields and applicable editable slot trackers. |
| Custom | Clarify Word or PDF. Use an example for Word styling or provide editable notes and abilities. Require the supplied PDF for custom PDF population. Ask before substituting a layout or format. |

- **R13 · REQUIREMENT** — For blank requests, use the bundled generator or documented manual assembly and blank-specific versions. Return requested selections from six Classic/Modern Default, Fancy and Dynamic PDFs and Word notes. Blank Dynamic uses v1, one page per level.
- **R14 · REQUIREMENT** — Preserve supplied typography, spacing, columns, borders, line weights and editable controls. Keep independent multiline sections and continuation fields. Recalculate wrapping within usable width. Retain Fancy box dimensions and dividers. Summarize confirmed backstory faithfully on the base and preserve it in full in the appendix. Omit the full section when absent. Check campaign canon when drafting lore.

## 3. Architectural and behavioral constraints

- **R15 · REQUIREMENT** — Keep inputs read-only. If an upload’s purpose is unclear, ask and wait before using it. Preserve a distinct copy for character content. For layout only, remove sample values from form fields and embedded text in a private copy. Verify appearance and field contents. If cleaning would damage the design, request a blank original or offer a bundled alternative.
- **R16 · REQUIREMENT** — Maintain one running Markdown Character Notes and hidden JSON companion from the named character onward. Preserve template sections and keys. Notes hold selections and prose. JSON owns base fields and calculations wherever duplicated. Use Pending and JSON null for unresolved values. Synchronize spell groups. Log questions, actual player words, external origins, skips, recorded changes and defaults separately. Never populate from the log or attribute generated answers to the player.
- **R17 · REQUIREMENT** — Update in place until first export. Keep sources and feedback under character_notes and deliverables under character_sheets, beneath output in standalone projects. Keep JSON and logs hidden. Prepare Character Abilities for detailed exports. Generate layout-specific field data afresh on layout changes. Link requested files and disclose unsupported deliverables or edition details that do not fit.
- **R18 · REQUIREMENT** — Reread inputs, current outputs and latest matching drafts before edits. Preserve direct edits. Resume unpublished proposals only on request, using the latest draft as fallback if current is absent. Check legacy locations. Preserve numbered snapshots from first export onward. Increment by stem and extension, following the linked abilities version for Extended PDFs. Publish first copies unless drafts only were requested. Require approval of the specific revision before replacing current files. Reconcile intervening edits, publish atomically and check interrupted saves before retrying.
- **R19 · REQUIREMENT** — Verify consistency and calculations across saved files. Reopen PDFs and inspect rendered values and editability. Deliver a requested export in the same turn when ready. Wait for missing required answers before finalizing. Leave unresolved initial fields and dependent totals blank, identify pending items in requested drafts and respect optional skips. Present feedback in chat and provide Word feedback on request. Apply equivalent checks in hosted chat, provide downloads and ask players to retain files for later sessions.

## 4. Design decisions and rationale

The following rationales follow from the written workflows. Attribution as a user-approved DECISION requires separate evidence.

| Related requirements | INFERENCE |
| --- | --- |
| R2–R4 | Bounded delegation lets players request help with one choice while retaining control over the rest. |
| R5, R12 | Separating rules from presentation lets players keep a preferred sheet across editions. |
| R6–R7, R16 | Recording grants separately from final values makes totals explainable and avoids double counting imports. |
| R15–R18 | Separating originals, current copies and proposals protects direct edits and makes approval meaningful. |

## 5. Exceptions and edge cases

- **R20 · REQUIREMENT** — Remove a wholly redundant or empty final page only if unrequested and free of unique data, required fields, usable trackers and continuation content. Preserve required base pages and intentional breaks. Rebuild form indexing, correct numbering and recheck remaining fields.
- **R3, R7** — A narrow score correction skips unrelated creation questions and exports. Unknown grants keep affected totals pending.
- **R9, R20** — Lack of class slots alone cannot establish that a spell tracker is disposable.
- **R18** — A current file that appears during drafting turns publication into a replacement requiring approval. Hosted revisions continue numbering when prior versions are available.

## 6. Requirements provenance

All R entries are explicit written instructions at the pinned commit. User authorship, clarification history and later supersession are unverified for every row. Paths below are relative to the skill root. Reference filenames are under `references/`.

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

## 7. Unresolved questions

- **UNRESOLVED · R12, R16** — First draft directs recording format in a Character Sheet Format notes section, then directs storing layout in JSON and output details in the log. Is a separate notes section required?
- **UNRESOLVED · R9, R16** — SKILL.md describes rejecting inconsistent Markdown and JSON spell groups while also saying notes are never checked by code. Which checks are automated?
- **UNRESOLVED · R10–R11** — How should the one-sentence working spell entry be selected while respecting the prohibition on paraphrasing?
- **UNRESOLVED · R17** — One export instruction calls for a separate abilities source whenever notes change. Other passages defer preparation until a detailed layout is selected. When is the separate file first required?

## 8. Excluded or unverified information

This record does not establish release-by-release history, test outcomes, actual tool availability or implementation completeness. Conversation-only requests and changes on develop are outside this baseline. Balancing suggestions are advisory. No unverified recommendation, test observation or revision is classified as PROPOSAL, DISCOVERY, CLARIFICATION, DECISION or SUPERSEDED on the strength of this snapshot alone.

## Requirements to preserve through compression

Preserve player authority, narrow delegation, campaign rules and edition. Verify sources and grants, recalculate dependencies, and preserve imported scores and live state. Keep prose, structured values and actual answers distinct. Protect originals and direct edits. Distinguish content from templates, rules from layout, and blank from populated versions. Preserve spell states, full sourced details and editable fields. Show the draft before reviewing blanks. Resolve required gaps, verify saved outputs and obtain approval before replacement.
