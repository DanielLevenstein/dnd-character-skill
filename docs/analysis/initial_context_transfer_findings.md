# D&D Character Creator -- Context Transfer Experiment Results

**Status:** Working results document\
**Project:** D&D Character Creator skill\
**Experiment focus:** Context transfer, requirement preservation,
AI-assisted implementation, and delivery validation\
**Prepared:** 2026-12-14

## Summary of Findings

The [developer-reviewed methodology and timeline](methodology-and-timeline.md) is the primary account of the experiment. The [snapshot comparison](automated-verification.md) records what each committed version contained and which automated tests subsequently passed.

- **The consolidated roadmap required one human priority change.** A third model combined two independently extracted requirements documents. The developer later reorganized milestones around branches.
- **A transfer silently lost text.** Requirements v1 stopped halfway through a sentence in section 3.2. The complete extraction was recovered after Code v2. The cutoff occurred when transferring the document between sessions.
- **Code v2 delivered less than the roadmap specified.** It improved editable fields and gave some guidance on conflicting records. It lacked v1’s verified upload helper and detailed handwritten review procedure. Both priorities were visible before implementation.
- **Manual review guided Code v3.** The developer selected changes to carry forward. All 56 automated tests passed on the v3 snapshot. Live character updates and installed-package verification remained open.
- **The release process missed an explicit requirement.** The developer reported that agents skipped the distribution script before pushing. All four tracked ZIPs were identical and lacked the new helpers.

## 1. Executive Summary

The experiment asked whether an AI assistant could consolidate decisions scattered across D&D Character Creator conversations and use them to continue development. The developer found the resulting roadmap useful. The main discrepancy emerged between what the roadmap prioritized and what the coding agent delivered.

For example, the plan required safeguarding original uploads and checking handwritten changes before levelling a character. Code v2 improved HP and currency fields while leaving both safeguards incomplete. A partial document transfer cannot explain those two omissions because both priorities survived in the roadmap.

This is a qualitative study of one development workflow inspired by *Offline Recurrence*. The original conversations were never systematically scored against the extractions. The experiment cannot quantify retention or isolate the effect of the paper’s mechanism.

## 2. Experiment Objective and Scope

The initial assignment proposed the following sequence. The project record does not establish that context eviction or a scored multi-hop evaluation took place.

1.  Select a large, noisy artifact as the full context.
2.  Run multiple iterative consolidation passes.
3.  Compress the information into a small persistent state.
4.  Evict the original context.
5.  Test whether the compact state could support multi-hop reasoning
    about the original material.

The D&D Character Creator project was selected because its requirements
and development decisions had accumulated across multiple conversations
and environments.

The practical objective became broader during the experiment: determine
whether transferred and consolidated project context could support
accurate requirements reconstruction and implementation without silently
changing the user's original product requirements.

A central constraint was that implementation discoveries or
document-source problems must not automatically change the underlying
requirements of the original project.

## 3. Version History

The labels below describe the experiment's implementation branches or
versions. Requirements-document versions are discussed separately to
avoid conflating the two lineages.

| Version | Approach | Description |
| --- | --- | --- |
| **v0** | Emergency patch | The v0.2.2 patch applied project file rules in hosted chat and fresh folders. The original skill baseline used for Requirements v0 was v0.2.0. |
| **v1** | Screenshot-based context transfer | Claude Code worked from project instructions and context that included developer-selected screenshots. Code v1 predates Requirements v1 and the roadmap. |
| **v2** | Roadmap-guided implementation | Codex worked from the developer-edited, branch-based roadmap. The v2 starting tree contained a summary of v1 changes but did not inherit the v1 implementation. |
| **v3** | Human-directed reconciliation | After reviewing the code, the developer identified changes to carry forward. The agent integrated selected safeguards into the v2 codebase. |

### 3.1 Requirements-document lineage

The [reviewed timeline](methodology-and-timeline.md#3-requirements-documents) distinguishes four records. The requirements and implementation numbers have different meanings.

| Record | Source and timing |
|---|---|
| [Requirements v0](../specs/requirements-extraction-v0.md) | Baseline reconstructed from the existing skill rules. |
| [Requirements v1](../specs/requirements-extraction-v1.md) | Retrospective extraction from the Claude thread, which included screenshots from ChatGPT. |
| [Requirements v2](../specs/requirements-extraction-v2.md) | The timeline identifies the original offline ChatGPT thread as the source of the second independent extraction. The repository file bearing this label is a priority review that also references earlier records. |
| [Requirements v4](../specs/requirements-extraction-v4.md) | Complete text of the Claude extraction, saved after Code v2. It documents what was missing from the transferred v1 copy. |

The saved v1 text matches the first 20,000 characters of the 38,820-character v4 file exactly. The developer reported pasting the full text. The receiving session saved a partial section 3.2 and none of sections 4–9. The cutoff is consistent with a message-size limit. The roadmap generator and Code v2 lacked the remainder of this particular input.

## 4. Context-Transfer Methods

### 4.1 v1: Screenshot-based transfer

In v1, context was transferred from ChatGPT to Claude mainly through
screenshots of conversation content.

The developer selected which parts of the conversation Claude received.
This provided human oversight over context selection, but the
implementation itself was generated by Claude without human review.

This method depended on the developer identifying and selecting the
relevant portions of the original conversation.

### 4.2 v2: Offline Recurrence-inspired protocol

In v2, the developer adapted ideas from *Offline Recurrence* into a
document-based context-transfer workflow.

The two source threads were processed independently. A third model compared the available Requirements v1 and v2 and produced a single roadmap ordered by priority. The developer changed one priority and later grouped milestones by branch.

- [Roadmap v0](../changes/ROADMAP-v0.md) used priority-based milestones. Code v1 already existed, so there was no Roadmap v1.
- [Roadmap v2](../changes/ROADMAP-v2.md) used branch-based milestones and guided Code v2.
- [Roadmap v3](../changes/ROADMAP-v3.md) recorded updates following manual review.

The developer identified a misunderstanding of the revised milestone structure during Code v2 generation. The experiment did not repeat the same task with only the headings changed, so the size of that effect is unknown.

## 5. Findings from Implementation Review

The original experiment was initially considered complete after the v2
implementation. The developer then began reviewing the diff files and
found substantial gaps in implementation details between the
environments.

The following sections distinguish the developer’s review from subsequent checks of the committed branches.

### 5.1 Document provenance: digital versus photocopied character sheets

**Expected behavior.** A marked-up paper sheet may supply current facts while an older Word document supplies formatting. When the printed level and handwritten changes disagree, the player decides what is current. The agent should confirm whether the level-up already happened before applying any benefits.

**Snapshot evidence.** Code v2 explicitly distinguished facts, formatting examples and prior versions. It instructed the agent to resolve conflicting annotations and count each grant once. It also introduced a PDF tracker script and regression tests. Describing the implementation as minor wording changes understates that work.

**Remaining gap.** The developer’s review found the digital-versus-paper cases incomplete. V2 lacked v1’s detailed procedure for inventorying handwriting, preserving ambiguous entries, and confirming the current level. The [Gaston fixture](../../tests/fixtures/existing_sheets/character-level-up.md) and [review criteria](../../tests/fixtures/existing_sheets/Gaston-level-up.md) separate the simulated input from the expected response. Reading Markdown cannot verify recognition of handwriting in a photo.

### 5.2 Uploaded-file backups to the input directory

The [player requirements](../specs/requirements-extraction-v1.md) call for an immutable backup before processing, with processing stopped if the backup fails. The reviewed timeline identifies incomplete coverage of this workflow. The committed versions differ.

- **Code v1** included store_upload() in file_safety.py (f09b22b), instructions to use it before reading uploads, and automated tests. The helper verified file contents, reused identical copies, and preserved distinct same-name uploads. Its presence does not establish that every live session invoked it.
- **Code v2** retained the older character-source location under `output/character_notes/sources/`. It lacked v1’s helper for verified storage under `input/uploads/`.
- **Code v3** added attachment intake during initialization and automatic archiving for external sources in managed template and tracker workflows. The agent still has to supply all relevant attachments. Hosted backup failure and original-file preservation remain live acceptance checks.

### 5.3 Implementation details diverged between environments

The developer used separate starting trees. The [v1 change summary](https://github.com/DanielLevenstein/dnd-character-skill/blob/350f3f7f65f8afaf38b84f5e291fe24ebca80f9e/docs/changes/changes-v1.md) was available to the v2 agent, but the underlying v1 implementation was absent. Code v1 included file safety and handwritten review. Code v2 introduced editable trackers and targeted document preservation. Code v3 combined selected behavior from both.

This difference supports the developer’s concern that a reader could mistake documented changes for locally available functionality. The evidence does not reveal whether the model made that assumption or how many implementation gaps it explains.

### 5.4 Experimental changes were missing from the release ZIP

**Developer observation.** The [reviewed timeline](methodology-and-timeline.md#6-observations-from-implementation-review) reports that the agents had not run the distribution script before pushing their changes. The original v0.2.2 emergency patch already had a rebuilt ZIP. The missed rebuild concerns the subsequent experimental changes.

**Significance.** The [original roadmap](../changes/ROADMAP-v0.md#release-verification) explicitly required a rebuild, installed-package P0 checks, and inspection of distributed pages and blank downloads. That instruction remained separate from branch milestones and was never completed. This limits how much of the implementation failure can be attributed to branch naming.

**Delivery evidence.** The [archive comparison](automated-verification.md) confirmed that all four tracked ZIPs were identical. The v3 download lacked both new helpers. The checksum establishes what was distributed through Git. It cannot establish whether anyone ran a temporary local build.

**Still open.** Run `python3 release_skill.py` to rebuild the skill ZIP and seven blank downloads. Install the rebuilt ZIP outside the checkout, replay the P0 scenarios, and inspect the delivered files. Record the results against the candidate checksum.

## 6. v3: Human-Directed Reconciliation

The developer reviewed v1 changes individually and selected files and behaviors to carry forward. The agent ported the selected work onto the v2 baseline and committed it as Code v3. The [v3 change record](../changes/changes-v3.md) documents the upload workflow, separate draft and accepted copies, and handwritten level-up scenario.

**Verification status.** The [source test record](automated-verification.md) reports 56 passing automated tests for Code v3. Subsequent review also identified limits. The helper selects the highest draft number without tracking rejection, and the caller must detect player edits before replacing an accepted copy. Live dialogue, photo recognition, actual player document preservation, and verification of the installed release remain open.

## 7. Cross-Cutting Analysis

The observations point to several distinct stages that should not be
treated as interchangeable.

| Stage                        | Question | Failure observed |
|------------------------------| --- | --- |
| Automated verification       | Which implementation best matched the player’s requirements? | The reviewing model focused on passing tests and missed every documented requirements gap. It did flag the outdated release ZIP. |
| Context selection and transfer | Did the receiving model get the intended material? | The Claude thread contained selected screenshots. The saved v1 extraction was truncated during a later transfer. |
| Requirements reconstruction  | Did the roadmap preserve the priorities? | Two critical safeguards survived. The full set of original decisions was never scored systematically. |
| Implementation               | Did the code deliver those priorities? | V2 left both safeguards incomplete while delivering lower-priority tracker work. |
| Delivery                     | Did the tracked ZIP contain the new behavior? | All four snapshots contained the same ZIP. |

### 7.0 Critical requirements left incomplete

The [roadmap before Code v2](https://github.com/DanielLevenstein/dnd-character-skill/blob/d72cb9c/ROADMAP.md) already listed “Protect sources in every environment” and “Reconcile existing characters before progression” as P0. The v2 commit checked off HP and currency fields while leaving those P0 checks open. The developer reported that the initial diff review missed the priority discrepancy. Subsequent review prompted targeted recovery in v3.

The release checklist sat outside the branch milestones and remained incomplete as well. Branch grouping alone cannot account for every missed instruction.

### 7.1 Requirements are different from implementation

A requirements document can preserve a high-level feature while losing
the conditions that determine how that feature must behave.

For example, a general statement about supporting uploaded character
sheets does not necessarily preserve distinctions involving digital
documents, photocopies, provenance, or backup requirements.

Consequently, successful extraction of broad feature descriptions is not
sufficient evidence that the requirements have been preserved.

### 7.2 Implementation is different from delivery

The unchanged ZIP demonstrates a separate failure mode.
Even if an agent makes the intended repository changes, users may not
receive those changes unless the required packaging or distribution
process is completed and verified.

The delivery process therefore needs its own explicit validation step.

### 7.3 Human review provided a reconciliation mechanism

The v3 process reintroduced direct inspection of the commit history and
selective human decisions about which changes to port.

This does not prove that human review will always identify every issue.
It does show that, in this experiment, reviewing the diffs revealed
problems that had not been recognized when the initial v2 implementation
was considered complete.

## 8. Provisional Conclusions

1. **The developer found the roadmap useful.** It required one priority adjustment. That judgment does not measure how much conversation detail survived.
2. **The transfer lost part of a document.** The saved prefix can be compared with the recovered text. Attribution of individual code omissions to that cutoff requires separate evidence.
3. **Implementation missed documented priorities.** Source protection and progression checks were present in the plan before Code v2.
4. **Human review identified complementary work.** V3 recovered selected safeguards while retaining v2’s editing features. Live acceptance remains incomplete.
5. **Delivery needed independent verification.** The tracked ZIP did not change across the four snapshots.

## 9. Limitations and Open Questions

**Only one compression round was performed.** A second consolidation pass comparing the transferred document with the original extraction might have caught the 20,000-character cutoff before roadmap generation.

Stronger comparisons would require the original conversations, exact prompts and model versions for each run, and a mapping from each player decision to the text each session actually received.
The project has no set of scored questions for all four versions.
The source test suites also differ in scope, so their pass counts cannot rank transfer methods.

The [reviewed methodology](methodology-and-timeline.md#7-interpretation-and-limitations) identifies another possible limitation. Terminology borrowed from the research paper may have made the requirements less accessible to a reader without the original context. The experiment did not measure that effect.

## 10. Recommended Follow-Up Validation

- [ ] Preserve the source conversations and prompts. Verify the length and final lines of each transfer.
- [ ] Map original decisions to the available v1 and v2 inputs, the recovered v4 text, the roadmap, and the behavior delivered. Record where each discrepancy first appears.
- [ ] Replay the conflicting-document and upload-failure scenarios in hosted chat and a fresh installation. Check original bytes, rejected drafts, direct edits, and approved filenames.
- [ ] Compare the rendered player documents and repeat the new-character dialogue independently.
- [ ] Rebuild the release and test the exact installed candidate against the [release checklist](automated-verification.md).
- [ ] For Code v4, record the remaining roadmap work, milestone structure, human interventions, and functional results.

## 11. Overall Takeaway

**Preserving a requirement during context consolidation does not guarantee that an agent will act on it.** The consolidated roadmap needed only one priority adjustment from the developer. Yet Code v2 left two documented P0 safeguards incomplete, automated review focused on passing tests and missed the requirements gaps, and the tracked ZIP never received the later fixes despite an explicit release checklist.

Another consolidation round might have caught the truncated transfer. Its effect on these later failures is uncertain because the relevant instructions were already available. A follow-up experiment could hold the roadmap constant and track how each requirement influences implementation, review, and delivery.

### Final Considerations

The original goal was to evaluate whether ideas from *Offline Recurrence* could help a model retain the context needed to continue development. **The experiment shows where this workflow lost the developer’s intent, but it cannot isolate the effect of the paper’s mechanism.** Four design choices limit that conclusion.

1. **The model and the transfer method changed together.** The developer switched from Claude Code in v1 to Codex in v2 to reduce the risk of a model favoring its own work during review. That decision introduced a second variable. Differences between the implementations could reflect the model, the transfer method, or their interaction.

2. **Requirements gathering and implementation were evaluated together.** A missing behavior can result from an omitted requirement or from a documented requirement that the model failed to implement. For example, source protection and reconciliation before progression were already marked P0 in the [roadmap before v2](https://github.com/DanielLevenstein/dnd-character-skill/blob/d72cb9c/ROADMAP.md). Their incomplete implementation shows a failure to act on available priorities. It does not establish that those priorities were lost during transfer.

3. **Neither initial implementation included a human review step.** The developer selected screenshots for v1 and later compared the code diffs. Neither activity provided an opportunity to correct misunderstandings during generation. This limits how well the results represent a development workflow in which a developer reviews requirements and changes as work proceeds.

4. **V2 had access to a summary of v1 changes.** Switching models left a shared source of context in the workspace. Codex could read descriptions of v1 changes even though the v2 starting branch did not inherit the v1 implementation. It may have treated those descriptions as evidence that safeguards already existed locally. The branch history establishes the discrepancy, but it cannot tell us whether the model made that assumption.

A follow-up experiment could hold the model and starting commit constant, isolate each workspace, and vary only the transfer method. Score the recovered requirements and their priorities before generating code. Then evaluate the implementation against the same player scenarios and record which omissions a human review catches. This would help locate where intent was lost and which interventions recovered it.
