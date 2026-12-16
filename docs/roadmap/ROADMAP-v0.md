# Character Creator roadmap

14 December 2026

**Release is on hold.** Protecting player work comes first. Start with the open P0 items below. Carry them forward across development cycles until their acceptance checks pass. Before taking up lower-priority work, identify any remaining P0 gaps and raise proposed deferrals with the project owner.

A checked item records only the behavior or evidence it names. A local implementation can be complete while its live verification remains open.

## P0 — Protect player work

### 1. Keep drafts separate from approved files

- [x] Number drafts in `output/draft/` from the first save. Keep running notes and hidden JSON companions on the same revision. The highest number identifies the current draft.
- [x] Copy the exact approved draft to `output/` using the player’s naming convention. Verify that an older approved draft can be saved while a newer draft remains pending.
- [ ] Replay the [rejected draft scenario](docs/bugs/experiment-v1-draft-versioning.md). Approve A, reject B and request C. Give C a fresh number, exclude B’s rejected changes and keep A as the accepted copy until the player approves C.
- [ ] Edit A directly before accepting C. Detect the change, reconcile it with the player and obtain approval for the revised candidate. Protect unrelated files with the same name.
- [ ] Require approval for the exact version before replacement or Drive publication. Preserve the approved local file and report any upload failure.

### 2. Protect sources in every environment

- [x] Store verified copies in `input/uploads/` before use. Preserve distinct files with matching names and stop if verification fails.
- [ ] Audit every writer, including paths that allow existing files. Keep generated drafts and caches under `output/draft/`. Reserve the top level of `output/` for accepted copies. Protect originals, backups, linked documents and player-controlled root files.
- [ ] Verify the [chat and fresh-folder fix](docs/bugs/v0.2.2_patch_RCA.md) in both environments. Test same-name uploads and failed backups. Confirm processing uses the stored copies and leaves the original bytes and paths unchanged.

### 3. Reconcile existing characters before progression

- [x] Add handwritten update instructions, a [simulated sheet](tests/fixtures/existing_sheets/character-level-up.md) and separate [review criteria](tests/fixtures/existing_sheets/Gaston-level-up.md).
- [ ] Run a live update with conflicting sources. Identify which record supplies character facts, formatting and version history. Account for every annotation, correction and strikeout. Ask about ambiguous choices and show old and proposed values, sources and destinations.
- [ ] Replay Gaston’s printed level 7 and handwritten level 8 changes. Confirm level and HP before applying benefits once. Preserve live trackers, Staggering Smite, Love Bites and unidentified items. Leave tentative Wisdom changes open.
- [ ] Verify handwriting recognition separately with a photo. The simulated sheet tests interpretation only.

### 4. Remove page numbers from citations

- [ ] Remove page numbers and page ranges from all citations while preserving source attribution.
- [ ] Verify that newly created and updated character notes, sheets and appendices retain source names without page references.

### Release verification

**The tracked ZIP lacks the file safety and editable tracker helpers.** See the [incident comparison](docs/analysis/README.md) and [package evidence](docs/analysis/automated-verification.md).

- [ ] Rebuild the ZIP after corrections. Compare the packaged instructions and scripts with the intended source. Check all seven blank downloads and their pages.
- [ ] Install the candidate outside the source checkout. Run all P0 checks in hosted chat and a fresh local installation. Record the package checksum, environment and results before lifting the release hold.

## P1 — Preserve supported workflows

### Existing documents and editable fields

- [x] Give each currency denomination its own editable field.
- [x] Make maximum and temporary HP independently editable even when the source uses locked fields or printed values.
- [ ] Verify actual documents. Preserve Word styles and custom PDF fields. Reopen the result and confirm independent edits persist.

[Tracker tests](tests/test_editable_trackers.py) cover Classic, Modern and a synthetic custom sheet. Custom layouts require a reviewed field map.

### Rules and character creation

- [ ] Resolve third-party verification and bonus stacking before encoding new defaults.
- [ ] Verify edition-specific rules, get permission for third-party sources, search beyond API misses and flag unresolved mechanics. Trace each grant before recalculating dependent totals.
- [ ] Run fresh creation separately. Preserve the existing dialogue, whole-layout selection, spell states, complete sourced appendix text and draft review. Verify rendered values, overflow and editability.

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
