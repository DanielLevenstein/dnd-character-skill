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

DISCOVERY: Initial testing in a fresh campaign (K&C) went well. Introducing the skill into an established campaign (Gaston) exposed significant difficulties with character continuity, existing documents, and progression reconciliation.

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

DISCOVERY: In Gaston's campaign, the printed sheet indicated level 7, but a handwritten "+8" beside HP suggested that the character had already received an update.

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

DECISION: The user is switching Gaston to a layout that provides more equipment space.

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

Gaston's notes document predates the skill and uses a different template format. The user invested substantial effort in its formatting.

The skill must not treat that document as unformatted raw text.

CLARIFICATION: The skill's Word template and a character-specific Word template are separate possibilities. Neither should be silently substituted for the other.

DISCOVERY: A generated notes document used neither the skill's Word template nor Gaston's existing template.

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

CLARIFICATION: Removing the chat-mode exemption does not itself establish that the entire workflow is working correctly. The complete changes still require review and testing.

3.3 Source-of-truth separation

REQUIREMENT: The model must distinguish between:

- Character information.
- Document formatting.
- Historical document versions.
- Generated drafts.
- Approved final documents.

An uploaded file does not automatically make all its contents authoritative.

CLARIFICATION: A physical character sheet may be the authoritative record even when a digital version is available.

CLARIFICATION: The physical and digital versions may legitimately differ.

REQUIREMENT: The player determines the actual game state.

3.4 Preserve player-created work

REQUIREMENT: Preserve existing player-created documents and formatting.

REQUIREMENT: Do not silently migrate a character to another template.

REQUIREMENT: Prefer the player's existing structure when updating notes or supporting documents.

CLARIFICATION: The existence of a built-in template does not authorize replacing a character-specific document.

REQUIREMENT: Custom PDF appendices are available to extend a document when necessary.

3.5 Separate character records from internal data

REQUIREMENT: JSON files and internal machine-readable state must remain in hidden folders.

REQUIREMENT: Character notes and final character sheets must remain separate.

CLARIFICATION: Internal data organization should not clutter the ordinary player-facing workspace.

3.6 User authorization and approval

REQUIREMENT: The player must explicitly authorize changes to character information and documents.

REQUIREMENT: The model must not silently make new character decisions.

REQUIREMENT: Generated final documents must be presented for approval before publication to Google Drive.

CLARIFICATION: A request to update a sheet is not authorization to change the character's level, selected abilities, or template.

---

4. Design Decisions and Rationale

Classification| Decision| Rationale
DECISION| Keep the new-character dialog unchanged.| Existing new-character workflow works well.
DECISION| Retain Word as a selectable document format.| Existing players are likely to have notes in Word.
DECISION| Preserve existing character-specific templates.| Players may have invested substantial effort in their documents.
DECISION| Retain custom PDF appendix generation.| Additional space should not require replacing an entire sheet.
DECISION| Keep drafts in the drafts folder.| Separates working documents from final deliverables.
DECISION| Maintain a single downloaded final character sheet.| Keeps the final player-facing document easy to identify.
DECISION| Keep JSON files in hidden folders.| Prevents internal data from cluttering the user workspace.
DECISION| Keep character notes separate from final sheets.| They serve different purposes.
DECISION| Preserve the original file-versioning architecture.| The user invested substantial effort in it.
DECISION| Make input files immutable.| Protects player-created source material.
DECISION| Add optional supplemental pages without changing new-character dialog.| Improves existing-character maintenance without disrupting creation.
DECISION| Keep Typhon's first page and add the Classic second page.| Provides more space without discarding existing work.
DECISION| Consider a loot appendix.| Equipment and acquired treasure can exceed standard sheet capacity.
DECISION| Remove the chat-mode exemption from file-handling instructions.| Prevents chat mode from bypassing the original architecture.

4.1 Supplemental-page design

The user has identified several possible reusable supplemental pages:

Page| Status
Character abilities| Already exists
Classic second page / backstory| Selected as a useful optional page
Loot appendix| Proposed design
Additional equipment and magic-item details| Possible future expansion

The loot appendix concept includes:

- Lore on one side.
- Magic items along the bottom.
- Loot on the other side.

The exact layout remains open.

4.2 Existing-template expansion

DECISION: Extend existing sheets when appropriate rather than replacing them by default.

Typhon's requested modification is an example:

- Retain page one.
- Add page two from the Classic template.

This is an explicitly player-directed template change.

---

5. Exceptions and Edge Cases

5.1 Handwritten character information

Handwritten information may be authoritative even when it is difficult to read.

REQUIREMENT: Do not disregard handwritten information simply because it is not printed.

REQUIREMENT: If a selection is unreadable or ambiguous, ask the player.

Examples from Typhon:

- Handwritten Staggering Smite in the spell list.
- Love Bites in the side panel.
- A handwritten skill.
- A handwritten ability increase.
- A "+8" annotation beside HP.

5.2 Nonstandard placement

REQUIREMENT: Character information can appear outside its conventional section.

The model must inspect the entire document rather than assuming that:

- Feats only appear in the feats section.
- Spells only appear in a particular printed row.
- Equipment only appears in the standard inventory area.

The user expects the model to classify information appropriately without losing it.

5.3 Unknown and homebrew equipment

REQUIREMENT: Unknown equipment must be preserved.

A missing online reference does not prove that an item does not exist.

DISCOVERY: Psionic Whips may be a magic item from an earlier campaign. The user is contacting the previous DM to establish its origin.

UNRESOLVED: Whether the item has mechanical properties or is simply campaign-specific equipment.

5.4 Third-party material

REQUIREMENT: Support third-party character options.

CLARIFICATION: Do not assume all source material is official or that all publications share identical page references.

DISCOVERY: Love Bites could not be found by the model, despite being discoverable through a simple Google search.

5.5 Existing campaign versus fresh campaign

DISCOVERY: New-character creation worked well in K&C.

DISCOVERY: Existing-character maintenance failed in Typhon's established campaign.

The difference is important because established characters may have:

- Prior campaign history.
- Handwritten modifications.
- Old and new documents.
- Custom templates.
- Homebrew equipment.
- Progression decisions made outside the skill.

5.6 Stale digital records

REQUIREMENT: A stale digital sheet must not be treated as proof that the character itself is behind in progression.

A physical sheet may have been updated during a session while the digital version remained unchanged.

DISCOVERY: Almost six months had passed since the previous session in Typhon's campaign. The digital record did not reflect all physical-sheet changes.

5.7 Ambiguous progression status

REQUIREMENT: A character's actual progression status must be distinguished from the state of its documents.

The model must not assume that a printed level or outdated digital sheet establishes the current level.

5.8 Document format and capacity

REQUIREMENT: When a character outgrows the available space on a sheet, consider supplemental pages.

The model should not automatically discard existing pages or force a complete redesign.

---

6. Requirements Provenance

This section distinguishes requirements originating in the user's established project design from clarifications and discoveries made during the Typhon campaign discussion.

Requirement or decision| Classification| Supporting context| Status
Support 2014 and 2024 5e| REQUIREMENT| Established project description| Retained
Support third-party content| REQUIREMENT| Established project description| Retained
Use Google search as a source of truth| REQUIREMENT| Established project description| Retained
Ask permission before third-party rulebooks| REQUIREMENT| Established project description| Retained
Support multiple character-sheet formats| REQUIREMENT| Established project description| Retained
Support Word documents| DECISION| User explained existing players are more likely to have Word notes| Retained
Preserve existing character-specific templates| REQUIREMENT| Typhon's existing document and formatting investment| Retained
Separate character notes and final sheets| REQUIREMENT| Established directory/document architecture| Retained
Keep JSON in hidden folders| REQUIREMENT| Established file organization| Retained
Use input/output directories| REQUIREMENT| Established project architecture| Retained
Retain versioning| REQUIREMENT| User explicitly stated substantial effort was invested in versioning| Retained
Store drafts in drafts folder| DECISION| User explicitly reaffirmed the original workflow| Retained
Maintain a single downloaded final sheet| DECISION| User explicitly reaffirmed the original workflow| Retained
Make input files immutable| REQUIREMENT| User explicitly requested a hard rule| Retained
Require local backup before processing| REQUIREMENT| User's clarified file-lifecycle policy| Retained
Require approval before Google Drive publication| REQUIREMENT| User's clarified file-lifecycle policy| Retained
Keep new-character dialog unchanged| DECISION| User explicitly requested no change| Retained
Support optional supplemental pages| DECISION| User proposed reusable add-on pages| Retained as design direction
Use Classic second page for backstory| DECISION| User identified it as a good optional page| Retained
Add loot appendix| PROPOSAL| User described a possible layout| Not finalized
Preserve handwritten selections| REQUIREMENT| Typhon testing and explicit corrections| Retained
Distinguish actual progression from document state| CLARIFICATION| User explained the six-month gap and mistaken level-up assumption| Retained
Preserve unknown equipment| REQUIREMENT| User's discussion of Psionic Whips| Retained
Remove chat-mode exemption| DECISION| User had Claude patch out the language| Completed as an instruction change; functionality unverified
Preserve Typhon's first page and add Classic second page| DECISION| Explicit user instruction| Specific approved change
Use separate currency inputs| REQUIREMENT| User identified the expected behavior of currency icons| Retained

6.1 Supporting quotations

The following quotations are direct user statements from the conversation:

Word support

«I made the word one of the selectable document formats because existing players are more likely to have existing notes in word than PDF files.»

Existing formatting

«I actually spent a lot of time on the formatting of that document.»

File versioning

«I spent a lot of time on file versioning in the real skill.»

Input protection

«I do want a hard rule that input files can't be touched.»

Draft and final workflow

«Storing drafts in the drafts folder and then keeping a single downloaded file for the final sheet was reasonable.»

New-character workflow

«I want to keep the dialog for new characters the same.»

Supplemental pages

«Having some templates for add on pages is reasonable.»

Character-state reconciliation

«There will always be changes on the physical sheet that aren't on the digital version. That's not always a bad thing.»

Character progression

«A request to update the character sheet might be misguided after counting number of new feats and spells added since it was printed.»

Typhon template modification

«I asked it to keep the first page and add the second page from the classic template.»

---

7. Unresolved Questions

The following items require further information or explicit decisions.

7.1 Existing-character workflow

- How should the model establish the current character level when multiple documents disagree?
- What information should it request before deciding whether progression is complete?
- What is the precise reconciliation procedure for physical sheets, digital sheets, and supporting notes?
- How should conflicting historical versions be handled when their authority is unclear?

7.2 Template selection

- How should the model identify a character-specific template?
- How should it distinguish a document supplied for formatting from one supplied for character information?
- How should it handle documents where the formatting and content authorities are not explicitly identified?
- Should supplemental pages be selected automatically or suggested to the player for approval?

7.3 Supplemental pages

- What is the final design of the loot appendix?
- Should equipment lore, magic items, and loot remain together?
- Should the Classic backstory page be included in the downloadable template library?
- Are additional supplemental pages needed beyond character abilities and loot?

7.4 Source retrieval

- What fallback search procedure should be used when third-party content cannot be found?
- What constitutes sufficient verification for a homebrew or third-party item?
- How should source provenance be recorded for campaign-specific equipment?

7.5 Character progression

- What exact validation procedure should be used for ability-score changes and feat benefits?
- How should the skill handle selections whose origin is unknown?
- How should the model distinguish permanent changes from temporary or equipment-derived bonuses?

7.6 File management

- What are the exact original versioning and filename-conflict rules?
- How should the model initialize directory structures when operating in a new environment?
- How should local and Google Drive directory structures be synchronized?
- What exact behavior should occur if backup, local processing, or publication fails?

These questions should be resolved using the original project documentation where applicable, not by inventing replacement rules.

---

8. Excluded or Unverified Information

8.1 AI-generated recommendations not approved as requirements

The following suggestions were made during the conversation but were not explicitly approved as mandatory product requirements:

- Generating an inventory of every handwritten addition before asking progression questions.
- Producing a formal reconciliation report.
- Displaying the selected template before document generation.
- Automatically selecting supplemental pages based on document capacity.
- Creating separate equipment and magic-item appendices.
- Implementing a particular detailed progression-validation algorithm.
- Using a specific new document-generation pipeline.
- Requiring a specific user-interface presentation for unresolved information.

These may be useful proposals, but they should not be treated as original requirements.

8.2 Implementation assumptions

The following cannot be established from the conversation:

- Whether the original versioning system works correctly after removal of the chat-mode exemption.
- Whether directory initialization works in a fresh installation.
- Whether the skill correctly preserves Word styles, tables, and formatting.
- Whether Google Drive synchronization reproduces the full local structure.
- Whether the model can reliably detect all handwritten annotations.
- Whether the skill correctly calculates every progression option.
- Whether supplemental pages can be selected and assembled reliably.

8.3 Testing discoveries, not approved redesigns

The following are observed problems rather than authorization to redesign the underlying product:

- Handwritten Staggering Smite was lost.
- Love Bites was not located by the model.
- A handwritten skill was overlooked.
- The model applied an ability-score choice that did not reflect the user's intended decision.
- The model used neither the skill's Word template nor Typhon's existing template.
- Currency icons were not given separate input fields.
- The chat-mode instructions bypassed the input/output directory workflow.
- The digital character record diverged from the physical character record.

These discoveries should inform testing and debugging without silently changing the original requirements.

8.4 Potentially outdated information

- The development branch was being tested during the Typhon experience.
- The chat-mode exemption was subsequently removed by Claude.
- The user has not yet completed a full review of the development changes.
- The next application version has not yet been validated in a fresh context.
- Typhon's digital character sheet remains in need of side-by-side reconciliation against the physical sheet.
- Psionic Whips remains an unresolved historical equipment entry.
- The loot appendix remains a proposed design rather than a finalized template.

---

9. Important Requirements to Preserve During Future Compression

The following requirements are especially important and must survive any later reduction of this document:

1. Preserve original requirements. Bugs and implementation discoveries do not authorize redesigning the original product.

2. Support both 2014 and 2024 D&D 5e, including third-party material.

3. Keep new-character creation unchanged. The existing new-character dialog is a working capability.

4. Support existing characters and their documents. Existing-character maintenance is a separate workflow from new-character creation.

5. Preserve player-created work. Existing sheets, Word notes, formatting, and character-specific templates must not be silently replaced.

6. Preserve existing character decisions. Handwritten selections and campaign-specific information must not be discarded or regenerated.

7. Distinguish character state from document state. An outdated digital sheet does not establish that the character needs to level up.

8. Treat input files as immutable. Back up before processing, never modify source files, and stop if a safe backup cannot be made.

9. Retain the original file architecture. Hidden JSON directories, separate character notes, input/output directories, drafts, versioning, and final approval are intentional design requirements.

10. Apply file protections in every operating mode. Chat mode must not bypass the original file-management workflow.

11. Keep drafts separate from final deliverables. Store drafts in the drafts directory and maintain a single downloaded final character sheet.

12. Require player approval before Google Drive publication. Never publish an unapproved output or overwrite original source material.

13. Use supplemental pages to extend existing sheets. Keep the new-character dialog unchanged; preserve existing pages and add optional pages when needed.

14. Unknown content must be preserved, not discarded. Inability to identify an item or find a source is not evidence that it does not exist.

15. Do not silently make character decisions. Ask when existing selections or their origins are ambiguous.

---

End of initial requirements extraction. This document records the requirements and decisions supported by the supplied conversation history. It does not certify the current implementation or authorize unapproved changes to the original project.
