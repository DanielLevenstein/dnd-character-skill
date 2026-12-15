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
