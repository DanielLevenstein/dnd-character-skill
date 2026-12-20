# Character Creator roadmap

## Next release — New Year’s 2027

### Character files

[File versioning requirements](docs/specs/file-versioning-requirements.md) · [Skill guide](.agents/skills/create-dnd-character-sheets/references/file-versioning.md)

- [ ] Verify the v3 upload safeguards in a fresh session. Preserve each direct upload byte-for-byte in `input/uploads/`, keep same-name uploads separate and stop if verification fails.
- [ ] Check that chat links to the numbered draft and updates the latest sheet. Edit a sheet and its notes between turns. Verify both edits survive and no JSON is left in the project.

### Templates


- [ ] Create a modularized template generation process.
- [ ] Create a New Year’s D&D character sheet and use those instructions to verify both the blank template and a populated example.
