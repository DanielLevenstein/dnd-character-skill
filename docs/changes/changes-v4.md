# Character consistency v4 branch changes

15 December 2026 · `experiment/character-consistency-v4` starts from `feature/character-consistency` at `0610d9e` and builds on [v3](changes-v3.md).

**Release remains on hold.** V4 changes how the skill resumes a character after a player rejects a draft or edits an approved file. It also adds checks for handwritten updates, document formatting and the sources behind calculated bonuses.

## Resuming and approving drafts

In v3, the highest draft number determined where work continued. In v4, it determines the next available number. The [versioning workflow](../../.agents/skills/create-dnd-character-sheets/references/file-management.md#versioning-workflow) resumes the accepted snapshot and its matching notes companion. If the accepted copy is missing, the newest unrejected draft can serve as a working copy. It still needs approval.

[File safety](../../.agents/skills/create-dnd-character-sheets/scripts/file_safety.py) now records rejections and checks the reviewed draft, destination name and prior accepted file before replacement. The player must still approve the specific file. The review token lets the skill detect changes between review and acceptance.

### Replay a rejected draft and a direct edit

1. Approve draft A as `Bo - Campaign.md`. Propose a change in B, reject it and reopen the character without naming a draft.
2. Request an unrelated correction. C should receive the next number, contain the correction and exclude B’s rejected change. The accepted file should still match A.
3. Edit the accepted file directly after reviewing C. Attempting to accept C should stop and preserve the player’s edit in `input/uploads/`.
4. Agree on which changes to keep, merge them into D and obtain fresh approval. Confirm that C’s approval cannot be reused and that an unrelated file with the same name is protected.
5. Simulate a failed upload. The skill should report the failure and leave the approved local copy intact.

The [file safety tests](../../tests/test_file_safety.py) replay these steps locally. Live publication still requires permission for the destination and the exact version.

## Protecting originals and draft history

Writers now check that generated files and caches stay under `output/draft/`. The calculator requires a fresh `--output` destination even for an unnumbered companion. Test exports, questions and logs moved to `output/draft/test/`. The release build uses a temporary draft tree before copying the seven blank downloads into `dist/templates/`.

## Handwritten updates and citations

The [reconciliation helper](../../.agents/skills/create-dnd-character-sheets/scripts/reconcile.py) records which sources govern character facts, formatting and version history. It previews each change with its location, old and proposed values, source and destination. Unclear entries carry a question into review.

The [Gaston replay](../../tests/test_reconciliation.py) covers 20 transcribed entries. After simulated confirmation, Gaston reached level 8 with 67 maximum HP and 47 current HP. He retained two Hit Dice and two spell slots. The replay kept Staggering Smite and Love Bites, removed the two crossed-out entries and left the Wisdom choice open. It preserved “Psyonic whips” for clarification. Applying the same update again failed the old-value check. Photo recognition remains untested.

Generated citations retain source names and editions while dropping print page numbers and ranges. Tests cover new and revised notes, JSON companions and a rendered appendix. Citations split across Word runs still need manual review.

## Existing documents, rules and creation

- **Word and PDF edits.** The [workflow tests](../../tests/test_workflows.py) reopened two revisions of the bundled Word template and compared formatting. On Tamsin’s six-page PDF, maximum HP, temporary HP and all five coin fields could be edited independently while other fields retained their values.
- **Bonus review.** The [grant review helper](../../.agents/skills/create-dnd-character-sheets/scripts/grants.py) checks edition, permission, evidence and whether a bonus is active or already included. Unresolved combinations require a rule or DM ruling. V4 adds no default stacking rule.
- **Fresh creation.** A separate test used the blank template and fixture selections to create Rowan. It checked the visible, editable name and confirmed the first export stayed a draft. Live character creation remains open.

## Verification and release hold

The [candidate report](../analysis/candidate-2026-12-15.md) records the checksum, environment and commands. All 65 tests passed both from source and from the ZIP installed outside the checkout. All eight fixture exports and six question fixtures passed offline. Every export skipped Ollama.

The [candidate verifier](../../verify_candidate.py) matched all 51 ZIP members to the build inputs, including the file safety and editable tracker helpers missing from the earlier ZIP. All 35 blank PDF pages rendered, and the Word download opened. All seven blank downloads matched their tracked versions.

The [roadmap](../../ROADMAP.md) keeps hosted and live local checks open, including conflicting sources, photo recognition, publication, rule verification and creation dialogue. Word pagination and player-supplied layouts still need visual review. The project environment also used a PyMuPDF version below the declared minimum.
