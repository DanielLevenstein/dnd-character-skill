# Context Consolidation Experiment: Methodology and Timeline

## 1. Objective

Evaluate whether information distributed across unstructured conversations could be consolidated into useful requirements specifications and a prioritized development roadmap, and whether those artifacts could guide subsequent AI-assisted implementation.

The experiment involved two separate conversation threads discussing the same underlying project.

Note:
This experiment was performed as part of an active software development project.
The timeline and methodology describe the process I went through to consolidate context from multiple context threads.
It is not some idealized experiment methodology.

## 2. Source Conversations

Two conversation threads provided the source material.


| Thread   | Origin          | Context                                                                                           |
| -------- | --------------- | ------------------------------------------------------------------------------------------------- |
| Thread 1 | Claude          | Claude conversation that included screenshots transferred from the original ChatGPT conversation. |
| Thread 2 | Offline ChatGPT | Original ChatGPT conversation discussing the project requirements.                                |
| Thread 3 | Offline ChatGPT | Followup thread for v5 code [context-based-implementation.md](context-based-implementation.md)   |

The threads were processed independently. Thread 1 included selected screenshots from Thread 2, but the two extraction operations produced separate requirements documents.

## 3. Requirements Documents

Four requirement documents were involved.


| Document        | Source                           | Timing and purpose                                                                                                 |
| --------------- | -------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| Requirements v0 | Original character creator skill | Existing requirements represented by the original skill rules.                                                     |
| Requirements v1 | Thread 1 (Claude)                | Extracted after Code v1 had already been developed.                                                                |
| Requirements v2 | Thread 2 (offline ChatGPT)       | Extracted before subsequent code generation.                                                                       |
| Requirements v4 | Thread 1 (Claude), full text     | Lost extraction text from Requirements v1 extraction, saved after Code v2. Sections 3.2 to 9 were missing from v1. |

Requirements v1 and v2 were independent extraction outputs from different conversation sources. They were not successive revisions of one another.

The difference in timing is important: Requirements v1 was retrospective relative to Code v1, while Requirements v2 was available before its corresponding implementation work.

**Note on truncation.** The Requirements v1 file (`docs/specs/requirements-extraction-v1.md`) was cut off mid-sentence in section 3.2 when it was saved. The developer pasted the complete extraction into a session running on the developer's machine, but the message was truncated on delivery and the session saved what arrived. The saved file is exactly 20,000 characters long, which points to a fixed message-size limit. The truncation was a transport limit, not an extraction failure, and it went unnoticed until the full text was compared later. Message-size limits between sessions are therefore a context-transfer risk in their own right. The roadmap and Code v2 were generated from that truncated copy, so sections 3.2 to 9 were not available to them. The complete text was saved afterwards as [Requirements v4](../specs/requirements-extraction-v4.md). Requirements v1 is kept as it was used, so the record shows what the models actually received.

## 4. Roadmap Generation

A third model received both Requirements v1 and Requirements v2.

It compared the documents, reconciled their contents, and generated a consolidated roadmap. The model was explicitly asked to prioritize features in order of importance.

The roadmap was generated from the combination of both requirement documents. It was not generated independently of either thread, nor was Roadmap v1 derived from Requirements v1 and Roadmap v2 derived from Requirements v2.

The roadmap was subsequently refined by the developer, who reorganized one item.

### Roadmap versions


| Version    | File                                      | Description                                                 |
| ---------- | ----------------------------------------- | ----------------------------------------------------------- |
| Roadmap v0 | [ROADMAP-v0.md](../changes/ROADMAP-v0.md) | Original roadmap generated from v1 & v2 requirements        |
| Roadmap v1 | None                                      | Skipped, because code v1 predated the ROADMAP file.         |
| Roadmap v2 | [ROADMAP-v2.md](../changes/ROADMAP-v2.md) | Human-edited roadmap used to generate code v2.              |
| Roadmap v3 | [ROADMAP-v3.md](../changes/ROADMAP-v3.md) | Model updates to the ROADMAP file after manual code review. |

## 5. Implementation Timeline


| Step       | Description                                                                                                  |
| ---------- | ------------------------------------------------------------------------------------------------------------ |
| Code v1    | Based on the available project context and existing implementation instructions.                             |
| Roadmap v0 | Used roadmap milestones to organize implementation work.                                                     |
| Roadmap v2 | Changed from roadmap milestones to branch-based milestones.                                                  |
| Code v2    | Generated using the v2 milestone structure, found to have clear gaps relative to the intended roadmap scope. |
| Code v3    | Manual code review: The developer identified changes to carry forward by reviewing the implementation.       |

## 6. Observations from Implementation Review

### Skill publishing step skipped

The model skipped running the skill release script for all three versions of the code produced. This issue cannot be attributed to issues in the generated ROADMAP.md file.
Having a language model which is asked to update a custom skill forget to release that skill prior to commits is a pretty bad failure mode.

### Implementation completeness

- The v2 implementation appeared more like a patch release than the broader scope described by the roadmap.
- Some documented v1 changes were apparently treated as already implemented, despite v1 and v2 using separate fresh repositories.
- The shared documentation included a list of v1 changes, which may have contributed to confusion between documented changes and completed implementation.
- Some requirements, including uploaded-file backup behavior and document-provenance edge cases, were not adequately carried into the implementation.
- The distribution script had not been run by the agents before pushing their changes.

### Roadmap format sensitivity

The implementation workflow became more structured over time, but the additional structure introduced an unexpected problem.

- Roadmap v0 organized work around roadmap milestones.
- Roadmap v2 changed to branch-based milestones.
- The model misunderstood the revised milestone format, which broke the v2 code generator.
- The intended benefit of more explicit implementation organization was therefore undermined by the model's interpretation of the roadmap structure.

This represents a distinct failure mode: adding structure to improve implementation reliability can introduce new failure points when the model does not correctly understand that structure.

## 7. Interpretation and Limitations

The experiment produced distinct outcomes at different stages.

**Requirement extraction and roadmap generation:** The resulting consolidated roadmap appeared to require very little human correction. Only one prioritization change was made by the developer.

**Implementation:** The later code generation did not reliably deliver the full scope represented by the roadmap. Manual review identified gaps that automated branch analysis had not caught.

**Implementation workflow:** Changing the roadmap format to branch-based milestones introduced an additional failure mode. The model's misunderstanding of the new format disrupted code generation rather than improving implementation reliability.

**Compression evaluation:** The original conversations were not systematically mapped against the extracted requirements. The extraction process was applied independently to two unstructured threads discussing the same subject. Consequently, the experiment does not provide a reliable quantitative measure of information retention or compression efficiency.

**Transfer truncation:** Requirements v1 was silently cut off at a message-size limit when it was passed to the session that saved it (see the [note on truncation](#3-requirements-documents)). The roadmap and Code v2 therefore worked from an incomplete copy, so some gaps attributed to extraction or implementation may instead come from transport. Any repeat of the experiment should check that each transferred document ends where its source ends.

The requirements documents are also adopted terminology from the research paper, which may have reduced their practical accessibility as standalone context-transfer artifacts.

The quality of the consolidated roadmap should therefore be evaluated separately from the quality of the resulting implementations.

### Automated Verification

After all three versions of the code were generated, I attempted to have a model evaluate the code on all three branches to determine which was most inline with the actual the requirements.
This test was almost a complete failure. It didn't find any of the gaps in requirements I listed in this report, and its check was almost entirely focused on automated tests passing, not requirement coverage.

The automated verification did find one issue with the code which is that none of the three branches had actually run the `release_skill.py` script before committing the code.
I am glad this was caught but a bit disturbed that it was an issue to begin with as previous sessions were successfully running that script prior to commits.
It's possible my attempt to give each thread a fresh context interfered with the model's ability to remember that detail about my project release process.

## 8. Conclusion

The consolidated roadmap needed only one change to its priorities, yet manual review still uncovered gaps in the implementation. That difference is why this experiment evaluates planning and delivery separately.

[Context-Based Implementation: D&D Character Creator V1–V5](context-based-implementation.md) follows the requirements into the code. It compares how the developer supplied context in V1, how the roadmap guided V4, and how testing and developer feedback shaped V5.
