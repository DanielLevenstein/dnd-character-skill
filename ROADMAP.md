# Christmas Roadmap

## Requirements Documentation
- [x] Add the requirements folder from the new-years branch to this repo

## Documentation and Skill Instructions

- [x] Move the extracted requirements document to `specs/archive/`.
- [x] Condense template generation instructions.
- [ ] Remove `(NOT PREPARED)` and `(CONTINUED)` from section headings in PDF and word exports. (Partial Implementation)
- [x] Verify that removing section heading suffixes does not remove content or alter spell classification.

## Fixture Test Update
- [x] Update model-driven fixture tests to include the full, unmodified contents of sheet-export.md as prompt context rather than relying on abbreviated or independently maintained export instructions.
- [x] Verify that fixture tests exercise the production export instructions and make assertions against generated artifacts and structured character data.
- [x] Review existing fixture results for false positives caused by differences between test and production prompt context.

## Spell Rendering

- [x] Preserve spell names when descriptions are unavailable.
- [x] Warn the user about missing spell descriptions while allowing exports to continue.
- [ ] Notify the user of unresolved discrepancies and request clarification when appropriate without blocking character sheet exports.
- [x] Prevent spell names from overlapping editable description fields.
- [ ] Ensure unprepared spells follow the selected template's formatting.

## Character Sheet Rendering

- [x] **Release blocker:** Resolve text cutoff in extended character sheets.
- [x] Fit multiple tool names within the single-line Modern character sheet field without modifying character notes or reducing the minimum font size below 6 pt.
- [x] Convert internal model notes into player-facing text before rendering the Table Notes section.

## Directory Management and Versioning

- [x] Apply the [Christmas directory fix](docs/bugs/v0.3.1-output-directory-regression.md) to the release source and verify the rebuilt ZIP.
- [x] Restore `output/character_notes/` and `output/character_sheets/` in the candidate ZIP. Keep numbered files in each folder’s `drafts/` subdirectory.
- [x] Check that interim notes and draft numbers remain discoverable without moving files.

## Release Validation

- [x] Add regression tests for reported bugs.
- [ ] Validate fixes using the packaged skill.
- [ ] Verify backward compatibility with existing Christmas character projects.
- [ ] Resolve all release-blocking issues before publishing v0.3.1.

## Backlog after v0.3.1

- [ ] Detect [prepared and unprepared spell swaps in older Spellbook notes](docs/bugs/v0.3.1-spellbook-classification.md) even when the spell counts match. Keep this outside the Christmas patch.
- [ ] Evaluate [Saint Nicolas’s Focus Point calculations and follow-up questions](docs/observations/saint-nicolas-inference.md) as inference improvements. Track model accuracy separately from PDF rendering, with no changes to skill instructions.

## December 22 validation

- The archive contains the extraction prompt and v1/v2. The v0 extraction remains active. The corrected checkout and rebuilt ZIP passed the [output directory tests](tests/unit/test_output_directories.py). Legacy notes and Christmas PDF population passed. Full project migration and [conflicting save and export rules](docs/bugs/v0.3.1-release-conflicts.md) remain open.
- The [fixture review](docs/bugs/v0.3.1-fixture-context.md) covers the complete export guide, compact summaries and saved character data. Wired Wizard and Word Warrior retain spell groups and content. The [heading retest](docs/bugs/v0.3.1-extended-spell-headings.md) covers the Extended fixture. Other layouts and [grant attribution](docs/bugs/v0.3.1-extended-spell-grants.md) still need verification or fixes.
- The freshly packaged candidate passed 100 offline tests and preset field questions. Population yielded 7 passes, [6 font warnings](docs/bugs/v0.3.1-fixture-font-warnings.md) and 0 failures. All 18 PDF fixture tests passed against the checked-in ZIP. [Christmas download inventory](docs/bugs/v0.3.1-christmas-inventory.md) remains open. All five saved Christmas PDFs display 10 / 10 Focus Points on page 1.
- **Release blocked** pending viewer and print verification of [Extended spell text cutoff](docs/bugs/v0.3.1-extended-spell-text-cutoff.md). Extracted text alone cannot confirm visibility.
