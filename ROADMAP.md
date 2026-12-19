# Character Creator roadmap

## Next release — New Year’s 2027

### Character files

[File versioning requirements](docs/specs/file-versioning-requirements.md) · [Skill guide](.agents/skills/create-dnd-character-sheets/references/file-versioning.md)

- [ ] Verify the v3 upload safeguards in a fresh session. Preserve each direct upload byte-for-byte in `input/uploads/`, keep same-name uploads separate and stop if verification fails.
- [ ] Check that chat links to the numbered draft and updates the latest sheet. Edit a sheet and its notes between turns. Verify both edits survive and no JSON is left in the project.

### Templates

- [ ] Write model instructions for adding a template, including layout selection, field mapping, export and validation.
- [ ] Create a New Year’s D&D character sheet and use those instructions to verify both the blank template and a populated example.

## Future releases

### Local model performance

- [ ] Make the full skill run smoothly on local Ollama with `qwen2.5:7b`. Load only the instructions needed for each turn.
  - Compare prompt size, time to first reply and total run time on the same machine with the same context window.
  - Verify character creation and [Bob’s file revision test](docs/design/file-versioning-e2e.md) with the full skill installed.

### Testing Upgrades

- [ ] Run the full skill in a local model test.

### Functionality Improvements

- [ ] Apply the handwriting fixes from the v4 experiment.
- [ ] Record the current character state before each upgrade.
- [ ] Review the model’s level-up instructions.

### Skill Distribution
- [ ] Update the Dynamic and Classic templates.
- [ ] Decide how to distribute the paid skill.
