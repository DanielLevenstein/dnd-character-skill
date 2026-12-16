# Candidate verification, 15 December 2026

**Release remains on hold.** This record covers the local working tree and rebuilt ZIP only. The earlier incident report describes the previous archive.

## Reproduce the checks

Run from the skill repository. The workspace virtual environment’s activation script points to an old directory. Select the interpreter directly.

```sh
export PATH="$PWD/../.venv/bin:$PATH"
bash run_unit_tests.sh
python3 tests/e2e_fixture_v1.py
python3 tests/e2e_fixture_questions.py
python3 release_skill.py
python3 verify_candidate.py
git diff -- dist/
git diff --cached -- dist/
```

The verified build used macOS 26.5.2 arm64, Python 3.11.9 and PyMuPDF 1.26.6. The installed PyMuPDF version is below the repository’s declared minimum. This run does not establish a clean dependency installation. The preliminary system-Python build was superseded.

ZIP SHA-256 `2d545deb23a620999ba2e8670cba12529c07951b194145727bd64aff6e0a8790`

The [verifier](../../verify_candidate.py) compared the 51 member names and uncompressed bytes against a fresh archive from `package_skill()`, including instructions, safety and tracker helpers, references, templates, examples and license. It extracted the ZIP into a temporary project outside the checkout and copied only the test harness and fixtures alongside it. All 65 tests passed both from source and from the installation. The six offline question fixtures passed. All seven blank files regenerated unchanged against Git. Only the ZIP differs under `dist/`. The index is empty.

| Blank layout | Classic pages | Modern pages |
| --- | ---: | ---: |
| Default | 3 | 2 |
| Fancy | 7 | 6 |
| Dynamic | 9 | 8 |

Every PDF page rendered with widgets and nonuniform artwork. The DOCX matched the v1 template byte for byte, passed ZIP and XML checks and opened with macOS textutil. LibreOffice headless conversion exited 1 even with a fresh profile. Visual Word pagination and layout remain open.

## P0 evidence and limits

- [File tests](../../tests/test_file_safety.py) exercised first acceptance, rejection, resumption, higher numbering, direct edits, archival of those edits, refusal of a stale candidate, renewed approval and callback failure. A remained accepted while B was rejected and C was pending. The direct edit required a fourth revision. The test simulated consent and upload failure. A token identifies the file shown for review. The conversation must still establish player consent.
- The writer review covered calculation, notes and companions, blank generation, field reports, questions, API caching, base sheets, appendix layout, spell appearance, normalization, Word edits and custom trackers. Release staging now uses its own temporary draft tree. The calculator requires a fresh destination. Existing-file checks support read-only comparison or exclusive creation. Tests covered root files, traversal, redirects, backups, collisions and failed upload verification. Originals stayed separate from generated files. No linked cloud document was modified or tested.
- [Gaston replay](../../tests/test_reconciliation.py) used the simulation and 20 manually transcribed changes. The top margin and HP mark suggest level 8 and 67 maximum HP. Preview withheld the new record until simulated confirmation. Current HP stayed 47, remaining Hit Dice and slots stayed 2 each, and currency was 136 GP, 8 SP and 2 CP. Replaying the same changes failed on the old values. Existing skill and Wisdom values were test sentinels. The actual sheet does not supply those values.
- The replay retained Staggering Smite and Love Bites, logged removal of Blight and Fire resistance, kept equipment verbatim and preserved the bottom reminder. Confirm the rubbed-out Hunger of Hadar correction, the meaning of “15 ft”, “Fire breathing” and “1 Greater health”, and the origin and placement of “Psyonic whips”. The spelling and location in the supplied simulation take precedence over older summaries. The test uses manually assigned authorities and a synthetic prior record. It does not prove OCR, live source selection or player confirmation.
- API calls for Love Bites and Staggering Smite failed at DNS resolution. [Discovery for Love Bites](https://www.mace-compendium.com/feats/love-bites/) supplied a lead only. Keep the recorded selection. Permission, original text, applicable mechanics and any proposed Wisdom change remain unresolved. No third-party rulebook was adopted.
- New and revised notes, JSON citations and a rendered Extended appendix were checked for attribution and removal of page locators. A separate pass rendered all eight fixtures with the extracted skill and checked projected values and PDF widgets. No matching print locators remained. Imported originals and historical fixture files were left intact. Split Word citations still require review.

## P1 evidence and limits

[Workflow tests](../../tests/test_workflows.py) changed two separate runs across two revisions of the bundled v2 Word file, reopened the documents and compared styles, paragraph and run properties, tables, section settings and unchanged archive parts. Textutil read the edited name. The six-page Tamsin example retained its custom fields after editing maximum and temporary HP and five denominations independently. All pages rendered. Neither document came from a new player upload.

Grant checks cover permission, evidence, edition, duplicate identities, active conditions, included totals and unresolved stacking. The helper filters reviewed inputs. It cannot verify the supplied evidence or decide campaign rulings. No new stacking default was added.

The separate creation test used a blank template and fixture selections for Rowan. It checked calculation, paired notes, a visible editable name and absence of an accepted copy. The eight v1 exports passed field and rendering checks. Tests also covered spell states, clipping and continuation. All eight logs explicitly skipped Ollama. These checks do not independently authenticate the complete rule text or exercise conversational choices.

## Release blockers

Before P1, the remaining P0 live checks were raised with the owner and kept open. Run the same installed candidate in hosted chat and a fresh live local session, including attachment collisions, failed backups, conflicting records, rejection and intervening edits. Use an actual marked photo for recognition. Verify consent and failure handling with an authorized publication destination. Run live creation, source lookup, grant review and dialogue checks. Confirm Word layout in a rendering application. The combined runner exited 2 at the Ollama preflight and the CLI reported that loopback access was denied. No remote publication, staging, commit or push occurred.
