# Christmas Roadmap

## Requirements Documentation
- [ ] Add the requirements folder from the new-years branch to this repo

## Documentation and Skill Instructions

- [ ] Move the extracted requirements document to `specs/archive/`.
- [ ] Condense template generation instructions.
- [ ] Remove `(NOT PREPARED)` and `(CONTINUED)` from section headings in PDF and word exports.
- [ ] Verify that removing section heading suffixes does not remove content or alter spell classification.

## Fixture Test Update
- [ ] Update model-driven fixture tests to include the full, unmodified contents of sheet-export.md as prompt context rather than relying on abbreviated or independently maintained export instructions.
- [ ] Verify that fixture tests exercise the production export instructions and make assertions against generated artifacts and structured character data.
- [ ] Review existing fixture results for false positives caused by differences between test and production prompt context.

## Spell Rendering

- [ ] Preserve spell names when descriptions are unavailable.
- [ ] Warn the user about missing spell descriptions while allowing exports to continue.
- [ ] Notify the user of unresolved discrepancies and request clarification when appropriate without blocking character sheet exports.
- [ ] Prevent spell names from overlapping editable description fields.
- [ ] Ensure unprepared spells follow the selected template's formatting.

## Character Sheet Rendering

- [ ] **Release blocker:** Resolve text cutoff in extended character sheets.
- [ ] Fit multiple tool names within the single-line Modern character sheet field without modifying character notes or reducing the minimum font size below 6 pt.
- [ ] Convert internal model notes into player-facing text before rendering the Table Notes section.

## Directory Management and Versioning

- [ ] Save current character files directly in `output/`.
- [ ] Save numbered character notes and character sheets in `output/draft/`.

## Release Validation

- [ ] Add regression tests for reported bugs.
- [ ] Validate fixes using the packaged skill.
- [ ] Verify backward compatibility with existing Christmas character projects.
- [ ] Resolve all release-blocking issues before publishing v0.3.1.