# Character Creator roadmap

14 December 2026 · Proposed adoption plan for [experiment/character-consistency-v1](https://github.com/DanielLevenstein/dnd-character-skill/tree/experiment/character-consistency-v1) at `8f54e70`

**Release decision recommended — hold adoption until all three P0 checks pass.** Keep the cross-environment safeguards. Restore the player’s control over which version is current before building on the maintenance workflow.

# [experiment/character-consistency-v1](https://github.com/DanielLevenstein/dnd-character-skill/tree/experiment/character-consistency-v1)
## P0 — Protect player work 

### 1. Restore drafts and one current final

- [ ] Correct the [versioning regression](docs/bugs/experiment-v1-draft-versioning.md). Daniel retained numbered drafts and a single current final per deliverable. The experiment’s removal of that distinction was unapproved.
- [ ] Keep one working notes file and hidden JSON during creation. Start snapshots at first export. Preserve legacy versions, separate notes from sheets and retain direct edits.
- [ ] Verify that rejecting B leaves A current, C gets a fresh number and intervening edits trigger reconciliation. Require exact-version approval before replacement or Drive publication. Retain the local final on upload failure.

### 2. Protect sources in every environment

- [ ] Keep the [v0.2.2 chat and fresh-folder fix](docs/bugs/v0.2.2_patch_RCA.md). Copy uploads verbatim to input/uploads/ before processing. Stop if backup fails. Protect originals, backups, linked documents and player-controlled root files.
- [ ] Check every writer, including overwritten exceptions. Keep generated files and caches under output/. Test collisions and failed backups in hosted chat and fresh local installs. Verify original bytes and paths remain unchanged.

### 3. Reconcile existing characters before progression

- [ ] Separate evidence for character facts, layout and version history. Account for all annotations, corrections and strikeouts. Ask about ambiguous selections. Show old and proposed values, sources and destinations.
- [ ] Replay Typhon’s printed level 7 and handwritten level 8 changes. Confirm level and HP before applying benefits once. Preserve live trackers, Staggering Smite, Love Bites and unidentified items. Leave tentative Wisdom changes open. Test visual recognition separately with an available photo.

# [experiment/character-consistency-v2](https://github.com/DanielLevenstein/dnd-character-skill/tree/experiment/character-consistency-v2)
## 1. Preserve supported workflows

- [ ] Preserve player Word styles and custom PDF fields. Verify Typhon’s original first page plus Classic page two without replacing the rest of the sheet.
- [ ] Verify edition-specific rules, get third-party permission, search beyond API misses and flag unresolved mechanics. Trace grants before recalculating dependent totals.
- [ ] Regression-test fresh creation separately. Keep the existing dialogue, whole-layout selection, spell states, complete sourced appendix text and draft review. Verify rendered values, overflow and editability.

## 2. Character Sheet consistency Changes

- [x] Give each currency denomination its own editable field.
- [x] Make maximum and temporary HP editable even when the source uses locked fields or printed values.

Verified with Classic, Modern and a synthetic custom sheet using [tracker regression tests](tests/test_editable_trackers.py). Custom layouts require a reviewed field map. The actual Typhon documents and live dialogue still need verification.

# experiment/character-consistency-v3 (Not created yet)
## Deferred Add optional pages for updates

- [ ] Validate the six standalone modules. Honor explicit selections. For an unspecified spell module use Fancy when two pages suffice and Dynamic otherwise. Confirm replacements and check field independence, borders and page sizes.
- [ ] Offer Equipment & Session Notes once on crowded existing sheets. Append only with consent. Keep currency on the base sheet and confirm moved entries.
- [ ] Build Fancy v5 from v4 for blank downloads only. Keep populated Fancy exports on v4. Check both Classic and Modern variants.

# Release verification and open decisions

- [ ] Rebuild the ZIP after corrections and rerun the P0 scenarios against the installed package. Check the distributed pages and blank downloads. The reported nine helper tests cover only part of the workflow.
- [ ] Resolve managed Drive final replacement, universal citation page-number removal, third-party verification and bonus stacking before encoding new defaults. Keep Dynamic minimum-area rules limited to updates pending a creation decision.

The [v2 review](docs/specs/requirements-extraction-v2.md) maps priorities to [v0](docs/specs/requirements-extraction-v0.md), [v1](docs/specs/requirements-extraction-v1.md) and [branch changes](docs/changes/changes-v1.md). Preserve explicit player decisions when compressing future summaries.
