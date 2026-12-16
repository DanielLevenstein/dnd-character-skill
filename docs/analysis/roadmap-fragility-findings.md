# Roadmap Fragility Findings

[Experiment summary](README.md) · [Original methodology and timeline](methodology-and-timeline.md) · [Detailed results](full-experiment-results.md) · [Release evidence](automated-verification.md)

**Could another coding agent use a condensed record of two conversations to preserve the developer’s intent?** 

The D&D Character Creator experiment followed that question from requirements gathering through delivery. 

Several major issues were revealed during this experiment when it was asked to generate code from it's extracted requirements.

1) None of the models present ran the release_skill.py script after implementing their code changes
2) Several high-priority items in milestone 1 were missed in v2 of the code.
3) Several requirements were cut off from v1 of the requirement extraction.

## Method and timeline

Drawing on [*Offline Recurrence*](https://arxiv.org/abs/2605.26099), the developer made several passes through the conversations and saved a shorter record for the next session. The experiment evaluated how well that written record carried decisions forward. It did not reproduce the paper’s architecture or measure model performance.

### What each session received

The developer selected screenshots from an earlier ChatGPT conversation and shared them with Claude. One session extracted requirements from the resulting Claude conversation. Another used the original offline ChatGPT thread. The sessions ran separately, but the screenshots gave them some evidence in common. The [extraction prompt](../specs/requirements-extraction-prompt.md) asked each session to distinguish decisions and requirements from proposals and open questions.

The requirements, roadmaps, and code each have their own version history. For example, Claude Code had already built v1 when the developer extracted Requirements v1.

| Record                                                    | Source and timing                                                                            | Role in the experiment                                                                                                                       |
|-----------------------------------------------------------|----------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------|
| [Requirements v0](../specs/requirements-extraction-v0.md) | Written skill rules from v0.2.0                                                              | Baseline for comparing existing behavior with player requests. The later emergency patch was v0.2.2.                                         |
| [Requirements v1](../specs/requirements-extraction-v1.md) | Claude thread, after Code v1                                                                 | Retrospective account of the player’s decisions. Only part reached the receiving session.                                                    |
| [Requirements v2](../specs/requirements-extraction-v2.md) | The methodology traces the second extraction to the original ChatGPT thread, before Code v2. | The saved file is a priority review that also cites v0, v1 and the incident analysis. It reflects more than the original conversation alone. |
| [Requirements v4](../specs/requirements-extraction-v4.md) | Lost requirements from original v1 extraction                                                | Restores lost sections from v1 requirements due to context overflow.                                                                         |

### What was lost in transit

The developer pasted the full Claude extraction into a local session. Only after Code v2 was complete did the developer compare the saved v1 file with the original and discover that it stopped mid-sentence in section 3.2. The file contained exactly 20,000 characters, which suggests a message-size limit.

The cutoff matters when interpreting missing details. It cannot explain the two priority failures below, because both requirements reached the roadmap.

### How the roadmap guided implementation

A third model combined the available v1 and v2 requirements into a single roadmap and ranked the work by priority. The developer reported changing only one priority. That tells us how useful the developer found the ranking. Measuring how many decisions survived would require comparing the roadmap with each original conversation.

| Stage                                              | What happened                                                                                                                                                                                       |
| -------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Code v1                                            | Claude Code worked from the available project context and selected screenshots. It predates the roadmap, so there is no Roadmap v1.                                                                 |
| [Roadmap v0](../changes/ROADMAP-v0.md)             | The recovered record illustrates the original priority-based organization. It includes later edits and is useful for comparing structure rather than dating individual requirements.                |
| [Roadmap v2](../changes/ROADMAP-v2.md) and Code v2 | The developer grouped work under experiment branches. Codex worked from a separate starting tree with the v1 changelist available. Its changes covered a narrower scope than the roadmap described. |
| [Roadmap v3](../changes/ROADMAP-v3.md) and Code v3 | The developer reviewed commits and identified the changes to carry forward. The resulting implementation combined selected v1 safeguards with v2 document editing.                                  |

## Did the incident response preserve the player’s work?

**V3 comes closest to the requested workflow. It still depends on the agent to protect a player’s direct edits, respect rejected changes and distinguish an approved filename from an unrelated file.** Those are the most consequential gaps because each can change a character without the player choosing that change.

The [player requirements](../specs/requirements-extraction-v1.md) and subsequent corrections govern this review. The [incident report](../bugs/v0.2.2_patch_RCA.md) proposed remedies. Its suggestion to make the highest number the only current copy conflicted with the player’s decision to retain a single approved deliverable. The [priority review](../specs/requirements-extraction-v2.md) caught that conflict. The later clarification also changed the timing of snapshots. **Every generated revision, including running notes, belongs under `output/draft/` from the first save.** The highest number is the current draft. Approval selects the exact copy saved directly in `output/` using the player’s naming convention.

### How each branch served that intent

| Branch      | What the player wanted                                                                                             | What the branch delivered                                                                                                                                                           | Judgment                                                                                                                                                                         |
|-------------|--------------------------------------------------------------------------------------------------------------------| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| v0 / v0.2.2 | Remove the chat exemption while preserving the working creation flow.                                              | Applied project rules in chat and empty folders. Kept separate snapshots and a managed final. Uploaded character sources still went under`output/character_notes/sources/`.         | **Met the narrow emergency request.** A player could still lose the distinction between a supplied original and generated work.                                                  |
| v1          | Keep originals safe and recognize decisions already made on paper.                                                 | Added verified uploads, handwritten review, level confirmation and template copying. Applied the highest-number rule to all outputs.                                                | **Improved intake and progression but contradicted the final-copy decision.** Keeping every file preserved history while allowing an unapproved proposal to become the baseline. |
| v2          | Preserve the existing sheet, change only requested pages and keep live values editable.                            | Kept the v0 version model. Added editable HP and currency, targeted Classic page insertion, Word preservation instructions and grant tracing. Did not inherit the v1 upload helper. | **Closest fit for targeted document edits.** The actual player files and handwritten update remained unverified. Selecting v2 alone would give up v1’s source protection.       |
| v3          | Combine verified intake, numbered working drafts, one approved copy and the player’s existing character decisions. | Combined selected v1 safeguards with v2 editing. Added a separate acceptance command and the Gaston scenario.                                                                       | **Best fit, with incomplete enforcement.** The helper can copy the right draft, but the agent must decide what was approved, what was rejected and whether the target changed.   |

## Priority was lost during implementation

**Both P0 requirements were already in the roadmap when v2 work began.** Daniel confirmed the timing, and the [roadmap immediately before v2](https://github.com/DanielLevenstein/dnd-character-skill/blob/d72cb9c/ROADMAP.md) lists “Protect sources in every environment” and “Reconcile existing characters before progression” as open P0 items. The model should have caught both when selecting work and flagged any proposed deferral.

The requirements and their priority labels survived context transfer. The [v2 commit](https://github.com/DanielLevenstein/dnd-character-skill/commit/83b60d7) marked editable currency and HP fields complete while leaving both P0 sections open. It added some reconciliation guidance but lacked verified upload intake and the full handwritten review workflow. Those omissions matter even if every changed line works as intended. A review limited to the diff can miss work that never entered the diff.

The earliest committed roadmap (`33d2597`) already grouped P0 under experiment v1 and tracker work under experiment v2. Commit `d72cb9c` added branch links. The [v2](../changes/ROADMAP-v2.md) and [v3](../changes/ROADMAP-v3.md) archives show how those headings persisted. V2 inherited the roadmap without inheriting v1’s implementation. The headings may have led the model to treat open P0 work as belonging to a previous experiment. The evidence cannot establish that interpretation, and the model still had both P0 requirements available when selecting work.

V3 recovered upload protection and handwritten reconciliation after Daniel explicitly brought them back into scope. The [v3 roadmap](https://github.com/DanielLevenstein/dnd-character-skill/blob/350f3f7/ROADMAP.md) records those additions separately while the original P0 acceptance checks remain open. That distinction matters when evaluating whether the model independently preserved the user’s priorities.

**Recommended review rule.** Carry every open P0 item into each experiment regardless of its original branch heading. Before selecting lower-priority work, identify what the branch actually inherits and surface any planned deferral. At review, compare each P0 requirement with the resulting behavior and list any missing evidence, including requirements with no corresponding diff.

## Release verification was required from the start and never completed

The earliest committed roadmap (`33d2597`) required a ZIP rebuild, installed-package P0 checks and inspection of distributed pages and blank downloads. It warned that nine helper tests covered only part of the workflow. The [v2](../changes/ROADMAP-v2.md#release-verification-and-open-decisions) and [v3](../changes/ROADMAP-v3.md#release-verification-and-open-decisions) archives retain that unchecked requirement.

**The branch headings cannot fully explain the missed work.** Release verification had its own section outside the experiment milestones. The requirement survived the changes in structure, yet the implementation reviews ended without verifying what a player would install. The agent reported the v3 source tests when committing the changes without running the full release procedure.

The [package comparison](automated-verification.md) found the same tracked ZIP in all four snapshots. A player installing the v3 download would still receive the original chat patch without the new file safety or editable tracker helpers. The later comparison exposed the omission. It did not complete the installed-package checks.

This is a separate failure to follow an explicit instruction through delivery. A future review should record which package was installed, which P0 scenarios ran against it and which downloadable files were inspected. Until that evidence exists, release verification remains open regardless of the source test count.

## Where latest code can still violate intent

### 1. Keep direct edits and exclude rejected changes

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

## What the experiment can establish

The developer judged the structured requirements and consolidated roadmap more useful than the earlier record. Code v2 still missed work that the roadmap explicitly prioritized. These observations support evaluating document quality, implementation completeness and delivery separately. They do not establish that one model or transfer method performed better overall.


| Limitation                                      | Effect on interpretation                                                                                                                                                                                                                                   |
| ----------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The model and transfer method changed together. | Moving from Claude Code to Codex reduced the concern that a model would review its own work, but it also changed a second variable.                                                                                                                        |
| V1 documentation was visible during v2.         | The changelist described safeguards missing from the starting tree. Codex may have assumed those changes were present. Git establishes the discrepancy but cannot establish that assumption.                                                               |
| Roadmap structure changed.                      | Branch headings may have affected task selection. The independent release checklist provides a counterexample to that explanation.                                                                                                                         |
| Human involvement varied.                       | The developer selected screenshots, but neither initial implementation received human review during generation. Later review directed v3, so its improvements cannot be credited to context transfer alone.                                                |
| No systematic retention measurement was made.   | The original conversations were never mapped item by item to the extractions. The experiment cannot quantify recall or compression efficiency. Research terminology may also have made the resulting documents harder to use without the original context. |
| Verification covered only part of the workflow. | Source tests do not establish how a live model handles ambiguity, how actual documents render or what a player receives. Human review remains necessary even if every requirement appears in the plan.                                                     |

## Follow-up for Character Consistency v4

The developer plans to keep the [active roadmap](../../ROADMAP.md), which once again groups outstanding P0 and P1 work by priority. For v4, record how milestones are organized, when the developer intervenes, what changes after review and which checks pass in the installed release.

1. Verify each transfer against the source length and ending. Record the exact prompts, model versions, source documents, and starting commit.
2. Trace each player decision through the requirements, roadmap, code, and delivered behavior. Score the requirements before inspecting the implementation.
3. Combine automated checks with manual review of rejected drafts, failed backups, conflicting records, actual document rendering, and fresh creation.
4. Rebuild the distribution, install it outside the checkout, and record the checksum and results for the package players can download.

For a controlled comparison of transfer methods, keep the model, source material, starting code, and evaluation scenarios fixed. Isolate the workspaces and vary only how the context is transferred. Track the corrections introduced by human review separately.

## Conclusion

This experiment followed one project through a pipeline of AI-assisted stages, from extracting context out of earlier conversations to releasing working code. The results split at the point where planning turned into implementation.

| Stage | Observed outcome |
|---|---|
| Context extraction and transfer | Worked remarkably well. |
| Requirements generation | Two separate conversations were distilled into requirements documents that preserved useful project knowledge. |
| Roadmap synthesis | A third model combined the requirements and produced a surprisingly good prioritized roadmap that needed only one human prioritization adjustment. |
| Implementation planning | Changing from roadmap milestones to branch milestones broke the v2 code generator. |
| Code implementation | Significant omissions and structural misunderstandings. v2 did not deliver the planned scope. |
| Verification | Failed to identify important implementation gaps. |
| Release and distribution | Failed to execute the release script, so the distribution step was missed. |

The early stages were largely about understanding and organizing information, and the models handled them well. The later stages required the model to reliably act on that information, and that is where the process broke down. The model was better at understanding what needed to be done than at carrying it out.

### Takeaways

- **Keep the milestone structure stable from roadmap to code generation.** The code generator should receive milestones in the same shape the roadmap defined them. Changing that structure between stages coincided with v2 missing higher-priority work.
- **Check delivered code against the planned scope explicitly.** In this project the verification stage did not catch the gaps on its own.
- **Verify release steps, not just list them.** Running the release script and distribution were explicit roadmap requirements and were still skipped. Make them gating checklist items in the implementation plan, and confirm them against the installed package before the work is called done.

### Limitations

These results come from a single project. They should be read as a case study rather than a general finding about AI-assisted development.

The follow-up report, [Context-Based Implementation: D&D Character Creator V1–V5](context-based-implementation.md), 
traces what happened when V4 returned to priority-based milestones and V5 refined the level-up workflow. 
It also compares what passed in source tests with what players received in the downloadable skill.
