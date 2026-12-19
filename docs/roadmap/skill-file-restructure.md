# Skill file structure and Markdown standard

Proposed design · 19 December 2026 · Based on [skill-size-reduction.md](skill-size-reduction.md) and the skill on `develop` at `f6ab297`

**Status:** For review. This document changes nothing in the skill. Per `CLAUDE.md`, nobody edits `.agents/skills/create-dnd-character-sheets/` until Daniel approves the layout below.

## Summary

The size-reduction design says *what* to cut. This document says *where everything lives afterwards* and *how each Markdown file is written*, so the skill stays small as features are added.

The final skill has four kinds of Markdown file, each with a fixed shape:

| Kind | Where | Read by | Loaded |
| --- | --- | --- | --- |
| Entry point | `SKILL.md` | The model | Every run |
| Task module | `references/<task>.md` | The model | When the routing table names its situation |
| Layout module | `references/layouts/<layout>.md` | The model | When that layout is exported |
| Maintainer note | `README.md` files under `assets/` | People | Never by the model during a session |

Every rule has one home. A file links to another only to hand the model off to the next step, never to repeat a rule.

## Proposed tree

```
create-dnd-character-sheets/
├── SKILL.md                              entry point: core rules + routing table (≤ 8 KB)
├── references/
│   ├── character-interview.md           five sections shared by creation and review
│   ├── create/
│   │   ├── recommend.md                  general method from building-well-rounded
│   │   ├── classes.md                    one ## section per class, opened by heading
│   │   └── delegated-builds.md           "pick my spells" and full delegation
│   ├── record/
│   │   ├── character-notes.md            notes sections and Q&A log (one home)
│   │   ├── companion-json.md             short key table for Character Notes Template.json
│   │   └── calculate.md                  when and how to run calculate_character_data.py
│   ├── lookup/
│   │   ├── rules.md                      non-SRD and third-party options
│   │   └── spell-text.md                 dnd_api.py usage, edition flags, NOT IN API
│   ├── files/
│   │   ├── versioning.md                 reload, drafts, approval, latest copy
│   │   ├── uploads.md                    input/uploads/ (one home)
│   │   └── tools.md                      file commands; replaces file-management.md
│   ├── export/
│   │   ├── core.md                       first draft, base PDF checks, font floor, overflow
│   │   ├── pdf-fields.md                 field JSON; replaces pdf-field-draft.md
│   │   ├── trackers.md                   editable trackers in PDF and Word
│   │   └── blank-sheets.md               generator + manual fallback
│   ├── layouts/
│   │   ├── modern.md                     Classic and Modern Default
│   │   ├── fancy.md                      includes the Fancy appendix
│   │   ├── dynamic.md                    includes Dynamic spell pages
│   │   ├── extended.md
│   │   ├── word.md                       Character Notes v3 + Character Abilities
│   │   └── custom.md                     Christmas and other custom templates
│   └── host/
│       └── chat.md                       hosted chat differences only
├── scripts/                              unchanged; every script answers --help
└── assets/
    ├── templates/
    │   ├── README.md                     maintainer note: typography, versions, history
    │   ├── Character Notes Template.md
    │   ├── Character Notes Template.json
    │   └── …every template, legacy versions included (none removed)
    └── examples/
        ├── README.md                     maintainer note
        └── …examples kept after open question 4
```

Subfolders group modules by the stage of a session, in the order a session meets them: create, record, look up, save, export. A person reviewing one stage opens one folder. The model never browses folders; it follows the routing table.

### Where today's files go

| Today | Proposed home |
| --- | --- |
| `SKILL.md` (20.8 KB) | `SKILL.md` core + router. Moved sections are listed in the size-reduction design, step 1 |
| `assets/templates/question_template.md` | `references/character-interview.md` with a direct link to each of the five sections |
| `building-well-rounded-characters.md` | `create/recommend.md` + `create/classes.md` |
| `character-notes.md` | `record/character-notes.md` + `record/companion-json.md` |
| `character-data.md` | `record/calculate.md`; ability history stays here as a section |
| `rule-lookup.md` | `lookup/rules.md`; API details split to `lookup/spell-text.md` |
| `file-versioning.md` | `files/versioning.md`; upload rules move to `files/uploads.md` |
| `file-management.md` | `files/tools.md` |
| `sheet-export.md` (28.7 KB) | `export/core.md` + one file per layout |
| `pdf-field-draft.md` | `export/pdf-fields.md` |
| `editable-appendix.md` | a section of `layouts/fancy.md` |
| `dynamic-spells.md` | a section of `layouts/dynamic.md`, linked from `layouts/extended.md` |
| `extended-character-sheet.md` | `layouts/extended.md` |
| `chat-workflow.md` | `host/chat.md` |
| `assets/templates/README.md` (19.4 KB) | Model-facing parts go to the layout files and `export/blank-sheets.md`. The rest stays as a maintainer note |

This is a rename-and-split. No rule is dropped. Where `docs/specs/` defines behavior, the skill's copy mirrors the spec and the spec stays the master (for example `files/versioning.md` must agree with `docs/specs/file-versioning-requirements.md`).

## How each file is written

### All model-facing files

These rules apply to `SKILL.md` and every file under `references/`.

1. **One H1, matching the file's job.** Written as the task, not the topic: "Export a Fancy sheet", not "Fancy".
2. **A three-line header under the H1**, so the model can decide in one read whether it opened the right file:

   ```markdown
   # Export a Fancy sheet

   **Use when:** the player chose the Fancy layout and the first draft is approved.
   **Needs:** a validated companion JSON and the field JSON from [PDF fields](../export/pdf-fields.md).
   **Then:** return to [versioning](../files/versioning.md) to save and share.
   ```

3. **H2 sections are steps or situations**, in the order the model meets them. A section heading is a stable link target; renaming one means updating every link to it in the same change.
4. **No H4 or deeper.** If a section needs it, it is its own file.
5. **Instructions are imperative and short.** One action per sentence. Give the reason in a clause only when the model would otherwise get it wrong.
6. **Absolute words are rationed.** "Never", "always" and "must" are kept for rules where a mistake harms the player's data or the rules accuracy. The size budget counts them.
7. **Examples are brief and real.** Use one character (Bob) across files, as `file-versioning.md` already does, so the model does not re-learn a new example in each file.
8. **Commands are code blocks run from the skill folder,** followed by one line on what success prints and what each error means.
9. **Tables for lookup, prose for judgment.** Paths, flags and field names go in tables. How to talk to the player goes in prose.
10. **Links are relative and point at a heading** (`../files/uploads.md#where-uploads-go`). A link always says when to follow it: "When the player uploads a file, follow [uploads](…)".
11. **Stage names stay internal.** Modules may say "Stage 2", but none of them restates the rule against naming stages to the player; that rule lives in `SKILL.md` only.

### `SKILL.md`

Fixed shape, in this order:

```markdown
---
name: create-dnd-character-sheets
description: <one sentence, ≤ 200 characters, says when to use the skill>
---

# Create D&D character sheets

## Core rules
<the seven rules from the size-reduction design, step 1; nothing else>

## Where to go next
| When | Open |
| --- | --- |
| …one row per situation… | …one or two files… |

## External skills
<the PDF skill line>
```

- Only rules that apply on every path belong here. A rule that applies to one task lives in that task's module, even if it is important.
- Every row of the routing table names a situation the model can recognise from the player's message or the current files, not an internal stage.
- Each file under `references/` appears in at least one row, or is linked from a file that does. A test checks this.

### Task modules (`references/create`, `record`, `lookup`, `files`, `export`, `host`)

- Header block as above, then H2 steps.
- A module owns its rules outright. If another module needs one, it links here instead of restating it.
- A module that drives a script says which script, the command, and how to read its output. It does not restate a rule the script checks; the script's error message is the instruction.
- Target ≤ 6 KB; hard limit 10 KB.

### Layout modules (`references/layouts/`)

Every layout file has the same H2 sections, so they can be compared side by side and the model knows where to look:

| Section | Holds |
| --- | --- |
| `## Template` | Which file in `assets/templates/` and which version is current |
| `## Fields and pages` | What goes where; page order |
| `## Spells` | How spells are grouped and ordered in this layout |
| `## Trackers` | Editable trackers specific to this layout (shared rules stay in `export/trackers.md`) |
| `## Checks` | The commands that verify this layout, and what to look at in the render |

A section that does not apply says so in one line ("This layout has no editable trackers") rather than being left out, so the model does not go looking elsewhere. Target ≤ 6 KB.

### Maintainer notes (`assets/**/README.md`)

- Written for Daniel and future contributors: template history, typography, how a template was built, why an old version is kept.
- Never linked from `SKILL.md` or a module. If a module needs a fact from one, that fact moves into the module.
- No size budget, since the model does not read them.

### Templates (`assets/templates/*.md`, `*.json`)

- Contain only the shape of the output file, with placeholders. No instructions to the model.
- Instructions about filling a template live in the module that uses it.

### Character interview

**Design decision.** Move `assets/templates/question_template.md` to `references/character-interview.md`. Keep one guide in the core package. Both creation and first-draft review use it. Keep all five H2 headings so the existing anchors stay valid.

In `SKILL.md`, use these five links in the routing table. Open the section for the next unanswered choice. Skip anything the player has already settled. Keep stage numbers internal.

| When | Link target from `SKILL.md` |
| --- | --- |
| The player is choosing a concept or campaign rules | `references/character-interview.md#stage-1-concept-and-campaign-rules` |
| The player needs to choose spells or abilities | `references/character-interview.md#stage-2-spells-and-character-abilities` |
| The player wants to work on the backstory | `references/character-interview.md#stage-3-backstory` |
| Starting gear or sheet format is still open | `references/character-interview.md#stage-4-starting-equipment-and-sheet-format` |
| The player has seen the first draft and can review it | `references/character-interview.md#stage-5-review-the-first-draft` |

Keep question wording in the guide. Creation modules cover pacing, grouping and recommendations. Link to the relevant section wherever another module needs a question. The PDF review instructions link directly to section 5.

**Migration.** Move the file, update the template inventory, and switch all readers and tests in the same change. Include the guide in every distribution. Remove the old path from active links and code. Leave historical measurements intact.

- For `revise_character_notes.py` and `field_questions.py`, read only section 5 when building a review prompt.
- For `tests/run_question_generation.py` and `tests/skill_probe.py`, select the relevant section from the conversation state where the runner controls each turn. A single fixed system prompt may still need the full guide. Record that cost separately.
- A heading link alone cannot limit how much text a host loads. When Python builds a prompt, extract the selected H2 through the line before the next H2 or the end of the file. Fail clearly if the heading is missing or duplicated. Test the resulting prompt for unrelated sections.

### Legacy templates

Nothing is removed. Character Notes v0–v2, Extended v1, Dynamic v0, Fancy v2 and the example PDFs stay in `assets/` where they are. The model-facing rules only require that no module sends the model to a superseded template for a new sheet; the layout module's `## Template` section names the current one. The `assets/templates/README.md` maintainer note records which version each legacy file is and why it is kept (for example, recognising a player's older upload).

## Keeping the structure in place

Extend the size-budget test from the size-reduction design (step 5) with structure checks:

| Check | Fails when |
| --- | --- |
| Header block | A model-facing file has no `Use when` line under its H1 |
| Heading depth | A model-facing file uses H4 or deeper |
| Links | A relative link or `#heading` anchor does not resolve |
| Reachability | A file under `references/` is not reachable from `SKILL.md` |
| Maintainer isolation | `SKILL.md` or a module links to an `assets/**/README.md` |
| Layout sections | A layout file is missing one of the five fixed sections |
| Character interview | Any of the five direct links is missing or broken, a review prompt includes earlier stages, a module duplicates the questions, or a package omits the guide |
| Duplicates | A sentence of 12+ words appears in two model-facing files |
| Size | Any budget in the size-reduction design is exceeded |

## Rollout

This structure fits the phases in the size-reduction design. Phase 2 (split export by layout) creates `export/` and `layouts/`. Phase 3 (router) creates the rest of the folders and the new `SKILL.md`. Phase 4 (duplicates) is where the one-home rule is enforced. The structure checks land with the size-budget test in phase 5, or earlier for the link check since it catches today's broken links.

## Open questions for Daniel

1. **Subfolders or flat.** Grouping by stage helps review, but adds `../` to links. Would you rather keep `references/` flat with prefixed names (`export-core.md`, `layout-fancy.md`)?
2. **Header block wording.** Are `Use when / Needs / Then` the right three lines, or would you add one (for example, the governing spec)?
3. **Classes.** One `classes.md` opened by heading, or `create/classes/<class>.md`? (Same as open question 5 in the size-reduction design.)
4. **Spec mirrors.** Should a module that mirrors a spec name it in its header, so drift between the two is easy to spot?
