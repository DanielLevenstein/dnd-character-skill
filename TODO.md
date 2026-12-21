# TODO

- [ ] Work through the [prioritized issue list](docs/observations/2026-12-21-priority-issues.md), starting with the skipped calculation and the weapon missing from the JSON.
- [ ] Get a [live draft PDF with spells](docs/observations/2026-12-21-save-command-live-test.md). Rule lookups must work first, or drafts must allow missing spell text.
- [ ] Stop the model from editing the original character before a rename.
- [ ] Rebuild `dist/` with the save command before release. The [live retest](docs/observations/2026-12-21-working-pair-retest.md) passed on saving but doubled creation time.
- [ ] Test the [spell check](docs/bugs/spell-group-mismatch-allows-export.md) with a live model, including a Word export.

- [ ] Run the live player checks in the [R16–R20 report](docs/bugs/working-data-and-export-review.md).
- [ ] Repeat the live creation test and verify running notes, rule lookups and calculations.
- [ ] Separate the Git worktree check in `test_dist_performance.py` from the extracted ZIP checks. The isolated release suite cannot resolve HEAD outside the checkout.

## Completed

- [x] Restore the automatic comparison requirement and document the [Wired Wizard reproduction](docs/bugs/spell-group-mismatch-allows-export.md).

- [x] Consolidate the [R16–R20 bug report](docs/bugs/working-data-and-export-review.md) and update working data, draft history, publication and PDF review.

- [x] Consolidate sheet file management into one workflow and one tool reference. Shorten the skill entry point and test its links.

- [x] Document the [sheet file-management design](docs/design/sheet-file-management.md) for review.

- [x] Consolidate template selection and remove duplicate layout defaults from the export and question instructions.
- [x] Implement and regression-test the New Year UAT fixes for failed draft preservation, repeated Fancy spell pages and Fancy/Dynamic base selection. Fresh player verification remains on the skill roadmap.
- [x] Test New Light PDF population on all three New Year templates.
- [x] Repair directory management links and align holiday export names with the renderer and font checker.
- [x] Centralize the template selection prompt and show Current first, with Other on request.
- [x] Created and checked three [New Year’s fillable PDF candidates](docs/design/new-year/README.md).
- [x] Renamed the sunrise sheet to New Year New Life and revised Starfall. Preserved Midnight Chimes and the original candidates.
- [x] Renamed the fireworks sheet to New Year - Festivals across all three pages and updated the comparison.
- [x] Give each New Year’s template its own unnumbered filename and PDF title. Keep earlier drafts separate.
- [x] Move New Year before the page label and center New Life below it on all three sunrise pages.
- [x] Move page numbers to small lower-right corner tabs on all three New Year’s templates.
- [x] Restore the entry point instruction to copy the working JSON companion. Conflicting references remain open above.
