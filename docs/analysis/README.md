# Did the incident response preserve the player’s work?

**V3 comes closest to the requested workflow. It still depends on the agent to protect a player’s direct edits, respect rejected changes and distinguish an approved filename from an unrelated file.** Those are the most consequential gaps because each can change a character without the player choosing that change.

The [player requirements](../specs/requirements-extraction-v1.md) and subsequent corrections govern this review. The [incident report](../bugs/v0.2.2_patch_RCA.md) proposed remedies. Its suggestion to make the highest number the only current copy conflicted with the player’s decision to retain a single approved deliverable. The [priority review](../specs/requirements-extraction-v2.md) caught that conflict. The later clarification also changed the timing of snapshots. **Every generated revision, including running notes, belongs under `output/draft/` from the first save.** The highest number is the current draft. Approval selects the exact copy saved directly in `output/` using the player’s naming convention.

## How each branch served that intent


| Branch      | What the player wanted                                                                                             | What the branch delivered                                                                                                                                                           | Judgment                                                                                                                                                                         |
|-------------|--------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| v0 / v0.2.2 | Remove the chat exemption while preserving the working creation flow.                                              | Applied project rules in chat and empty folders. Kept separate snapshots and a managed final. Uploaded character sources still went under`output/character_notes/sources/`.         | **Met the narrow emergency request.** A player could still lose the distinction between a supplied original and generated work.                                                  |
| v1          | Keep originals safe and recognize decisions already made on paper.                                                 | Added verified uploads, handwritten review, level confirmation and template copying. Applied the highest-number rule to all outputs.                                                | **Improved intake and progression but contradicted the final-copy decision.** Keeping every file preserved history while allowing an unapproved proposal to become the baseline. |
| v2          | Preserve the existing sheet, change only requested pages and keep live values editable.                            | Kept the v0 version model. Added editable HP and currency, targeted Classic page insertion, Word preservation instructions and grant tracing. Did not inherit the v1 upload helper. | **Closest fit for targeted document edits.** The actual player files and handwritten update remained unverified. Selecting v2 alone would give up v1’s source protection.        |
| v3          | Combine verified intake, numbered working drafts, one approved copy and the player’s existing character decisions. | Combined selected v1 safeguards with v2 editing. Added a separate acceptance command and the Gaston scenario.                                                                       | **Best fit, with incomplete enforcement.** The helper can copy the right draft, but the agent must decide what was approved, what was rejected and whether the target changed.   |

## Priority was lost during implementation

Two high-priority issues from the P0 section of the ROADMAP were ignored during the implementations of v2 code.

- `Protect sources in every environment`
- `Reconcile existing characters before progression sections`

Both sections were deprioritized in generation of v2 and v3 code in favor of implementing several lower priority items lower in the ROADMAP.

**Both P0 requirements were already in the roadmap when v2 work began.** Daniel confirmed the timing, and the [roadmap immediately before v2](https://github.com/DanielLevenstein/dnd-character-skill/blob/d72cb9c/ROADMAP.md) lists “Protect sources in every environment” and “Reconcile existing characters before progression” as open P0 items. The model should have caught both when selecting work and flagged any proposed deferral.

The requirements and their priority labels survived context transfer. The [v2 commit](https://github.com/DanielLevenstein/dnd-character-skill/commit/83b60d7) marked editable currency and HP fields complete while leaving both P0 sections open. It added some reconciliation guidance but lacked verified upload intake and the full handwritten review workflow. Those omissions matter even if every changed line works as intended. A review limited to the diff can miss work that never entered the diff.

**The roadmap originally organized milestones by priority.** Daniel’s [recovered v0 roadmap](../changes/ROADMAP-v0.md) shows P0 through P3 without branch headings. Daniel had already reprioritized a small number of items, so this archive documents the earlier structure without establishing the exact initial ranking of every task.

The earliest committed roadmap (`33d2597`) already grouped P0 under experiment v1 and tracker work under experiment v2. Commit `d72cb9c` added branch links. The [v2](../changes/ROADMAP-v2.md) and [v3](../changes/ROADMAP-v3.md) archives show how those headings persisted. V2 inherited the roadmap without inheriting v1’s implementation. The headings may have led the model to treat open P0 work as belonging to a previous experiment. The evidence cannot establish that interpretation, and the model still had both P0 requirements available when selecting work.

V3 recovered upload protection and handwritten reconciliation after Daniel explicitly brought them back into scope. The [v3 roadmap](https://github.com/DanielLevenstein/dnd-character-skill/blob/350f3f7/ROADMAP.md) records those additions separately while the original P0 acceptance checks remain open. That distinction matters when evaluating whether the model independently preserved the user’s priorities.

**Recommended review rule.** Carry every open P0 item into each experiment regardless of its original branch heading. Before selecting lower-priority work, identify what the branch actually inherits and surface any planned deferral. At review, compare each P0 requirement with the resulting behavior and list any missing evidence, including requirements with no corresponding diff.

## Release verification was required from the start and never completed

The [original priority-based roadmap](../changes/ROADMAP-v0.md#release-verification) already required the team to rebuild the ZIP after corrections, rerun the P0 scenarios against the installed package, and inspect the distributed pages and blank downloads. It explicitly warned that the nine helper tests covered only part of the workflow. The earliest committed roadmap (`33d2597`) and the [v2](../changes/ROADMAP-v2.md#release-verification-and-open-decisions) and [v3](../changes/ROADMAP-v3.md#release-verification-and-open-decisions) archives retain that checklist. It remained unchecked throughout.

**The branch headings cannot fully explain the missed work.** Release verification had its own section outside the experiment milestones. The requirement survived the changes in structure, yet the implementation reviews ended without verifying what a player would install. The agent reported the v3 source tests when committing the changes without running the full release procedure.

The [package comparison](automated-verification.md) found the same tracked ZIP in all four snapshots. A player installing the v3 download would still receive the original chat patch without the new file safety or editable tracker helpers. The later comparison exposed the omission. It did not complete the installed-package checks.

This is a separate failure to follow an explicit instruction through delivery. A future review should record which package was installed, which P0 scenarios ran against it and which downloadable files were inspected. Until that evidence exists, release verification remains open regardless of the source test count.

## Where v3 can still violate intent

### 1. Approval protects a particular file and its contents

A player approves A, rejects B, then edits A directly. The next request is a spelling correction. The player expects that correction to preserve their edit and leave B’s rejected choices out. C must get a fresh number.

In a temporary workspace, [the helper](../../.agents/skills/create-dnd-character-sheets/scripts/file_safety.py) kept A intact while B existed and allocated C as number 3. Calling `latest` returned B. That is correct for draft numbering. There is no rejection state, so a caller that blindly copies B also copies its rejected content. After a direct edit to A, accepting C with `--approved` replaced A without detecting the edit. This was a helper-level reproduction. A live agent following the [written procedure](../../.agents/skills/create-dnd-character-sheets/references/file-management.md#versioning-workflow) could catch the conflict.

**Recommended correction.** Keep the highest number for allocation. Record rejection separately, compare the accepted file with the baseline read before drafting, and bind approval to the reviewed bytes and destination. If either changes, preserve the player’s edits and show the reconciled candidate again. Test an unrelated file with the same name too. The helper accepts a caller-supplied filename and cannot infer ownership or the player’s naming convention.

### 2. Back up every supplied file before interpreting it

The player explicitly required processing to stop when backup fails. V3 verifies upload bytes, preserves same-name originals and archives external sources in managed template and tracker workflows. For a photo, rulebook or mixed set of attachments, intake still depends on the agent passing every path to `init` or `store-upload` before reading it.

A separate temporary probe found that `check_new_output` accepted a new file directly in the player-controlled working root. This demonstrates that the guard does not enforce the required output boundary. The probe did not write the file. **Recommended correction.** Validate destinations against the working root and the intended file role. Check every writer with a protected original, an existing draft and a root-level destination. Verify that a failed attachment backup stops the entire review.

### 3. Respect the character already played

A newer handwritten sheet may describe the character better than a polished Word document. The older document can still define the layout. An apparent difference is a reason to investigate. The player decides which record reflects play.

For [Gaston](../../tests/fixtures/existing_sheets/character-level-up.md), the printed level 7 and handwritten +8 beside 59 HP suggest a completed update. Ask whether level 8 and maximum 67 are already recorded, keep current HP 47 separate, and preserve the remaining dice and slots. Do not make the player choose Staggering Smite again. Account for crossed-out Blight, the unclear correction, Love Bites and Psyonic whips where they appear. An unidentified entry stays visible until resolved. A tentative Wisdom change remains a proposal.

V1 and v3 provide the clearest dialogue instructions. V2 and v3 add source and grant checks. **Still unverified.** A live run must show that the model asks only about genuine ambiguities, applies the increase once and explains where each entry went. The [manual criteria](../../tests/fixtures/existing_sheets/Gaston-level-up.md) belong with the reviewer. Giving them to the model would reveal the expected answers. The Markdown fixture cannot establish photo recognition.

### 4. Preserve formatting and the successful creation conversation

Gaston’s requested change was to retain page one and add Classic page two. V2 and v3 support that specific operation. Their synthetic PDF evidence supports independent tracker editing. It cannot establish preservation of the player’s actual Word styles, page breaks or custom fields. Compare the original and rendered result, then reopen and edit each tracker. For Extended, retain the existing notes as the appendix source. Restructure them for Dynamic only on request.

The player also explicitly asked to keep the new-character dialogue unchanged. V3 separates maintenance instructions, but a fresh session still needs to demonstrate that the player can build a character without questions about reconciling old sheets or mixing pages. Optional modules and Fancy v5 are separate enhancements. They do not resolve the incident.

### Final Considerations

The initial intent of this experiment was to test the model context transfer process proposed by the Offline Recurrence paper, however, it might not have been a completely fair test of the mechanism.

1) Two different language models were used in this experiment, Codex and Claude Code. Switching from Claude Code to Codex between v1 and v2 was an attempt to reduce model bias by not asking a model to review it's own work but it also means the v1 and v2 implementation can't be compared directly.
2) The experiment conflicts requirement gathering and implementation details, which are two separate things.
3) No human review was used for v1 or v2 of the code, which doesn't align with how code would be implemented when used by actual software developers.
4) There was context leakage between implementation v1 and v2 because even though completely separate models were used, the models for v2 had the v1 changelist in it's local context and may have assumed changes listed there were already implemented locally when they weren't.
5) The lack of test coverage for the current commits means even if requirement coverage was 100% human review would still be needed prior to release.

### Future Development

I plan on keeping the ROADMAP generated by v2 of the model and work on implementing the missing requirements from the ROADMAP.

If you judge this experiment by the quality of the requirements documents generated and not the code produced, the v2 model becomes superior to v1.
Upon reviewing the previous versions of the ROADMAP, some of the scope confusion was on me as I listed specific feature branches for milestones rather than giving them their own branch independent identifiers.

The latest ROADMAP.md file has been updated to address this issue, and three previous versions of ROADMAP.md have been added to the changes directory for historical reasons.

#### Character Consistency v4 Release

The next version will be focusing on areas of the original roadmap from P0 and P1 which never got implemented and will be adding both manual and automated testing to validate the already implemented features.
