# CLaude Instructions

To implement proper separation of concerns, Claude is only authorized to update project docs and test files and is not allowed to update the skill itself. 

Skill issues should be reported in the bugs folder with reproduction scenarios. 
Proposed Skill refactoring should go into the design folder as human-readable modular instructions.

Ask the user before triggering long-running scripts and set a timer to update them every 30 seconds while the script is running. 


## Skill Distribution

Install a latest version of the skill from dist folder before manual testing located under dist folder.

# Project Design
- Project Specifications are in `docs/specs`
- Project Design Documents are under `docs/design`
- Known project bugs are in `docs/bugs`
- Application screenshots are split between `docs/screenshots` and `tests/screenshots`
- A new source root should be created for the new project code.

## Design Safeguards
- Never modify files in the spec files and design files at the same time. 
- Create design docs prior to large code refactoring and send them to the human to review before making changes. 

##  Change log
Create a changelog for CHANGELOG.md summarizing previous work. 
Include the current branch you are working on in that file. 

The root level CHANGELOG.md is in chronological order while the project level one is in reverse chronological order.

## Task Management
- When a task is finished, add a Completed section to the TODO.md file. 
- When finishing a section, check TODO.md for the next task.

## Consistency Skill
- Use `$create-dnd-character-sheets` for validation of character sheet app
- Use the skills under `docs/skills` to guide internal language model behavior. 