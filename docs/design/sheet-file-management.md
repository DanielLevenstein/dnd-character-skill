# Separate sheet versioning rules from tool instructions

Proposed design · 20 December 2026 · `feature/new-year` · For review

**Decision requested** — Give each file-management decision one home. The workflow guide defines what happens and in what order. The tool reference explains how to invoke each operation. Python enforces the safeguards it can verify.

This proposal covers the file-management portion of the [skill rewrite](skill-rewrite.md). It preserves the current file locations, naming conventions and release hold.

## Why the distinction matters

During [New Light’s Fancy Modern export](../bugs/new-light-draft-overwrite.md), the model reviewed a temporary seven-page PDF and overwrote it with a correction. The versioning script received only the correction. The original failure could be reproduced, but the player’s first render was lost.

Today the Sheet tools section combines command syntax, editing decisions, validation and recovery in one numbered procedure. It also tells the model to keep reports in temporary storage while requiring a permanent failure report. A model following the cleanup instruction literally could discard the evidence needed to diagnose a failed draft.

## Where each decision belongs

| Owner | Content | Example |
|---|---|---|
| [directory_management.md](../../.agents/skills/create-dnd-character-sheets/references/directory_management.md) | File locations, edit precedence, order of operations, retry and publication rules | If visual review fails, preserve the numbered sheet and findings. Leave the current copy unchanged. |
| [file-management.md](../../.agents/skills/create-dnd-character-sheets/references/file-management.md) | CLI syntax, Python signatures, arguments, return values and short examples | Pass the numbered filename and the baseline returned by `render_draft` to `show`. |
| [sheet_versions.py](../../.agents/skills/create-dnd-character-sheets/scripts/sheet_versions.py) | Version allocation, exclusive creation, change detection, review callbacks and publication checks | Reject publication if the player edited the current sheet after the draft was saved. |

The entry point and export guides should link to the workflow. Each workflow step should link directly to its tool example. Keep a single ordered procedure so a change to retry behavior requires one instruction edit.

## Proposed workflow guide

1. **Inspect and reconcile.** Preserve uploads. Compare the latest sheet and working notes with the last shared draft and its notes. Merge player edits, then inspect again to establish the baseline.
2. **Save a numbered draft.** Render once and save the completed sheet under a fresh number before validation or preview. Keep one set of working notes for multiple layouts.
3. **Review the saved file.** Validate the numbered sheet read-only and inspect every page. For Word, check a PDF preview while retaining the editable document.
4. **Publish the reviewed draft.** Check for intervening edits, save matching notes, update the independent current copy and link to the numbered draft. If files changed, return to inspection.

### Failed drafts

Leave the numbered sheet in `output/character_sheets/drafts/`. Save its matching Markdown report in `output/character_notes/drafts/failed/`. Record failure details, layout, template version, render settings and a reference to the preserved field map. Only shared drafts receive a Markdown notes snapshot. Leave the current sheet and earlier layouts untouched. Inspect again before retrying with a new number.

If rendering stops before a sheet exists, report the render error without claiming a numbered draft was saved.

## Proposed tool reference

Replace the numbered Sheet tools procedure with short entries that can be read independently.

| Entry | Interface | Details to include |
|---|---|---|
| Inspect | CLI | Project root, filename, working notes, file hashes and returned baseline |
| Render a draft | Python | Import path, render and review callbacks, Markdown inputs, returned draft path and baseline |
| Publish | CLI | Numbered filename, draft baseline, printed download path and stale-file error |
| Multiple layouts | Both | Labeled filenames, CLI `--character` and Python `character=` |
| Temporary files | Python | Private temporary directory, disposable render inputs and cleanup |

Use separate shell and Python code blocks. Label callback examples as examples and define their inputs. Link errors to the workflow’s recovery section. Leave unrelated Word and template guidance in place.

**Storage boundary.** Delete disposable previews after use. Retain a hidden field map for each numbered render, including failed reviews. Preserve working notes and their hidden JSON companion, numbered sheets, published notes and failure reports. The workflow guide owns the destination table.

## What Python can verify

The current `render_draft` saves a numbered file before invoking the review callback and records failures raised inside that callback. A later visual rejection happens outside the callback. The reviewer must preserve those findings separately. The baseline checked by `show` establishes whether files changed. It cannot establish whether someone inspected every page.

For review, consider a shared failure-report function for automated and visual failures. Decide separately whether publication should require an explicit review result. Neither change is required to reorganize the guides.

## Acceptance checks

- Follow the links from the installed skill. Confirm there is one ordered workflow and each operation has a matching tool example.
- Run the [New Light regression](../../tests/unit/test_new_year_uat.py). Verify draft 1 and its report survive the retry, draft 2 becomes current and the previous layout stays unchanged.
- Repeat with a visual rejection after automated validation succeeds. Close the temporary directory and reopen the failed sheet and report.
- Follow the [installed-skill test design](file-versioning-e2e.md). Edit the current sheet between review and publication. Verify stale publication fails and the next revision preserves the edits.
- In a fresh chat, observe the numbered file before review and check the download link after publication. Record live results separately from scripted checks.
