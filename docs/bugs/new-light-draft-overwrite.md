# Model overwrites a failed character draft before saving its numbered copy

**Open · Draft preservation · December 20, 2026**

During New Light’s Fancy Modern export, the model reused the temporary file
`sheet.pdf` after reviewing a failed seven-page render. The corrected six-page
render became the first numbered draft. The original failure can be reproduced,
but the original PDF cannot be inspected or compared byte for byte.

## Incident sequence

1. The model rendered the first Fancy Modern PDF, then ran validation and inspected the pages before calling the draft command.
2. Validation failed on Longstrider. Page 6 showed template placeholders and empty spell columns.
3. The model adjusted spell grouping and font size in its temporary build script and rendered to the same path. It also reused the page preview names.
4. Only then did the model call `sheet_versions.py draft` and `show`. Both `New Light - Fancy Modern_1.pdf` and the current Fancy Modern copy contain the correction. The separate New Year New Life draft survived.

The model bypassed the [save-before-review sequence](../../.agents/skills/create-dnd-character-sheets/references/directory_management.md#3-make-and-check-a-draft).
The versioning script never received the failed PDF. There is no evidence that it replaced an existing numbered file.

## Evidence and limits

The conversation records the failure, two writes to the same path and the later publication. The surviving corrected PDF and its current copy both had SHA-256
`cb6ac4c6e7ff61fbd2c30495febabdf8e2b32c6ef387e44f0df5779886376178`.
The [spell-page report](new-light-empty-spell-page.md) includes a replay. Its output must stay separate from the player's draft history. No original seven-page PDF hash was recorded.

## Regression scenario and acceptance criteria

In a disposable workspace, start with a known current sheet and use a new layout. Force the first completed render to fail validation, then correct and publish it.

- Save the completed first render as draft 1 before validation or visual review. Preserve its inputs and failure details even when validation raises.
- Verify that a failed review leaves the current sheet unchanged. Repeat this check after starting a retry.
- Save the correction as draft 2. Verify draft 1 still has its original hash and opens independently.
- Publish only the reviewed correction. Verify the current copy matches draft 2 and the earlier layout remains unchanged.
- Exercise the model's actual export sequence. Testing the versioning utility alone misses the bypass.
