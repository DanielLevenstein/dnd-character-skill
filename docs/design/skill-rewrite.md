# Rewrite the character skill and define what ships

Proposed design · 20 December 2026 · For review

**Decision requested** — Schedule a separate rewrite after the New Year release. Retain the character workflows and working tools, replace the model-facing instructions, and define the contents of the standalone installation before writing the new guides.

The [New Year UAT blockers](../../ROADMAP.md) remain part of the current release. This proposal leaves their status unchanged.

## Why rewrite the instructions?

A player with a completed New Year sheet replied **Fancy**. The skill had enough information to export Fancy Modern. The model asked the player to choose Classic or Modern, adding a turn. The layout resolver subsequently passed nine cases, yet a local model still asked for confirmation in conversational tests. Those probes tested a version of the prompt before the latest consolidation. They establish the need to test the conversation separately from the resolver. They do not establish the sole cause of the failure.

Over time, the entry point, question guide, template menu and export guide each acquired instructions about the same choice. A maintainer could change one and leave another inconsistent. Similar problems occur at release time. Today, [package_skill()](../../release_skill.py) selects files by extension from four directories, one level deep. An obsolete guide can ship simply by remaining in a directory. Moving a required guide into a subdirectory can silently exclude it.

The rewrite should make two questions easy to answer for every change. **Where is this decision made? Which files must reach the player for it to work?**

## Preserve the behavior

Use the [existing requirements](../specs/requirements-extraction-v0.md), [file versioning requirements](../specs/file-versioning-requirements.md), accepted player decisions, fixtures and UAT evidence to build a checklist before replacing prose. Record known defects separately so a baseline failure never becomes an expected behavior. Surface disagreements for review with a concrete player example.

| Player expectation | What survives the rewrite |
|---|---|
| Start with a concept, correct an answer or delegate only spells | Guided creation, edition defaults, confirmed choices and the running question log |
| Understand where a score came from | Ability history, named grants, calculation scripts and recalculation after corrections |
| Resume an existing character | Markdown notes, companion schema, user edits, live trackers and legacy file lookup |
| Receive a usable sheet | Existing layouts, editable PDF and Word templates, spell sources, overflow handling and optional pages |
| Recover an earlier version | Original uploads, numbered drafts, matching notes and a separate current copy |

Keep existing Python tools, template sources, fixtures and tests as the starting point. Document a specific missing capability before replacing any of them. Keep existing player folders readable without a bulk migration.

## Define the release first

Adopt the inventory proposed in [Update the release process](release-process.md). For every shipped file, record its source path, installed path and purpose. For each layout, identify its base, optional appendix, renderer and blank download when applicable.

| Destination | Contents |
|---|---|
| Standalone skill ZIP | One skill root, license, entry point, reachable guides, required scripts, templates and examples used at runtime |
| Separate downloads | Supported blank PDF and Word files generated from the same source revision |
| Repository only | Design history, specifications, archived experiments, test runners, fixtures, screenshots and release tooling |
| Player workspace only | Uploads, character data, drafts, current sheets and review evidence |

Build a candidate from working sources in an isolated directory. Treat historical `dist/` output as comparison evidence only. Compare archive paths and bytes against the inventory, reject duplicate or missing entries, and resolve internal links from the extracted ZIP. Run a clean installation outside the checkout so missing imports or templates cannot be supplied by the repository. Open every blank download and populate each supported layout before publication.

## Give each decision one owner

| Owner | Responsibility |
|---|---|
| `SKILL.md` | Identify the task and route to the relevant guide. Keep common player interaction principles here. |
| Creation and maintenance guides | Ask the next relevant question, preserve accepted answers and decide when the character is ready for layout selection. |
| [Template selection](../../.agents/skills/create-dnd-character-sheets/references/template-selection-prompt.md) | Present the applicable menu, interpret the reply and invoke the resolver. Own the decision to ask a follow-up. |
| [Sheet export](../../.agents/skills/create-dnd-character-sheets/references/sheet-export.md) | Consume the resolved layout and confirmed data, select the renderer and verify the resulting sheet. |
| Python tools | Calculate values, resolve supported layout names, preserve uploads and drafts, validate fields and publish reviewed copies. |
| Release inventory and builder | Determine the installed files and separate downloads, then verify the candidate. |

The model handles player intent and explanations. Where a script enforces a decision, the guide specifies when to call it and how to use its result. Other guides link to that owner. Load supporting material only when the task needs it. For example, a Dexterity correction should reach the score calculator without loading every appendix guide.

### Example — a one-word layout reply

The current working tree has begun consolidating this rule in the template selection prompt. Use it as the first end-to-end example. Resolve an explicit base first, carry forward a compatible Classic or Modern base next, and otherwise use Modern. Record the resolved choice once. When the character is ready, export in the same turn. The export guide receives a complete layout and has no reason to reopen the menu.

| Starting point | Reply | Expected outcome |
|---|---|---|
| New character | Fancy | Fancy Modern |
| New Year New Life | Dynamic | Dynamic Modern |
| Classic sheet | Dynamic | Dynamic Classic |
| Modern sheet | Fancy Classic | Fancy Classic |
| Any sheet | Other | Show the additional menu and leave the saved layout unchanged |

Changing the layout leaves the rules edition and character data intact. Test both the recorded value and what the player sees. A correct value followed by a redundant confirmation still fails.

### Example — a failed export

Render into a fresh destination. Save the completed sheet as a numbered draft before review. On failure, retain the draft, notes, inputs and error. Retry with a new number. Publish only the reviewed draft and link to that numbered copy. Verify the previous draft and any alternate layout remain byte-for-byte unchanged. The [versioning test design](file-versioning-e2e.md) describes the wider player journey.

## Migration and acceptance

1. **Capture a baseline.** Record the accepted release revision, package inventory, model, context settings, prompts, output hashes and known failures. Keep this baseline available for rollback.
2. **Prove the package boundary.** Build the existing behavior from the proposed inventory and test the extracted candidate. Resolve missing dependencies before changing instructions.
3. **Rewrite one workflow at a time.** Start with selection through export, then creation, corrections, uploads and upgrades. For each workflow, map requirements to an owner and a test. Remove superseded guidance from the candidate as its replacement takes over.
4. **Compare releases.** Run the same fixtures and fresh conversations against both installations. Record player-visible differences, including extra questions, lost edits and unsupported assumptions. Review intentional differences before adoption.
5. **Switch releases after review.** Publish the verified candidate only after unresolved regressions are accounted for. If a blocker appears, keep the previous release available and preserve all player files.

### Evidence for review

| Check | Evidence required |
|---|---|
| [Draft preservation](../bugs/new-light-draft-overwrite.md) | Force a failed first review. Retain draft 1 and its inputs, publish draft 2, and compare hashes before and after the retry. |
| [Repeated Fancy pages](../bugs/new-light-empty-spell-page.md) | Exercise two continuation pages. Verify all 13 New Light spells appear once in full, later fields edit independently, and the final backstory and sources survive. |
| [Layout defaults](../bugs/fancy-dynamic-modern-default.md) | Test the selection matrix in Python and in a fresh tool-enabled player session. Record the reply, selected layout, number of extra turns and exported file. |
| Distribution | Compare source and ZIP contents, verify references and run the installed workflow without checkout access. Check both blank and populated outputs. |
| Performance | Compare instructions actually loaded, prompt tokens, generation time, total elapsed time, unnecessary turns and successful exports under matched conditions. Include failed runs and separate model load time. |

Use the [skill size study](skill-size-reduction.md) to guide measurement. Establish numerical targets from the baseline before implementation. A shorter prompt alone cannot establish a successful rewrite.
