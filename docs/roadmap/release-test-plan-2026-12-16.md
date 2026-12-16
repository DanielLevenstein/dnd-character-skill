# Christmas release test plan (Dec 16, 2026)

Transcribed from Daniel's screenshot `release-test-plan-2026-12-16.jpg`. The coverage column was checked against `experiment/character-consistency-v4` (92edba3) and `docs/analysis/candidate-2026-12-15.md`.

| Test area | What needs validation | Covered now | Still open |
|-----------|----------------------|-------------|------------|
| New characters | Creation, stats, abilities, equipment, spells | `test_workflows.py` (Rowan, blank-template creation); 8 fixture exports in `e2e_fixture_v1.py` | Live creation conversation |
| Existing characters | Loading, editing, leveling, preserving existing data | `test_reconciliation.py` (Gaston replay, confirm level and HP before applying once) | Live update with conflicting sources |
| Physical character sheets | Handwritten updates and manually changed values | Simulated sheet, transcribed changes | Recognition from a real marked photo |
| Templates | Classic, Modern, Extended, Fancy, Dynamic | All blank pages render; fixture exports | Extended is low priority: keep it, not a blocker (Daniel) |
| Third-party sheets | Recognition, preservation, correct output | `test_editable_trackers.py` synthetic custom sheet (needs a reviewed field map) | Turn uploaded PDF and Word sheets into templates on first sight; default to Modern, not Classic, when the upload can't become a template (Daniel) |
| File management | Input/output separation, backups, no overwrites | `test_file_safety.py` (uploads, drafts, approval, rejection, direct edits, failed upload) | Live check in hosted chat and a fresh folder |
| Rules versions | 2014 and 2024 compatibility | Edition checks in grant review | A 2014 fixture through the regression |
| Output | PDF and Word generation, formatting, completeness | PDF field checks; Word style preservation over two revisions | Word pagination checked visually |
| Context management | Multiple editing rounds without losing information | Draft A/B/C approval and rejection rounds | Content carried over three update rounds |

Testing strategy (screenshot cut off): three levels. Level 1 appears to be unit tests (transformations, file operations, validation) and level 2 integration tests ("Template selection, ..."). Level 3 isn't visible.
