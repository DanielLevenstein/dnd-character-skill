Character Creator – Requirements Extraction

Document type: Original product requirements reconstruction
Stage: Initial context consolidation
Authority: User-established requirements, decisions, and clarifications
Scope: Character creation, existing character maintenance, document generation, file management, and campaign continuity.

Classification key

- REQUIREMENT: Explicit product requirement.
- CLARIFICATION: User clarification of an existing requirement.
- DECISION: Explicit user-approved design decision.
- INFERENCE: Reasonable interpretation, not explicitly confirmed.
- PROPOSAL: Suggested approach not explicitly accepted.
- DISCOVERY: Problem or behavior observed during testing.
- UNRESOLVED: Question without a confirmed answer.
- SUPERSEDED: Requirement explicitly replaced by a later user decision.

---

1. Product Overview

1.1 Original purpose

REQUIREMENT: The project is a D&D character creator skill designed to help users create and maintain D&D characters through an AI-assisted workflow.

The project supports more than initial character creation. It also provides character-sheet generation, supporting documentation, and assistance with character development.

CLARIFICATION: The skill is intended to serve both:

- Players creating entirely new characters.
- Existing players who want to maintain, update, or expand established character records.

These are different workflows. Existing characters can have accumulated history, customized documents, previously selected abilities, and information that is not present in a newly generated character sheet.

DISCOVERY: Initial testing in a fresh campaign (K&C) went well. Introducing the skill into an established campaign (Typhon) exposed significant difficulties with character continuity, existing documents, and progression reconciliation.

This difference should be preserved when evaluating the product. Success in new-character creation does not establish that existing-character maintenance works equally well.

1.2 Supported rules systems

REQUIREMENT: Support both:

- D&D 5e 2014 rules.
- D&D 5e 2024 rules.

The skill should distinguish between the two rule versions rather than treating them as interchangeable.

REQUIREMENT: Support third-party material in addition to official D&D rules content.

CLARIFICATION: Third-party content does not necessarily follow the same publication conventions, pagination, or source organization as official books.

There is no basis for assuming that different printings or regional editions of a source will always have identical wording or page references.

1.3 Intended use cases

Established use cases include:

1. Creating a new D&D character.
2. Generating a character sheet.
3. Supporting existing characters and campaign progression.
4. Updating existing character documentation.
5. Maintaining character notes and supporting records.
6. Incorporating spells, abilities, equipment, feats, and other character options.
7. Producing downloadable and editable documents.
8. Supporting player-provided and third-party character-sheet formats.

---

2. Functional Requirements

2.1 New character creation

REQUIREMENT: The skill must support a guided new-character creation workflow.

DECISION: Keep the existing new-character dialog unchanged when adding optional document-generation capabilities.

The user explicitly stated:

«I want to keep the dialog for new characters the same.»

CLARIFICATION: New-character creation is an established working capability. Improvements to existing-character maintenance should not unnecessarily disrupt it.

DISCOVERY: The K&C campaign provided a successful real-world example of the skill being used with a fresh campaign.

The successful fresh-campaign workflow should be preserved rather than redesigned merely because existing-character maintenance exposed problems.

2.2 Existing character maintenance

REQUIREMENT: The skill must support existing characters, including characters whose sheets and supporting documents predate the skill.

Existing-character maintenance is not equivalent to creating a new character.

CLARIFICATION: Existing character records may contain:

- Printed character information.
- Handwritten updates.
- Handwritten corrections.
- Player-selected abilities.
- Campaign-specific equipment.
- Third-party or homebrew content.
- Historical notes.
- Character-specific document formatting.

The model must not assume that an existing character can be reconstructed solely from the printed portions of a character sheet.

REQUIREMENT: Preserve existing player choices.

The model must not silently replace, remove, or reselect choices already recorded by the player.

REQUIREMENT: Existing information should be distinguished from new decisions.

The model must not interpret missing or ambiguous information as permission to generate a replacement.

CLARIFICATION: A request to update a character sheet does not necessarily mean the character needs to advance a level.

The model must distinguish:

- Actual character level.
- Whether progression has already occurred.
- Whether the physical sheet has been updated.
- Whether the digital sheet has been updated.

INFERENCE: Existing-character maintenance should establish the current character state before performing progression or document-generation operations.

2.3 Character-state reconciliation

REQUIREMENT: Existing character information must be interpreted in context rather than blindly copied or replaced.

The model should recognize that:

- Physical sheets may contain newer information than digital records.
- Printed information may be older than handwritten annotations.
- Supporting documents may have different update histories.
- A digital character sheet can be outdated without the character itself being outdated.

CLARIFICATION: Physical and digital sheets do not need to be identical at every moment.

The user explicitly stated:

«There will always be changes on the physical sheet that aren't on the digital version. That's not always a bad thing.»

REQUIREMENT: Differences between records must not automatically be treated as errors.

The player determines which information reflects the actual game state.

DISCOVERY: In Typhon's campaign, the printed sheet indicated level 7, but a handwritten "+8" beside HP suggested that the character had already received an update.

The skill should have treated this as a reason to investigate the character's progression status rather than assuming another level-up was required.

INFERENCE: Character reconciliation should distinguish content authority from document age and formatting authority.

2.4 Character-sheet templates and formats

REQUIREMENT: Provide multiple character-sheet formats.

The project has developed multiple downloadable and model-populated templates, including:

- Classic PDF.
- Modern PDF.
- Extended Word.
- Extended PDF.
- Fancy PDF.
- Dynamic PDF.

The precise number of supported variants depends on how base templates and their variants are counted. The project has previously been described as supporting seven fillable character-sheet templates.

REQUIREMENT: Existing character-sheet formats must be supported, not just the skill's own templates.

REQUIREMENT: The skill must not silently change a player's selected character-sheet template.

CLARIFICATION: A previously uploaded character sheet may establish the player's formatting preference.

When the player supplies an existing sheet as a template and a current photograph as the character-information source, these documents have different purposes:

- The previous sheet supplies formatting.
- The current photograph supplies character information.

The model should not confuse these roles.

REQUIREMENT: Preserve the player's existing document formatting unless the player requests a change.

This includes existing character-specific layouts and supporting Word documents.

DECISION: The user is switching Typhon to a layout that provides more equipment space.

The specific requested modification is:

- Keep the first page of the existing sheet.
- Add the second page from the Classic template.

This is an explicitly authorized, targeted modification, not permission to replace the entire sheet.

CLARIFICATION: The user does not want existing work discarded merely because another template provides more space.

2.5 Uploaded third-party character sheets

REQUIREMENT: Support uploaded third-party character sheets.

The project was designed to accommodate user-provided character-sheet templates rather than requiring every player to use one of the built-in formats.

REQUIREMENT: The model must respect the intended purpose of an uploaded document.

An uploaded document may be:

- A source of character information.
- A formatting template.
- A previous version.
- A supporting reference.
- An existing notes document.

These roles are not interchangeable.

CLARIFICATION: If a previous document is supplied for formatting and a current photograph is supplied for content, the model should retain the former's layout while using the latter's character information.

REQUIREMENT: Do not automatically migrate a character to a built-in template.

2.6 Word documents and character notes

DECISION: Word is one of the selectable document formats because existing players are more likely to have accumulated notes in Word than in PDF files.

The user explicitly explained this rationale:

«Existing players are more likely to have existing notes in word than PDF files.»

REQUIREMENT: Support existing Word documents as part of character maintenance.

REQUIREMENT: Preserve the formatting and organization of existing character notes.

Typhon's notes document predates the skill and uses a different template format. The user invested substantial effort in its formatting.

The skill must not treat that document as unformatted raw text.

CLARIFICATION: The skill's Word template and a character-specific Word template are separate possibilities. Neither should be silently substituted for the other.

DISCOVERY: A generated notes document used neither the skill's Word template nor Typhon's existing template.

The cause was not established in this conversation.

2.7 Appendices and supplemental pages

REQUIREMENT: The skill supports custom PDF appendix generation when needed.

DECISION: Preserve the ability to generate custom PDF appendices rather than requiring complete character-sheet replacement when more space is needed.

CLARIFICATION: Existing notes can be handled in two ways:

- Dynamic appendix: incorporate notes into the structured/dynamic template.
- Extended appendix: preserve the existing Word document and use it as an extended appendix.

The player should be able to understand these as distinct document options.

DECISION: Existing character sheets may use optional supplemental pages.

The user is considering a small library of reusable add-on pages that the model can select when updating an existing character.

The existing new-character dialog should remain unchanged.

DECISION: The existing character-abilities page is one available supplemental page.

DECISION: The second page of the Classic sheet is a useful optional page for character backstory and related information.

DECISION: A loot appendix is a particularly useful potential addition.

The user described a possible layout:

- Lore on one side.
- Magic items along the bottom.
- Loot on the other side.

UNRESOLVED: Whether the loot appendix will become a formal downloadable template or how its final layout will be implemented.

UNRESOLVED: Whether equipment and magic-item details will share one appendix or have separate supplemental pages.

CLARIFICATION: Supplemental pages should support existing-character maintenance without adding unnecessary decisions to new-character creation.

2.8 Currency and editable fields

REQUIREMENT: Currency denominations should have distinct editable values associated with their respective icons.

The gold, silver, and copper icons should not be replaced by one generic input field.

DISCOVERY: A generated sheet used an input field for the currency section instead of creating individual fields for the gold, silver, and copper icons.

CLARIFICATION: The user considers this a minor issue that can be addressed in a future application version.

2.9 Rules and source-document retrieval

REQUIREMENT: Internet/Google search is used as the source of truth for rules information rather than relying exclusively on user-uploaded PDFs.

REQUIREMENT: The skill should support source retrieval for official and third-party material.

REQUIREMENT: Ask permission before using third-party rulebooks.

REQUIREMENT: Static source links are maintained for default 5e material.

CLARIFICATION: Page numbers should not be assumed to be stable across third-party publications or different printings.

DISCOVERY: The model failed to locate the feat Love Bites, although a simple Google search found it.

This demonstrates a retrieval failure, not evidence that the feat is invalid.

REQUIREMENT: The model must not treat its inability to find a source as evidence that the content does not exist.

UNRESOLVED: The precise search fallback strategy and source-verification requirements for unfamiliar third-party content.

2.10 Spells, abilities, feats, and equipment

REQUIREMENT: Preserve existing character choices, including handwritten entries.

REQUIREMENT: Existing spells must not be discarded or replaced merely because they are handwritten.

DISCOVERY: Staggering Smite was handwritten in the spell list but was not preserved during the level-up process.

DISCOVERY: Love Bites, the selected feat, was handwritten in the side panel rather than the normal feat section.

CLARIFICATION: The model should recognize character information even when it appears outside the conventional section.

DISCOVERY: Psionic Whips was recorded in the equipment area, but its origin and exact nature are uncertain.

The user suspects it may be a magic item from a previous campaign and is contacting the previous DM to verify its provenance.

REQUIREMENT: Unknown equipment and campaign-specific content must not be discarded simply because the model cannot identify a published equivalent.

UNRESOLVED: The origin, spelling, and mechanical properties of Psionic Whips.

2.11 Character statistics and progression

REQUIREMENT: Character progression must preserve the player's actual selections.

REQUIREMENT: Existing selections must be recognized before the model asks the player to make new choices.

The relevant decision states are:

- Already selected: preserve the choice.
- Selected but ambiguous: ask for clarification.
- Not selected: present the available options.

REQUIREMENT: The model must distinguish existing selections from newly proposed choices.

DISCOVERY: The model asked the user to select a skill despite a handwritten skill already appearing on the level 7 sheet.

DISCOVERY: The model failed to recognize handwritten spell and ability selections.

DISCOVERY: The model selected or applied an ability score increase that did not match the user's intended role-playing decision.

The user was considering moving the increase to Wisdom but had not yet resolved the discrepancy.

REQUIREMENT: Do not silently decide which ability score increase the player intended.

REQUIREMENT: Ability-score changes must be based on the actual selected progression options.

UNRESOLVED: The precise rules-validation and calculation workflow for distinguishing:

- Feats.
- Ability score improvements.
- Ability increases granted by feats.
- Equipment bonuses.
- Temporary effects.
- Derived statistics.

The conversation establishes the need for accurate progression but does not conclusively establish a complete implementation specification for all these calculations.

2.12 File handling and document generation

Directory structure

REQUIREMENT: Maintain the original input/output directory architecture.

The project uses distinct locations for:

- Input files.
- Drafts.
- Output files.
- Hidden machine-readable JSON data.

REQUIREMENT: Keep JSON files in hidden folders so ordinary users do not see internal machine-readable state.

REQUIREMENT: Separate character notes from final character sheets.

These are different document types with different purposes.

REQUIREMENT: Preserve the directory structure when operating through Google Drive integration.

CLARIFICATION: The original directory architecture is operational infrastructure, not merely a storage preference.

Input files

REQUIREMENT: Input files are immutable.

Files supplied by the player must not be modified by the model.

This is an explicit hard rule established during the discussion.

REQUIREMENT: Back up supplied files to the local filesystem when available.

REQUIREMENT: Process files from the input directory rather than modifying the original source.

REQUIREMENT: If a safe local backup cannot be created, processing must stop before modifying or processing the source.

REQUIREMENT: Files in the root directory are player-controlled and must be left untouched.

Drafts and outputs

DECISION: Retain the original workflow in which drafts are stored in the drafts folder and a single downloaded file is maintained for the final character sheet.

The user explicitly stated:

«I think the original call of storing drafts in the drafts folder and then keeping a single downloaded file for the final sheet was reasonable.»

REQUIREMENT: Model-created files belong in the output directory according to the existing project structure.

REQUIREMENT: Preserve previous versions rather than overwriting source material or approved historical versions.

REQUIREMENT: Present final output for player approval.

REQUIREMENT: Only after approval should the final version be uploaded to Google Drive.

REQUIREMENT: If Google Drive publication fails, preserve the approved local output and report the failure.

REQUIREMENT: Do not publish unapproved documents.

REQUIREMENT: Approval applies to a specific output version.

REQUIREMENT: A request to update a document does not authorize overwriting the source.

Versioning

REQUIREMENT: Retain the existing file-versioning architecture.

The user invested substantial effort in the original versioning system and does not want it removed merely because a tested operating mode bypassed it.

CLARIFICATION: The original design uses file separation, versioning, and output approval to protect player-created work.

REQUIREMENT: Never overwrite the original or its backup.

REQUIREMENT: When filenames conflict, preserve previous versions through the existing versioning system.

UNRESOLVED: The exact conflict-resolution and naming conventions should be taken from the original project specification rather than reconstructed or replaced from this conversation.

---

3. Architectural and Behavioral Constraints

3.1 Input files are immutable

REQUIREMENT: Input files must never be edited, overwritten, renamed, moved, or deleted by the model.

This rule applies regardless of operating mode.

CLARIFICATION: The user explicitly strengthened the original workflow after experiencing source-file loss.

The model must create a separate working copy before making changes.

3.2 Operating modes must not bypass safeguards

DISCOVERY: The skill text in the tested development version instructed the model to ignore input/output directory instructions when working in chat mode.

The user identified this as the explanation for several observed failures.

DECISION: The user had Claude remove that language while retaining the other working changes in "develop".

REQUIREMENT: Chat mode must not be exempt from the file-management architecture.

This is a particularly important architectural constraint because the original versioning and directory structure were deliberately designed to protect player documents.

CLARIFICATION: Removing the chat-mode exemption does not itself establish that the entire workflow is working correctly. The