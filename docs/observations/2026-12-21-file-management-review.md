# File management review

21 December 2026 · Source inspected at `feature/new-year` (`d57d684`). Documentation review only.

## Decisions and evidence

The v0 baseline (see [working requirements](../specs/working_requirements.md)) records the original behavior. Two decisions govern this review.

- **R16–R17.** Once named, Bob has one working pair, `output/character_notes/Bob.md` and `output/character_notes/.json/Bob.json`. A temporary render input or a copy in memory cannot substitute for the saved companion. Keep the companion out of replies and downloads.
- **R18.** When sharing a reviewed revision, link the immutable numbered sheet and refresh the independent unnumbered current copy in the same operation. No second approval is needed. An unshared or rejected render cannot become current. Reconcile any intervening edits before publication.

The December 19 file-versioning document put JSON in working memory. The December 20 [changelog](../../CHANGELOG.md) reported that direction removed. At the inspected commit it survives in several references. The [Rowan and Robin run](../bugs/inference-check-expects-saved-json.md) saved adjacent JSON, a third behavior. The run alone cannot tell us who chose the earlier policy.

## Implementation gaps to verify after review

| Area | Observed behavior | Acceptance check |
| --- | --- | --- |
| Creation and restart | The entry point calls for copying the companion. Character notes, character data, export and file-management instructions still rely on model context or temporary storage. The directory table omits the working companion. | Name the character, answer another question, then restart without the transcript. Reopen the same Markdown and hidden JSON pair and verify both answers and calculated values. |
| End-to-end check | [checks.py](../../tests/e2e/checks.py) rejects all JSON and JSONL. [offline.py](../../tests/e2e/offline.py) creates Bob’s companion in a temporary directory. | Require the matching hidden companion, validate its contents and keep checking for leaks in visible notes, replies and downloads. Fail for missing, adjacent or unrelated JSON. |
| Inference scoring | The separate runner at `feature/inference-test` (`ee003cf`) checks the right folder but can select the wrong character by filename order. The [rename restriction](../bugs/inference-harness-blocks-rename.md) also affects this scenario. | Name Rowan, correct to Robin and verify Robin’s pair by name and content. Require Rowan’s unchanged pair as well. Neither pair can satisfy the check for the other. Score missing Markdown separately from misplaced JSON. |
| Publication | [sheet_versions.py](../../.agents/skills/create-dnd-character-sheets/scripts/sheet_versions.py) snapshots Markdown but places the editable current sheet in `drafts/`. R18 requires `output/character_sheets/Bob.pdf`. The helper alone cannot prove which file chat linked. | Reject one render, share the next and check the link, current bytes and matching notes. Edit current HP and working gold separately. Verify both survive another revision and the prior link still opens unchanged. |
| Edit precedence | R16 makes JSON authoritative for duplicated calculations. R18 protects direct edits. Stale computed values can conceal an edit. | Test explicit zero, cleared fields and conflicting edits. Merge player inputs before recalculating. Ask when the same field has incompatible player edits. Recheck for edits during review. |

## Related inconsistencies

- **R13.** The blank generator copies three New Year designs. Christmas is a separate manual download. The [release process review](../design/release-process.md) describes the missing generation and verification step.
- **R7.** The [calculation report](../bugs/inference-calculation-skipped.md) describes the earlier per-answer rule. Score mechanical changes and full pre-export verification separately. A name-only turn without a calculator call is acceptable.
- **R10–R11.** The blanket prohibition on paraphrasing needs a compact-field exception. Verify that the detailed appendix still includes the complete sourced text.
- **R12 and R16.** Switch layouts and check that both working files show the new choice. Preserve previous field maps.
- **R17.** The file-management reference calls for abilities on every update. Check that ordinary notes edits create no separate Character Abilities document and that a detailed export requiring one or an explicit request does.
- **R4 and R19.** Technical checks happen before a draft is shown. The later review asks the player about unanswered choices. A failed population check must never be treated as a question for the player.

## Additional owner decisions

Keep a single working character JSON. Retain a separate hidden field map for every numbered render and a Markdown notes snapshot only for shared drafts. Reject draft 2, then share draft 3. Both maps must survive, with a failure report for 2 and a notes snapshot for 3. Neither render gets a character JSON snapshot.

Apply direct player edits before recalculating JSON. Ask about incompatible player edits. Deliberately move a prepared spell to a different group in just one working file and verify that automatic comparison blocks export until both agree.

## Two characters before first export

When the player changes Rowan’s name to Robin, keep Rowan unchanged and continue with an independent copy named Robin. All four files must exist.

| Role | Original character | Active character |
| --- | --- | --- |
| Working notes | `output/character_notes/Rowan.md` | `output/character_notes/Robin.md` |
| Working character data | `output/character_notes/.json/Rowan.json` | `output/character_notes/.json/Robin.json` |

Check that each pair contains its own name and the earlier answers. Edit Robin and verify both Rowan files retain their original hashes. No sheet, field map or notes snapshot is expected before the first render.

An environment-blocked rules lookup leaves performance unverified. Exclude it from the file-management defect count.
