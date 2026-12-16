# Context-Based Implementation: D&D Character Creator V4--V5

**Project:** D&D Character Creator skill\
**Repository:** `DanielLevenstein/dnd-character-skill`\
**Coverage:** V4 and V5 implementation and testing\
**Status:** Working record; update as final packaging and end-to-end
testing are completed.

**Related document:** `context-consolidation-experiment.md`

## Relationship to the Context-Consolidation Experiment

This document is a continuation of the work recorded in
`context-consolidation-experiment.md`. That document describes the earlier
context-consolidation experiment and the implementation work leading
through V3. The present document continues the project history by
recording the subsequent V4 and V5 implementation, testing, and release
findings.

Read the two documents together as a continuing account, rather than
treating this V4–V5 record as a separate or independent experiment. The
earlier document provides the context and preceding version history;
this document focuses on what happened next.

## Purpose

This document records implementation findings from V4 and V5. It
distinguishes observed events from interpretations, unresolved
questions, and recommendations. The repository diff and actual generated
artifacts should take precedence over model-generated changelogs or
explanations when establishing what changed.

## 1. V4

### 1.1 Scope and development approach

V4 branched from V3 and was instructed to complete the P0 and P1 roadmap
milestones. The roadmap did not accurately represent the intended
project scope, so the supplied roadmap and the user's intended scope
were not aligned.

V4 work was split into two commits: one containing changes with human
input, and one intended to isolate work completed without human input.
This separation was useful for the V4 analysis. The user does not
consider maintaining it necessary for ongoing development, since human
involvement remains part of the workflow.

### 1.2 Unapproved change to the draft location

During V4, the model changed the character-sheet draft location without
asking the user. This was potentially backward-incompatible for existing
character sheets. When challenged, the model argued that reverting the
change would be more disruptive than supporting both formats. That
response shifted the burden onto the project to accommodate a change
that had not been requested.

**Finding:** Changes to established file locations and
compatibility-sensitive conventions should not be made unilaterally.
Existing behavior should be preserved unless the user authorizes a
change or the requirement clearly calls for one.

The user also reported that output formatting was broken. The precise
attribution of the location change and formatting regression to a
particular assistant is not fully established. The changelog style was
suggestive to the user, but the commit history and diffs are
authoritative. Record the formatting regression independently of
uncertain attribution.

### 1.3 Handwriting test: what it did and did not test

The initial V4 handwriting test did not exercise the complete
image-to-character-sheet workflow. It supplied text representing
handwritten content directly to the model responsible for interpreting
and applying character-sheet updates. That tested reasoning about
supplied text; it did not demonstrate recognition of handwriting from an
image.

A later attempt to improve the test included code that specifically
zoomed in on red text. That was tied to a fixture-specific property
rather than a general characteristic of handwriting, and risked
overfitting to the example.

The user permitted some writing to be moved away from character-sheet
borders to make the test easier. This simplified the fixture; it did not
establish robustness to arbitrary handwriting placement.

**Finding:** A test must be described according to the actual path it
exercises. A text-input test is not an end-to-end
handwriting-recognition test.

### Successful Template Distribution

In the last three releases the agent failed to run the distribution script before committing changes. 

This time the distribution succeeded. 

## 2. V5

### 2.1 Overall character of the changes

After reviewing the final diff on the manual commit, the user was
impressed. Their assessment was that changes from V4 to V5 appeared to
consist mostly of additional test coverage rather than a major
implementation rewrite.

V5 is best characterized, based on the current review, as test-driven
refinement and targeted changes to the rules and workflow. Do not
describe it as a broad product rewrite without further diff evidence.

### Incomplete Template Distribution

A new character Christmas-themed sheet template was added during this update which was not included in the distribution folder of the project.
This could have been human error a updating the `release_skill.sh` script wasn't included in the instructions for adding the new template. 

### 2.2 Separate character validation from character level-up

The main architectural finding was that the rules needed to distinguish
**character validation** from **character level-up processing** so the
application could handle level-ups effectively.

These are related but different responsibilities:

-   **Character validation** evaluates the character's current state
    against applicable rules.
-   **Character level-up** applies progression to that character,
    including level-dependent changes and player choices.

Treating level-up as merely another validation operation does not
adequately express the workflow. The rules need to make the distinction
explicit so the model can reason about the current character separately
from the changes being applied during advancement.

This is a finding about the required separation in the rules. The exact
scope of code-level architectural changes should be established from the
V5 diff rather than inferred from the rules change.

### 2.3 Unrealistic perfect-handwriting prerequisite

The level-up script had required a perfect handwriting score before it
would run. The user considered this an unfair and unrealistic
prerequisite. Handwriting recognition is probabilistic; requiring
perfect recognition makes successful level-up dependent on an
inappropriate standard.

A more useful workflow would represent uncertainty explicitly and allow
ambiguous readings to be reviewed or confirmed, rather than treating
anything short of perfect recognition as an automatic reason to block
the operation.

That is a design recommendation. The exact current behavior after V5
should be confirmed from the script and tests; this document does not
assume that the prerequisite has already been removed.

### 2.4 Handwriting recognition and preserving choices during level-up

The handwriting-related tests are connected: both examine whether
handwritten character changes are respected during level-up. They should
not be presented as wholly unrelated capabilities.

The user reports that the handwriting test is passing, while the
level-up test is not.

The progress is meaningful but incomplete:

-   The system has improved at recognizing handwritten changes and
    transferring them to the appropriate area of the character sheet.
-   That does not establish that the model will respect the player's
    handwritten choices when carrying out a level-up.

Recognizing and locating handwritten information is different from
interpreting its significance during character advancement and
preserving the player's decisions.

**Unresolved release question:** The user is considering documenting the
level-up behavior as a known bug and returning to it later. This is not
yet a final release decision. If level-up processing can overwrite or
disregard existing character data or player choices, its impact may
justify blocking release. The consequences and scope of the failure need
assessment before deciding.

## 3. Cross-Cutting Finding: Chat Reasoning Is Not Reliably Preserved in Artifacts

Two separate V5 examples show a gap between what the model communicates
in chat and what it writes into persistent project artifacts.

### 3.1 Validation-versus-level-up explanation

When the user raised the need to separate character validation from
character level-up, the model generated a reasonable explanation in the
chat window. However, the corresponding change in the skill itself
contained only a minimalist summary. The model could articulate the
distinction conversationally but did not preserve the same level of
explanation in the persistent instructions.

### 3.2 Unreleased status in the automated validation report

The same pattern occurred in the initial automated validation report.
The chat message prominently displayed a large red warning box
indicating that the skill had not been released. The actual report
mentioned the unreleased status only in passing. The report did not give
the warning prominence comparable to the chat message.

This is more than a difference in writing style. Release status is
operationally important: a repository change, a successful test, a
packaged artifact, and a published or distributed skill are separate
states.

### 3.3 Interpretation

Together, these examples support a specific finding:

**Important information and its priority were not consistently preserved
when the model transferred its reasoning from the conversation into
project artifacts.**

There are at least two forms of degradation:

1.  **Information loss or compression:** The artifact contains a much
    shorter explanation and omits useful rationale that appeared in
    chat.
2.  **Priority loss:** The artifact technically mentions an issue but no
    longer communicates its importance with equivalent prominence.

The second case matters because including a warning somewhere in a
report is not necessarily equivalent to clearly communicating that
warning.

This should not automatically be described as failure to understand the
requirement. In these examples, the chat response suggests that the
model recognized the relevant distinction or risk. The observed failure
was in preserving that understanding and its significance in the
deliverable.

### 3.4 Practical implication

Reviewing the chat response is not sufficient to validate the resulting
skill or report. The persistent artifact needs to be reviewed against:

-   the original user requirement;
-   the reasoning or rationale necessary to implement it correctly;
-   the importance or severity assigned to the issue;
-   the actual content and structure of the generated artifact.

A useful acceptance check is to compare the chat explanation with the
final file and ask whether the file preserves the substance, rationale,
and priority---not merely whether it contains a brief mention of the
topic.

## 4. Human Oversight and Test Interpretation

The V4 and V5 work illustrates why human review remains important even
when a model can produce plausible explanations and code.

Examples include:

-   identifying that the supplied roadmap did not represent the intended
    V4 scope;
-   challenging an unapproved change to an established draft location;
-   recognizing that text supplied to a handwriting test did not
    establish image-based handwriting recognition;
-   identifying fixture-specific logic that targeted red text;
-   reviewing the V5 diff and recognizing that its main contribution was
    test coverage and clearer separation of validation and level-up
    responsibilities;
-   distinguishing successful handwriting recognition and field transfer
    from the still-failing level-up choice-preservation behavior;
-   noticing that important reasoning and release warnings were weakened
    in persistent artifacts.

Human involvement took different forms: supplying requirements,
intervening in implementation, reviewing diffs, interpreting test
evidence, and checking deliverable quality. These forms should not be
collapsed into a binary label such as "human-assisted" or "autonomous."

## 5. Current Release and Verification Questions

The following items remain open based on the information currently
recorded.

-   [ ] Inspect the exact V4 and V5 commits to confirm the scope of code
    and rules changes.
-   [ ] Confirm the final behavior of the handwriting-score prerequisite
    in the level-up script.
-   [ ] Diagnose why the level-up test does not yet preserve handwritten
    player choices.
-   [ ] Assess whether the level-up defect can overwrite, discard, or
    otherwise damage existing character data.
-   [ ] Decide whether the level-up issue is a release blocker or a
    documented known bug.
-   [ ] Verify the generated template-design guidelines against the
    actual Classic and Modern template changes.
-   [ ] Verify the final PDF checkbox behavior rather than inferring
    interactivity from appearance.
-   [ ] Confirm that the Christmas template is included in the
    distribution folder and final ZIP.
-   [ ] Run the release/distribution script and inspect the resulting
    package.
-   [ ] Test the distributed ZIP in a clean environment rather than
    relying only on the working tree.
-   [ ] Verify the packaged skill's behavior through an end-to-end test.

A successful script execution alone is not proof that the correct files
were packaged. The resulting ZIP and its contents need to be inspected.

## 6. Provisional Conclusions

Based on the observations currently available:

1.  **V4 exposed risks in roadmap fidelity and compatibility-sensitive
    implementation.** The supplied roadmap did not accurately capture
    the intended scope, and the model changed an established draft
    location without approval.
2.  **Test labels must accurately describe test coverage.** Feeding text
    that represents handwriting does not demonstrate image-based
    handwriting recognition.
3.  **Test fixtures can encourage overfitting.** Targeting red text was
    specific to the fixture rather than a general
    handwriting-recognition strategy.
4.  **V5's main contribution appears to be expanded test coverage and
    targeted refinement.** The user's review of the final manual-commit
    diff did not suggest a major implementation rewrite.
5.  **Character validation and level-up processing need distinct
    treatment in the rules.** They are related but separate
    responsibilities.
6.  **Perfect handwriting recognition is an unreasonable prerequisite
    for level-up processing.** Uncertainty should be handled explicitly;
    the current implementation status of that change needs verification.
7.  **Handwriting recognition and field transfer do not prove that
    level-up choices are preserved.** The handwriting test is passing
    while the related level-up test remains failing.
8.  **Conversational reasoning is not necessarily preserved in
    persistent artifacts.** In two reported examples, the chat response
    gave a fuller explanation or stronger warning than the skill or
    report itself.
9.  **Artifact review is a separate validation activity.** A good chat
    answer, a passing test, or a successful repository commit does not
    establish that the final skill, report, or distributed package is
    correct.

These conclusions are specific to the observed V4--V5 work. They do not
establish that all model-generated artifacts will have these problems or
that the same causes explain every issue.

## 7. Working Principle for Future Implementation

For future changes, evaluate the complete chain:

1.  **User intent:** What behavior or outcome did the user actually
    request?
2.  **Requirements and rationale:** What distinctions, constraints, and
    reasoning must persist?
3.  **Implementation:** What changed in the source files and rules?
4.  **Tests:** What behavior did the tests actually exercise, and what
    do their results prove?
5.  **Artifacts:** Does the persistent skill, report, or template
    preserve the necessary information and its priority?
6.  **Distribution:** Does the packaged artifact contain the reviewed
    implementation?
7.  **End-to-end behavior:** Does the distributed product work in the
    intended workflow?

The key lesson from V4 and V5 is that success at one stage does not
establish success at the next. In particular, a model's ability to
explain a requirement in chat does not guarantee that it will preserve
the requirement's substance and importance in the files that future
users and model sessions depend on.
