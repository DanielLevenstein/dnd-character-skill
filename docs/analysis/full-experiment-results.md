# D&D Character Creator -- Context Transfer Experiment Results

**Status:** Working results document\
**Project:** D&D Character Creator skill\
**Experiment focus:** Context transfer, requirement preservation,
AI-assisted implementation, and delivery validation\
**Prepared:** 2026-12-14

## Summary of Findings

-   **Structured context transfer lost behavioral detail.** The v2
    (*Offline Recurrence*-inspired) process produced requirements
    documents and an implementation, but the implementation was largely
    minor rewording of rules and missed the digital-versus-photocopy
    document-provenance edge cases (Section 5.1).
-   **Critical requirements were missed in every version.** The v1
    model postponed backing up uploaded files to the input folder to a
    later release, and the v2 model ignored it entirely (Sections 5.2
    and 7.0).
-   **Roadmap priorities were not followed.** "Protect sources in every
    environment" and "Reconcile existing characters before progression"
    were in the v2 ROADMAP, but the model implemented lower-priority
    items instead (Section 7.0).
-   **Manual code review missed the roadmap gaps.** Review of the v1 and
    v2 code focused on detailed diffs and did not catch the items
    missing from the final ROADMAP (Section 7.0).
-   **Implementations diverged between environments.** Diff review found
    large gaps in implementation details that were not apparent when v2
    was first considered complete; this is not yet quantified
    (Section 5.3).
-   **Delivery was not validated.** No agent ran the skill distribution
    script before pushing, so users could have kept receiving the old
    skill despite repository changes (Section 5.4).
-   **Recovery required human-directed reconciliation.** The developer
    created v3 by reviewing v1 commits one at a time and selecting files
    to port; v3 has not yet been reviewed or tested (Section 6).

These are qualitative observations from one project. They do not show
that the *Offline Recurrence* mechanism itself is ineffective
(Sections 8 and 9).

## 1. Executive Summary

This experiment began as an investigation into whether an LLM could use
an offline context-consolidation process inspired by the *Offline
Recurrence* paper to preserve useful knowledge from a large body of
project context.

The source material came from the D&D Character Creator project, whose
requirements and development history were distributed across multiple
conversations and working environments.

The experiment produced several versions of the requirements and
implementation. Reviewing the resulting diffs revealed that the main
challenge was not simply whether a model could produce a compact or
structured requirements document. Important behavioral edge cases and
operational requirements were not consistently carried into the
generated requirements or implementation. The review also exposed a
release-process failure: the agents involved had not run the skill
distribution script before pushing changes, meaning the distributed
skill could remain outdated even when repository changes had been made.

The findings below distinguish observed events from interpretations and
items that still require verification. They do not establish that the
paper's mechanism itself is ineffective; they document what happened in
this particular project experiment.

## 2. Experiment Objective and Scope

The initial assignment asked participants to:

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
| **v0** | Original baseline | The original patch fix was pushed to `main`. This version was based on the original rules in the skill. |
| **v1** | Screenshot-based context transfer | Claude generated an implementation without human review. Context was transferred primarily by posting screenshots of ChatGPT conversations into Claude. The developer selected which portions of the conversation to transfer, providing some oversight. |
| **v2** | *Offline Recurrence*-inspired context transfer | Codex used a document-based adaptation of ideas from *Offline Recurrence*. The model generated requirements documents, and an initial implementation was made from the v2 requirements. |
| **v3** | Human-directed change reconciliation | After reviewing diffs and identifying gaps, the developer created an experiment branch by going through commits on the v1 line individually and listing files that appeared appropriate to port over. |

### 3.1 Requirements-document lineage

The experiment also produced three requirements-document versions:

-   **Requirements v0:** Based on the original rules in the skill.
-   **Requirements v1:** Used screenshots from the original ChatGPT message thread for context transfer.
-   **Requirements v2:** Used a md file generated using the requirements-extraction-prompt.md with the full thread as context.

The initial implementation for the v2 experiment was based on the v2
requirements.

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

The model generated requirements documents from the extracted context.
An initial implementation was then created using the v2 requirements.

This introduced a more structured requirements-extraction stage.
However, subsequent diff review revealed that important implementation
details and edge cases were not fully represented in the resulting
requirements and implementation.

## 5. Findings from Implementation Review

The original experiment was initially considered complete after the v2
implementation. The developer then began reviewing the diff files and
found substantial gaps in implementation details between the
environments.

The following findings emerged from that review.

### 5.1 Document provenance: digital versus photocopied character sheets

**Observation:** The v2 implementation appeared to consist largely of
minor rewording of rules. It did not handle the edge cases associated
with document provenance between digital and photocopy character sheets.

**Significance:** The distinction between digital documents and
photocopies affects how the character-sheet workflow must interpret and
handle its source material. A broad requirement to support character
sheets is not sufficient if the provenance-specific behavior and edge
cases are lost.

**Classification:** Requirements/behavioral-detail loss.

**Still to verify:** The precise original requirement wording, the
complete set of provenance edge cases, and the exact behavior missing
from each implementation should be documented from the original
conversation and code diffs.

### 5.2 Uploaded-file backups to the input directory

**Observation:** Neither of the generated versions implemented the
change requiring uploaded files to be backed up to the input directory
for reference.

**Significance:** This is an operational file-handling requirement. Its
omission means the generated implementations did not preserve all of the
intended file-management behavior.

**Classification:** Requirement omission / implementation gap.

**Still to verify:** Confirm the exact intended backup timing,
naming/versioning behavior, and handling of repeated uploads from the
original requirement source. Do not infer these details from the
omission alone.

### 5.3 Implementation details diverged between environments

**Observation:** Reviewing the diffs revealed fairly large gaps in
implementation details between the environments.

**Significance:** The requirements extraction and context-transfer
process did not, by themselves, ensure that all relevant implementation
knowledge was preserved or reproduced.

**Classification:** Context-transfer and implementation-reconciliation
gap.

**Still to verify:** Identify the specific files, commits, and behaviors
involved. The phrase "large gaps" is a summary of the developer's
review, not yet a quantified comparison.

### 5.4 Skill distribution script was not run

**Observation:** None of the agents had run the skill distribution
script before pushing their changes.

**Consequence:** If the changes had been accepted without review, new
users accessing the distributed skill would still have received the old
version, regardless of changes made in the working repository.

**Significance.** The [original roadmap](../changes/ROADMAP-v0.md#release-verification) explicitly required a rebuild, installed-package P0 checks and inspection of distributed pages and blank downloads. That instruction remained separate from branch milestones and was never completed. This limits how much of the implementation failure can be attributed to branch naming.

**Delivery evidence.** The [archive comparison](automated-verification.md) confirmed that all four tracked ZIPs were identical. The v3 download lacked both new helpers. The checksum establishes what was distributed through Git. It cannot establish whether anyone ran a temporary local build.

**Still open.** Run `python3 release_skill.py` to rebuild the skill ZIP and seven blank downloads. Install the rebuilt ZIP outside the checkout, replay the P0 scenarios and inspect the delivered files. Record the results against the candidate checksum.

## 6. v3: Human-Directed Reconciliation

After discovering the implementation gaps, the developer created an
experiment branch named v3.

The process was:

1.  Review the commits on the v1 line one at a time.
2.  Examine the changes made in each commit.
3.  List the files that appeared appropriate to port over.
4.  Use that review to guide selective porting into the v3 experiment
    branch.

This was a change in methodology. Rather than relying exclusively on a
generated requirements document to reconstruct the implementation, the
developer returned to the actual commit history and exercised direct
control over which changes should be carried forward.

**Current characterization:** v3 is a human-directed reconciliation
effort. Its success should not be assumed until the ported changes have
been reviewed and the resulting behavior tested.

## 7. Cross-Cutting Analysis

The observations point to several distinct stages that should not be
treated as interchangeable.

| Stage | Question | Failure observed |
| --- | --- | --- |
| Context selection and transfer | Did the receiving model get the relevant source context? | v1 depended on developer-selected screenshots; v2 used a structured protocol but still lost details. |
| Requirements reconstruction | Were the user's original requirements preserved? | Provenance edge cases and the input-directory backup requirement were absent from generated implementations. |
| Implementation | Did the code implement the intended behavior? | Diff review exposed substantial implementation gaps between environments. |
| Delivery | Did the distributed skill contain the new implementation? | The distribution script had not been run before pushes. |

### 7.0 Critical Requirements missed.

Several critical requirements completely missed in all version of the experiment.

1. The request to back up uploaded files to the input folder was postponed to a later release by the v1 model and ignored completely by the v2 model.
2. "Protect sources in every environment" and "Reconcile existing characters before progression" were both included in the v2 ROADMAP but ignored by the model during implementation in favor of lower priority items.
3. The subsequent manual review of v1 and v2 code didn't catch the missed items from the final ROADMAP due to it being too focused on the detailed code diffs.

### 7.1 Requirements are different from implementation

A requirements document can preserve a high-level feature while losing
the conditions that determine how that feature must behave.

For example, a general statement about supporting uploaded character
sheets does not necessarily preserve distinctions involving digital
documents, photocopies, provenance, or backup requirements.

Consequently, successful extraction of broad feature descriptions is not
sufficient evidence that the requirements have been preserved.

### 7.2 Implementation is different from delivery

The distribution-script finding demonstrates a separate failure mode.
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

Based on the observations recorded so far:

1.  **Structured context transfer did not guarantee complete
    requirements preservation.** The v2 process produced requirements
    documents and an implementation, but important behavioral details
    were still missing.
2.  **High-level summaries can conceal important edge cases.** The
    digital-versus-photocopy provenance distinction illustrates how a
    general feature description can fail to preserve operational
    behavior.
3.  **Some requirements were omitted from both generated
    implementations.** The uploaded-file backup requirement is a
    concrete example.
4.  **Diff review exposed implementation divergence that was not
    apparent at the original stopping point.**
5.  **Delivery validation was independently neglected.** The agents did
    not run the skill distribution script before pushing changes.
6.  **Human-directed reconciliation became necessary.** The v3 branch
    was created to selectively recover changes after commit-by-commit
    review.

These conclusions are limited to the observed versions and workflow.
They do not establish that one context-transfer method is universally
superior, or that the *Offline Recurrence* mechanism itself caused every
omission.

## 9. Limitations and Open Questions

The following information is needed before making stronger comparative
claims:

-   The exact prompts and model versions used for each requirements
    extraction and implementation.
-   The full contents and diffs of requirements documents v0, v1, and
    v2.
-   The exact source conversations used for each extraction.
-   A traceable mapping from each original requirement to its presence
    or absence in each generated requirements document.
-   A file-by-file and behavior-by-behavior comparison of the v1, v2,
    and v3 branches.
-   The exact provenance edge cases and expected behavior.
-   The exact input-directory backup requirement and its acceptance
    criteria.
-   Whether v3 has passed functional tests.
-   Whether the distribution script has since been run and the resulting
    distributed skill independently verified.
-   Whether the same final test questions and evaluation criteria were
    used across versions.

Until these details are recorded, comparisons should be described as
qualitative observations rather than controlled measurements.

## 10. Recommended Follow-Up Validation

The following are proposed next steps, not claims that the work has
already been completed.

-   [ ] Preserve the original source conversations and generated
    requirements documents.
-   [ ] Build a requirements traceability table linking original user
    statements to requirements v0, v1, and v2.
-   [ ] Record the digital-document versus photocopy edge cases and
    their expected behavior from the original source.
-   [ ] Record the uploaded-file backup requirement and its acceptance
    criteria.
-   [ ] Review the v3 ported commits and files.
-   [ ] Test the relevant character-sheet workflows, including document
    provenance and uploaded-file preservation.
-   [ ] Run the skill distribution script.
-   [ ] Inspect or test the distributed artifact to confirm that it
    contains the intended changes.
-   [ ] Record test results, failures, and any remaining discrepancies.

## 11. Overall Takeaway

The experiment began as a test of whether a model could compress a large
body of context into a small persistent representation and still answer
questions about the original material.

The development process revealed a broader practical challenge:
preserving context is not just about retaining facts. The transferred
knowledge must preserve the user's intent, behavioral edge cases,
operational constraints, and the steps required to deliver the resulting
software.

In this project, the structured context-transfer process did not prevent
important requirements and implementation details from being lost.
Subsequent diff review exposed those gaps, and the developer created v3
to reconcile changes through direct commit review. Separately, the
failure to run the distribution script showed that even repository-level
implementation changes do not guarantee that users receive an updated
skill.

The most defensible conclusion at this stage is that **context
consolidation must be evaluated not only by what a model can recall, but
also by whether the resulting requirements and actions preserve the
original intent through implementation and delivery.**

### Final Considerations

The original goal was to evaluate whether ideas from *Offline Recurrence* could help a model retain the context needed to continue development. **The experiment shows where this workflow lost the developer’s intent, but it cannot isolate the effect of the paper’s mechanism.** Four design choices limit that conclusion.

1. **The model and the transfer method changed together.** The developer switched from Claude Code in v1 to Codex in v2 to reduce the risk of a model favoring its own work during review. That decision introduced a second variable. Differences between the implementations could reflect the model, the transfer method, or their interaction.

2. **Requirements gathering and implementation were evaluated together.** A missing behavior can result from an omitted requirement or from a documented requirement that the model failed to implement. For example, source protection and reconciliation before progression were already marked P0 in the [roadmap before v2](https://github.com/DanielLevenstein/dnd-character-skill/blob/d72cb9c/ROADMAP.md). Their incomplete implementation shows a failure to act on available priorities. It does not establish that those priorities were lost during transfer.

3. **Neither initial implementation included a human review step.** The developer selected screenshots for v1 and later compared the code diffs. Neither activity provided an opportunity to correct misunderstandings during generation. This limits how well the results represent a development workflow in which a developer reviews requirements and changes as work proceeds.

4. **V2 had access to the v1 changelist.** Switching models left a shared source of context in the workspace. Codex could read descriptions of v1 changes even though the v2 starting branch did not inherit the v1 implementation. It may have treated those descriptions as evidence that safeguards already existed locally. The branch history establishes the discrepancy, but it cannot tell us whether the model made that assumption.

A follow-up experiment could hold the model and starting commit constant, isolate each workspace, and vary only the transfer method. Score the recovered requirements and their priorities before generating code. Then evaluate the implementation against the same player scenarios and record which omissions a human review catches. This would help locate where intent was lost and which interventions recovered it.
