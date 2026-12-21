# Character Creator roadmap

## Next release — New Year’s 2027

### New Year release blockers — UAT, December 20

Hold the release for a fresh New Light player session. The [offline regressions](tests/unit/test_new_year_uat.py) passed on December 20. The packaged PDF workflow passed too. Local Ollama was inaccessible, so live behavior remains open.

- [ ] [Draft preservation](docs/bugs/new-light-draft-overwrite.md) — Offline replay kept failed draft 1, its notes, inputs and error. Only reviewed draft 2 became current. Repeat in chat and check review order.
- [ ] [Fancy spell pages](docs/bugs/new-light-empty-spell-page.md) — Seven-page replay passed with all 13 detailed spells, independent editable continuations and final sources. Confirm the same in the player export.
- [ ] [Fancy and Dynamic defaults](docs/bugs/fancy-dynamic-modern-default.md) — Nine selection cases passed. Confirm in chat that the recorded layout matches the same-turn export without an extra base question.

### Character files

[File versioning requirements](docs/specs/working_requirements.md#3-architectural-and-behavioral-constraints) · [Skill guide](.agents/skills/create-dnd-character-sheets/references/directory_management.md)

- [ ] Verify the v3 upload safeguards in a fresh session. Preserve each direct upload byte-for-byte in `input/uploads/`, keep same-name uploads separate and stop if verification fails.
- [ ] Check that chat links to the numbered draft and updates the latest sheet. Edit a sheet and its notes between turns. Verify both edits survive a restart with the matching hidden JSON companion. Keep JSON out of replies and downloads.

### Templates


- [ ] Create a modularized template generation process.
- [ ] Create a New Year’s D&D character sheet and use those instructions to verify both the blank template and a populated example.
