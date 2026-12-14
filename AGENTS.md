## Commit permission and release checks

- Never create a commit without explicit user permission for that specific commit and its scope. This covers code, documentation, analysis, generated files, amendments and merge commits. A request to edit, test, build or analyze does not authorize a commit. Prior permission does not carry forward to later work.
- Leave changes unstaged unless the user authorizes staging or committing them. Preserve existing staged work. Review the index before committing and exclude unrelated files, even if already staged. If the scope is unclear, ask before committing.
- Before every authorized commit, including documentation-only commits, run all project release scripts against the final changes. From the `dnd-character-skill` repository root, run `python3 release_skill.py` using the project environment. This also runs the blank-sheet generator. Rerun after any subsequent source changes.
- Stop before committing if a release script fails or cannot run. Verify the generated ZIP contains the current skill and scripts, check all seven blank downloads, and review the release diff. Include generated changes only when authorized. Report any excluded release changes or verification failures.
- Review the final staged diff against the permission granted. Never push without explicit permission.

# Project Description
- Project Specifications are in `docs/specs`
- Project Design Documents are under `docs/design`
- Known project bugs are in `docs/bugs`
- Application screenshots are split between `docs/screenshots` and `tests/screenshots`
- A new source root should be created for the new project code.

##  Change log
The changelog has been moved to the bottom of CHANGELOG.md
Create a changelog for CHANGELOG.md summarizing previous work. 

## Task Management
- When a task is finished, add a Completed section to the TODO.md file. 
- When finishing a section, check TODO.md for the next task.

## Consistency Skill
- Use `$use-language-models-for-worldbuilding` for lore consistency checks before saving generated or rewritten character, place, session note, or knowledge graph summary content.
- Use `$create-dnd-character-sheets` for validation of character sheet app
- Use the skills under `docs/skills` to guide internal language model behavior. 