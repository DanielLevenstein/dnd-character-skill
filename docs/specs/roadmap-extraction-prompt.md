Character Creator – Roadmap Items Extraction

You are performing the first stage of a multi-stage context consolidation experiment.

Your task is to extract the original product Roadmap Items for a D&D character creation skill from the supplied conversation history.

Primary Objective

Produce a structured Markdown document that captures the user's intended product behavior, Roadmap Items, design decisions, constraints, and reasoning.

This is a requirement reconstruction exercise, NOT an implementation review or product redesign.

The original user Roadmap Items are authoritative.

Critical Roadmap Items Preservation Rules

1. Never replace an explicit user requirement with an AI-generated interpretation.
2. Never assume that a later implementation decision represents an approved change to the original Roadmap Items.
3. Discovering a bug, limitation, or source-document inconsistency does not authorize changing the underlying product Roadmap Items.
4. Preserve distinctions between Roadmap Items, suggestions, experiments, and implementation decisions.
5. Do not invent missing Roadmap Items or resolve ambiguities through assumptions.
6. Preserve exceptions and edge cases, even when they complicate the overall design.
7. When the user corrects an AI interpretation, preserve the corrected interpretation rather than the original AI suggestion.
8. Do not discard a requirement simply because it appears redundant or has not yet been implemented.

Required Document Structure

1. Product Overview

- Original purpose of the project.
- Intended users and use cases, where explicitly established.
- Supported rule systems and character creation workflows.

2. Functional Roadmap Items

Organize Roadmap Items by functionality.

Include, where applicable:

- New character creation.
- Existing character maintenance.
- Character sheet templates and formats.
- Uploaded third-party character sheets.
- Rules and source-document retrieval.
- Character statistics and progression.
- Spells, equipment, abilities, and inventory.
- File handling and document generation.
- User interaction and approval Roadmap Items.

Do not assume every category is applicable.

3. Architectural and Behavioral Constraints

Capture Roadmap Items that govern how the system must behave.

Pay particular attention to:

- Input versus output files.
- Preservation of existing character information.
- Template selection and modification.
- User authorization and approval.
- Separation of different workflows.
- Source-of-truth Roadmap Items.

4. Design Decisions and Rationale

Record decisions the user explicitly made and why they made them.

Distinguish user decisions from AI recommendations.

5. Exceptions and Edge Cases

Capture unusual scenarios, special handling Roadmap Items, and conditions that might cause the model to make incorrect assumptions.

6. Roadmap Items Provenance

For each significant requirement, identify:

- The requirement itself.
- Whether it was explicitly stated, clarified, or inferred.
- Relevant conversation context or a short supporting quotation.
- Whether it was subsequently modified or superseded by an explicit user decision.

Do not fabricate quotations or conversation references.

7. Unresolved Questions

List ambiguities, contradictions, and decisions that the conversation does not conclusively resolve.

Do not resolve them yourself.

8. Excluded or Unverified Information

Identify:

- AI-generated recommendations that the user never approved.
- Implementation assumptions.
- Features whose implementation status cannot be established from the conversation.
- Potentially outdated or superseded information.

Classification System

Use these labels throughout the document:

- REQUIREMENT: Explicit product requirement.
- CLARIFICATION: User clarification of an existing requirement.
- DECISION: Explicit user-approved design decision.
- INFERENCE: Reasonable interpretation that is not explicitly confirmed.
- PROPOSAL: Suggested approach not explicitly accepted.
- DISCOVERY: Problem or behavior observed during testing.
- UNRESOLVED: Question without a confirmed answer.
- SUPERSEDED: Requirement explicitly replaced by a later user decision.

Output Roadmap Items

Produce a standalone Markdown document.

Use descriptive headings, tables where appropriate, and concise but sufficiently detailed explanations.

Prioritize completeness and traceability over brevity.

Do not impose a token limit during this extraction stage.

Do not use external sources, inspect code, or assume knowledge of the current implementation.

Do not produce a conventional executive summary that sacrifices important details.

The document should be suitable as an intermediate artifact for subsequent iterative compression into a maximum 350-token persistent state.

At the end, include a short section identifying the most important Roadmap Items that must survive future compression.
