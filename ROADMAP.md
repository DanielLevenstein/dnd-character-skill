# Character Creator roadmap

## Next release — New Year’s 2027

### Character files

- [ ] Verify the v3 upload safeguards in a fresh session. Preserve each direct upload byte-for-byte in `input/uploads/`, keep same-name uploads separate and stop if verification fails.
- [ ] Verify that the model keeps the final sheet in session context and saves it in `output/character_sheets/`. Edit the visible sheet between revisions and confirm those edits override internal drafts in `output/character_sheets/drafts/`.

### Templates

- [ ] Write model instructions for adding a template, including layout selection, field mapping, export and validation.
- [ ] Create a New Year’s D&D character sheet and use those instructions to verify both the blank template and a populated example.

## Future releases

### Testing Upgrades

- [ ] Run the full skill in a local model test.

### Functionality Improvements

- [ ] Apply the handwriting fixes from the v4 experiment.
- [ ] Record the current character state before each upgrade.
- [ ] Review the model’s level-up instructions.

### Skill Distribution
- [ ] Update the Dynamic and Classic templates.
- [ ] Decide how to distribute the paid skill.
