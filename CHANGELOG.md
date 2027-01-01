# v0.3.2 (unreleased)
- 2027-01-01 — `fix/readme-screenshot-links` — Moved the four README screenshots back to `docs/screenshots/` so the previews load again. `d6b074c` had moved them to `docs/changes/screenshots/` without updating the links.
- 2027-01-01 — `fix/template-menu` — v0.3.2.2 (internal number): The template menu now shows every layout. It said to show five of the seven, and the skill left out Christmas and New Year. The instruction now names them. Added a test that each New Year sheet stays in the menu.
- 2026-12-31 — `fix/word-duration-column` — v0.3.2.1 (internal number): Widened the Duration column in Character Abilities v3 and both Word downloads so "Instantaneous" no longer breaks across two lines. The space comes from the Notes column.
- 2026-12-31 — `patch/v0.3.2` — Added tests for the four changed Word templates: headings and columns, values in the right columns, two prepared spell levels, Duration width in Notes v4, and that each player download is the intended, complete file.
- 2026-12-31 — `patch/v0.3.2` — Updated the tests for the new files: expected downloads, PDF font profiles for the New Year sheets, and the Word fill test for the new Notes and Abilities layouts.
- 2026-12-31 — `patch/v0.3.2` — The skill now fills Character Notes v4 and Character Abilities v3. Notes v4 adds Range and Granted By columns, a separate cantrip table and a heading for each prepared spell level. The blank Word downloads are now separate files.
- 2026-12-31 — `patch/v0.3.2` — Added three New Year sheets: Midnight Chimes, New Year Festivals and New Year New Life.

# v0.3.1 (unreleased)
- 2026-12-22 — `patch/v0.3.1` — `f637f47` Spell descriptions and other editable sections now have room for macOS font rounding. 
- 2026-12-22 — `patch/v0.3.1` — Updated test fixtures to match agent instruction change in `1e13882`
- 2026-12-22 — `patch/v0.3.1` — `7990cc7` Restore the Christmas `output/character_notes/` and `output/character_sheets/` folders and their `drafts/` subfolders. Preserve numbering from the interim shared draft layout.
- 2026-12-22 — `patch/v0.3.1` — Added safeguards to AGENTS.md file to prevent changes to human written requirements. 
- 2026-12-22 — `patch/v0.3.1` — Added separate requirement folder for human readable requirements. 
- 2026-12-22 — `patch/v0.3.1` — Added ROADMAP for v0.3.1 Christmas patch
- 2026-12-22 — `patch/v0.3.1` — Moved the extracted requirements document to `specs/archive` folder
- 2026-12-22 — `patch/v0.3.1` — Template generation instructions have been condensed.
- 2026-12-22 — `patch/v0.3.1` — All instances in the skill where the words (NOT PREPARED) or (CONTINUED) were used in section headings have been removed.
- 2026-12-22 — `patch/v0.3.1` — Added a bug report for Spell Formatting Issues
- 2026-12-21 — `patch/v0.3.1` — Preserve spell names when descriptions are unavailable. Warn about missing text, stop exports on conflicting spell lists and prevent spell names from overlapping editable descriptions.
- 2026-12-21 — `patch/v0.3.1` — Fit multiple tool names in the single-line Modern field without changing the notes or the 6 pt minimum.

# develop

- 2026-12-18 — `develop` — Added Rambling Ranger to verify multiline field limits and complete journal text across two appendix pages. Restored Complex Captions data, adapted Word exports to the revised appendix headings and separated fixture warnings from passes and failures.
- 2026-12-18 — `develop` — Set an 8 pt recommended minimum and 6 pt absolute floor for populated text. Added guidance for individual table cells, linked overflow notes and the Complex Captions Word and Modern PDF release checks. Preserved the wider Character Notes spell column.
- 2026-12-18 — `develop` — Added separate Word and PDF template font checks and saved export comparisons. Release now checks both formats before replacing downloads. Preserved Word table font settings during population, retained 8 pt Notes spell rows, and matched Weapons spacing to Armor. Confirmed both font suites block deliberately altered releases. PDF auto-fit below 6 pt is reported separately. Live model exports remain unverified.
- 2026-12-18 — `develop` — Added standalone Character Notes v3 and Character Abilities v2 downloads and checks that both match the templates bundled with the skill.
- 2026-12-18 — `develop` — Switched new Character Abilities documents to Appendix Template Extended v2. Treat sample wording as formatting guidance, retain spell column labels and keep Equipment details below the heading. Verified nine spell tables for Word Warrior and seven for Unprepared Practitioner. Visual pagination remains unchecked.
- 2026-12-18 — `develop` — Removed Heading 5 from Equipment in Character Notes v3 so it matches Pack. Added regression checks in both Word fixtures.
- 2026-12-18 — `develop` — Renamed the Word fixture without unprepared spells to Unprepared Practitioner. Verified its name in both document filenames, headings and backstory.
- 2026-12-18 — `develop` — Renamed the Python runner to `fixture_population.py`. Both Word Warrior cases now export Notes and Abilities alongside the nine PDF fixtures in `output/test/character_sheets/v1/`.
- 2026-12-18 — `develop` — Included both Word Warrior checks in fixture population and isolated release tests. Added numbered Word exports and updated the README for both renamed shell scripts.
- 2026-12-18 — `develop` — Added Word Warrior to test Character Notes v3 and Character Abilities using the renamed Extended v1 appendix. Covered unprepared rituals and omission of an unused Word spell table. Updated appendix references. All 66 unit tests passed. Visual pagination remains unchecked.
- 2026-12-17 — Merged character consistency v6 into `develop` at 9a6d6fd. Preserved all develop templates and rebuilt the skill ZIP.
- 2026-12-17 — Fast-forwarded `experiment/character-consistency-v6` to `develop` at 9a6d6fd.
- 2026-12-17 — `develop` — Added isolated offline release validation and a separate local model probe. Verified 47 ZIP entries, seven generated downloads, 43 tests, eight exports and six question fixtures.
- 2026-12-17 — `develop` — Added run_local_chat.sh and a scored Saint Nicolas transcript with a held-out answer key. Both template suites now block publication on failure. Verified 47 unit tests, eight PDF exports and six question fixtures. Qwen recovered both context markers but omitted the default edition in the ranger probe. Release remains on hold.
- 2026-12-17 — `develop` — Local Qwen 2.5 7B failed Saint Nicolas after 7m 28s on CPU. It returned zero of ten unspent Focus Points and omitted the requested follow-up question. The other 12 fields matched.
- 2026-12-17 — Separated model-free unit tests, temporary release verification and live Ollama tests. Added four-turn creation checks for corrections, deferred decisions and withdrawn choices. All 52 tests passed against source and the extracted candidate. The offline run verified 47 ZIP entries, seven downloads, eight PDF exports and six question fixtures. The sandbox blocked local Ollama access. Live results and release approval remain open.
- 2026-12-17 — Separated PDF population and question generation on `develop`. Added an optional backstory summary check with PDF readback. All 54 unit tests, eight PDF fixtures and six preset field reviews passed. Live Ollama checks remain blocked in this sandbox.
- 2026-12-17 — `develop` — Added Saint Nicolas as the ninth PDF population fixture using a test-only Christmas adapter. Added separate PDF and Ollama performance runs with JSON baselines and optional regression limits. Verified 58 unit tests, nine PDF exports and six preset field reviews. Median PDF times over three runs were 0.623 s for Saint Nicolas, 2.345 s for Fighting Fred, 3.035 s for Barbra and 6.730 s for Wired Wizard. Live timing remains blocked by local Ollama access.
- 2026-12-17 — `develop` — Migrated the eight local character-update benchmarks and four optional Codex cases to the performance runner. Compared all local medians against the former runner. Fixed the weapon follow-up false negative and added checks for explicitly listed standard arrays. Verified 64 unit tests, nine PDF fixtures and six preset question reviews. Live Codex runs remain unverified.