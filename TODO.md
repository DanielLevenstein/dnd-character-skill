# TODO

- [ ] Update `docs/specs/file-versioning-requirements.md` item 4 ("Store JSON model context in chat's working memory") to match the skill, which no longer tells the model to keep JSON in memory. Edit the spec in its own change, not together with skill or design files.
- [ ] Update `docs/specs/requirements-extraction-v0.md` R12 (layout table) and R13 (blank downloads) to add the holiday layouts `Christmas`, `Midnight Chimes`, `New Year Festivals` and `New Year New Life`, which the skill now supports. Edit the spec in its own change.
- [ ] Update `docs/specs/requirements-extraction-v0.md` R12 to say that Fancy or Dynamic chosen without a base uses the requested base, then the existing base, then Modern, without asking. Edit the spec in its own change.
- [ ] Repeat the live creation test and verify running notes, rule lookups and calculations.
- [ ] Separate the Git worktree check in `test_dist_performance.py` from the extracted ZIP checks. The isolated release suite cannot resolve HEAD outside the checkout.

## Completed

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
- [x] Restore the working JSON companion instructions and remove the conflicting in-memory rule.
