# Character Creator roadmap

15 December 2026

**Release is on hold.** Protecting player work comes first. Start with the open P0 items below. Carry them forward across development cycles until their acceptance checks pass. Before taking up lower-priority work, identify any remaining P0 gaps and raise proposed deferrals with the project owner.

A checked item records only the behavior or evidence it names. A local implementation can be complete while its live verification remains open.

[Candidate evidence and remaining live checks](docs/analysis/candidate-2026-12-15.md) · 65 tests passed from source and from the extracted ZIP. All eight fixture exports ran without a model.

## P0 — Protect player work

### 1. Keep drafts separate from approved files

- [x] Number drafts in `output/draft/` from the first save. Keep running notes and hidden JSON companions on the same revision. The highest number identifies the newest draft. Resume the accepted snapshot before pending or rejected proposals.
- [x] Copy the exact approved draft to `output/` using the player’s naming convention. Verify that an older approved draft can be saved while a newer draft remains pending.
- [x] Replay the [rejected draft scenario](docs/bugs/experiment-v1-draft-versioning.md). Approve A, reject B and request C. Give C a fresh number, exclude B’s rejected changes and keep A as the accepted copy until the player approves C.
- [x] In a local replay with simulated approval, edit A directly before accepting C. Detect the change, reconcile it with the player and obtain approval for the revised candidate. Protect unrelated files with the same name.
- [x] Bind replacement and publication checks to the reviewed version. Preserve the accepted file and report a simulated upload failure.
- [ ] Verify player consent and failure handling in a live publication workflow with an authorized destination.

### 2. Protect sources in every environment

- [x] Store verified copies in `input/uploads/` before use. Preserve distinct files with matching names and stop if verification fails.
- [x] Audit every local skill writer, including paths that allow existing files. Keep generated drafts and caches under `output/draft/`. Reserve the top level of `output/` for accepted copies. Protect originals, backups, linked documents and player-controlled root files.
- [ ] Verify the [chat and fresh-folder fix](docs/bugs/v0.2.2_patch_RCA.md) in both environments. Test same-name uploads and failed backups. Confirm processing uses the stored copies and leaves the original bytes and paths unchanged.

### 3. Reconcile existing characters before progression

- [x] Add handwritten update instructions, a [simulated sheet](tests/fixtures/existing_sheets/character-level-up.md) and separate [review criteria](tests/fixtures/existing_sheets/Gaston-level-up.md).
- [ ] Test multiple versions of the same character sheet on the released v5 model. Supply an approved copy, a newer draft and a rejected revision. Confirm which version the player wants to use, preserve all originals and verify that rejected changes stay out of the next draft.
- [ ] Run a live update with conflicting sources. Identify which record supplies character facts, formatting and version history. Account for every annotation, correction and strikeout. Ask about ambiguous choices and show old and proposed values, sources and destinations.
- [x] Replay Gaston’s transcribed changes with simulated confirmation. Check the printed level 7 and handwritten level 8 changes. Confirm level and HP before applying benefits once. Preserve live trackers, Staggering Smite, Love Bites and unidentified items. Leave tentative Wisdom changes open.
- [ ] Verify [handwriting recognition](docs/bugs/live-level-up-handwriting.md) separately with a photo. Accuracy remains open and is outside the v5 commit criteria. Continue to require player review before advancement.

### 4. Remove page numbers from citations

- [x] Remove print locators from generated citations while preserving titles and editions in the tested notes, companion and PDF workflows.
- [ ] Verify that newly created and updated character notes, sheets and appendices retain source names without page references.

### Release verification

**The rebuilt local ZIP includes the file safety and editable tracker helpers.** The earlier tracked ZIP lacked both. See the [incident comparison](docs/analysis/README.md) and [package evidence](docs/analysis/automated-verification.md).

- [x] Rebuild the ZIP and match all 51 members to source. Render all 35 blank PDF pages and open the DOCX.
- [ ] Verify Word pagination visually. Headless conversion failed.
- [x] Install the candidate outside the checkout and run the offline suite. See the [checksum and environment](docs/analysis/candidate-2026-12-15.md).
- [ ] Run all P0 checks in hosted chat and a fresh local installation. Record the package checksum, environment and results before lifting the release hold.

## P1 — Preserve supported workflows

### Existing documents and editable fields

- [x] Give each currency denomination its own editable field.
- [x] Make maximum and temporary HP independently editable even when the source uses locked fields or printed values.
- [x] Reopen two revisions of the bundled Word document and verify style preservation. Confirm independent edits and unchanged custom fields in the populated Tamsin PDF.
- [ ] Confirm visual fidelity with player-supplied documents and reviewed field maps.

[Tracker tests](tests/test_editable_trackers.py) cover Classic, Modern and a synthetic custom sheet. Custom layouts require a reviewed field map.

### Rules and character creation

- [x] Test permission, edition and evidence checks. Flag unverified combinations and exclude grants already included in the baseline.
- [ ] Resolve third-party verification and bonus stacking before encoding new defaults.
- [ ] Verify edition-specific rules, get permission for third-party sources, search beyond API misses and flag unresolved mechanics. Trace each grant before recalculating dependent totals.
- [x] Run a separate fixture-driven creation from the blank template. Verify draft-only output, visible editable values, spell states and overflow regressions.
- [ ] Run fresh creation separately in a live conversation. Preserve the existing dialogue, whole-layout selection, spell states, complete sourced appendix text and draft review. Verify rendered values, overflow and editability.

## P2 — Optional pages and blank downloads

### 1 - Modular Template System

- [ ] Write a design document for the modular template system.
  - Draft: [Modular template system design](docs/design/modular-template-system.md). It covers the full layouts, the six standalone pages, page composition for updates, and Dynamic sections and minimum sizes, with open decisions listed at the end.
  - Open question for the design document — Should Dynamic sections have a minimum writable area? If so, how should it be determined, and should it apply to new characters, existing character updates, or both?
- [ ] Validate the six standalone update modules. Honor explicit selections. For an unspecified spell module, use Fancy when two pages suffice and Dynamic otherwise. Confirm replacements and check field independence, borders and page sizes.
- [ ] Offer Equipment & Session Notes once on crowded existing sheets. Append only with consent. Keep currency on the base sheet and confirm moved entries.
- [ ] Build Fancy v5 from v4 for blank downloads only. Keep populated Fancy exports on v4. Check Classic and Modern independently.

### 2 - Document Template Generation
- [ ] If the user uploads an existing character sheet with an unknown template, a new template file should be generated.
- [ ] When the user requests a word or Google Docs file, the model should either use one of its word templates or create one from the user input files.
- [ ] Templates from user-generated files should be saved by the model for future use.
- [ ] Model-generated PDF templates should use fully filled input checkboxes rather than a single checkmark. 

## P3 — Official Google Drive integration

- [ ] Let players select a Google Drive folder and preserve the project’s input, draft and approved output structure there.
- [ ] Import player-selected files as verified local originals before processing. Leave the Drive source files unchanged.
- [ ] Publish only the exact version the player approves, using their naming convention. Apply the P0 safeguards for intervening edits and failed uploads.
- [ ] Decide when a managed Drive final may be replaced and how to handle conflicting edits before enabling replacement.

## Decision history

Use the [requirements review](docs/specs/requirements-extraction-v2.md) for decision history. Preserve later player clarifications when summarizing requirements or planning work.
