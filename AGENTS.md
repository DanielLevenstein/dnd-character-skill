# Project Design
- Project Specifications are in `docs/specs`
- Project Design Documents are under `docs/design`
- Known project bugs are in `docs/bugs`
- Application screenshots are split between `docs/screenshots` and `tests/screenshots`
- A new source root should be created for the new project code.

## Design Safeguards
- Never modify files in the spec files and code files at the same time. 
- Create design docs prior to large code refactoring and send them to the human to review before making changes. 

## Skill Distribution

Run release_skill.py after any skill or template modifications 

## Commit permission and release checks

- Releases flow only from the working source tree to `dist/`. Treat `dist/` as historical release output. You may inspect and compare releases for verification. Never copy, restore, or merge anything from `dist/` into working code, templates, or assets, or use it as a build input. Recover missing sources from source history or a source backup.
- Never create a commit without explicit user permission for that specific commit and its scope. This covers code, documentation, analysis, generated files, amendments, and merge commits. A request to edit, test, build, or analyze does not authorize a commit. Prior permission does not carry forward to later work.
- Leave changes unstaged unless the user authorizes staging or committing them. Preserve existing staged work. Review the index before committing and exclude unrelated files, even if already staged. If the scope is unclear, ask before committing.
- Before every commit, inspect the current repository for test runners, release scripts, CI workflows, and tracked distribution files. Run `git ls-files | grep -Ei 'test|release|build|package|dist/|[.]github/workflows/'` and `git grep -nEi 'release_skill|run_.*tests|dist/' -- '*.md' '*.sh' '*.py' '*.yml' '*.yaml'`. Check `git status --short` for new files too. Read the relevant scripts to identify their inputs, outputs, and required checks. Repeat this discovery in fresh sessions.
- In `dnd-character-skill`, run `bash run_unit_tests.sh` and review `run_e2e_tests.sh` for applicable end-to-end checks. Record what ran and what remains unverified. Passing source tests alone cannot establish what players download.
- Before every authorized commit, including documentation-only commits, run all project release scripts against the final changes. From the `dnd-character-skill` repository root, run `python3 release_skill.py` using the project environment. This also runs the blank-sheet generator. Rerun after any subsequent source changes.
- Stop before committing if a release script fails or cannot run. Verify the generated ZIP contains the current skill and scripts, check all seven blank downloads, and review the release diff. Include generated changes only when authorized. Report any excluded release changes or verification failures.
- Inspect `dist/create-dnd-character-sheets.zip` against the source files selected by `package_skill()` in `release_skill.py`. Compare archive contents with the source bytes and check that the six PDFs and one DOCX in `dist/templates/` open correctly. Review both `git diff -- dist/` and `git diff --cached -- dist/`. Confirm the proposed commit contains the verified distribution whenever packaged inputs change. If generated changes fall outside the approved scope, flag the mismatch before committing.
- Review the final staged diff against the permission granted. Never push without explicit permission.

#  Change log
The changelog has been moved to the bottom of CHANGELOG.md
Create a changelog for CHANGELOG.md summarizing previous work. 

## Task Management
- When a task is finished, add a Completed section to the TODO.md file. 
- When finishing a section, check TODO.md for the next task.
