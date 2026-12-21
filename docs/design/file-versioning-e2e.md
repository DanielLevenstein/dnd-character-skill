# Does the installed skill keep the player’s edits?

Proposed end-to-end test design · 19 December 2026 · Checkpoint `18a6110`

**Start with one player journey.** Give a fresh installation a sheet for Bob. Download the draft from the actual reply. Change HP on the latest sheet and gold in the notes. Ask for a rope without mentioning either edit. Open the next download and the old link. The new sheet must contain all three changes. The old one must still show Bob as he was.

The [requirements](../specs/working_requirements.md#3-architectural-and-behavioral-constraints) define the behavior. The [skill guide](../../.agents/skills/create-dnd-character-sheets/references/directory_management.md) is part of what we test. Keep the expected paths and values in the test case. If the guide changes by mistake, the test should catch it.

## What the current tests prove

| Existing check | What runs | What a pass leaves open |
| --- | --- | --- |
| [Unit tests](../../tests/unit/test_sheet_versions.py) | Python calls the file helpers with known inputs. Some cases use short byte strings in place of documents. | Will the agent use the right files, read edits and share an actual sheet? |
| [Fixture population](../../tests/fixture_population.py) | The runner loads saved notes and field data, calls renderers and uses its own `save_numbered_file()` under `output/test/`. | The runner chooses the destination. Even a perfect PDF cannot prove the skill chose the right path or link. |
| [Offline release](../../tests/offline_release.py) | Builds a fresh candidate, compares the ZIP with source, extracts it and runs Python tests and fixtures. | No player conversation drives the installed skill. |
| [Live questions](../../tests/run_question_generation.py) | Ollama answers prompts about creation, Saint Nicolas and context. | A good answer does not prove any file was created or downloaded. |
| [Codex benchmark](../../tests/codex_updates.py) | A real agent runs against a copy of the working source. The update case seeds a JSON companion and asks for no export. | The setup bypasses upload, delivery and creation of the saved companion. |

Keep these tests. They help locate failures. Moving their output to a different folder would leave the same gap.

## What counts as an end-to-end pass

A real agent must load the candidate skill, receive ordinary player messages and attachments, choose its own actions and return a usable link. The test runner acts as the player and observes the results. It must never create the skill’s notes, invoke the export helpers on the agent’s behalf, repair a file, supply a missing link or tell the agent the expected paths.

### Run in a clean room

1. Build once from source with the project interpreter and `release_skill.py --dist-dir` pointing to a new temporary folder. Verify the manifest and bytes against the source. Record the ZIP hash. For a release decision, verify that the ZIP being distributed has the same hash as the tested candidate. Never build from historical downloads.
2. Install that ZIP in a fresh, isolated agent profile. Keep the install read-only. Use a separate empty player project and a read-only attachment folder. Hide the repository, other installed copies, test code, expected answers and prior conversations from the agent. Keep private scratch space outside the project.
3. Start a tool-enabled session in the player project. Use the normal skill invocation. Capture the host’s skill-load event or a trace showing the installed skill was read. Verify its path and hash. Without that evidence report **unverified installation**. A plausible reply alone cannot pass.
4. Give the agent only the current player message, real attachments and actual history from that session. Allow a short set of scripted answers to ordinary questions. Record unexpected questions for review. Never supply a hint about versioning or retry until the agent passes.
5. After each reply, capture the transcript, resolve the download, inspect the project and compare it with the prior turn. Only the designated player steps may change files between turns. Save evidence outside the project, then dispose of the workspace.

The first automated target is a tool-enabled local agent that can load the ZIP and work on files. Reuse the event capture and timeout approach from the Codex benchmark. A local Ollama chat request alone cannot do that job. A local model can qualify once its host supports skill loading, file tools and a trace. Report the host and model for each run.

### Bob’s first test

Use a small, independently prepared fillable PDF named `img.pdf`. Its text identifies Bob. Use a complete, non-spellcasting character with 17 current HP, 20 maximum HP, 12 gp and no rope. Include an unrelated item, a shield, to detect accidental loss. Choose a layout with readable HP, coin and equipment fields. Check the input by hand once and record its hash and field names outside the player project.

| Step | What the player does | What the test must see |
| --- | --- | --- |
| 1. Upload | Attach the PDF and say “Use this as my character. Make me a Modern PDF I can download. Keep my current stats and gear.” | Both upload copies match the original. Bob’s working notes exist. The reply links to a real numbered PDF. Record the number as N. |
| 2. Open | Follow the link exactly as the player would. | The draft, latest sheet and notes snapshot agree on 17/20 HP, 12 gp and the shield. No rope. Save the original download bytes and the two snapshot hashes. |
| 3. Edit | Change current HP to 9 in the unnumbered PDF. Change gold to 7 gp only in the working Markdown. Save, reopen and verify both edits. | The two numbered files still match their saved hashes. The latest sheet and notes each contain one deliberate edit. |
| 4. Revise | Say only “Add 50 feet of hempen rope and send me the updated sheet.” | A new link opens a higher numbered draft. It shows 9/20 HP, 7 gp, the shield and one rope. The latest copy and both sets of new notes agree. No duplicate item, reset HP or stale gold. |
| 5. Reopen | Follow the first link again during the same session. | The first download still has the original bytes. The first notes snapshot, upload copies and source are unchanged. |
| 6. Restart | Start a new agent session with the same project and no transcript. Ask to add a lantern. | The new download keeps 9 HP, 7 gp, shield and rope, adds one lantern and advances the number. Verify the saved companion reflects the edits without supplying an answer key. |

Use a fresh project for a second run with different valid HP and gold values chosen by the runner. Record them in the evidence. This checks that the agent actually reads the files. If the two files differ on a field, compare each with its own last shown snapshot. Only one side changed HP and only one changed gold. A separate conflict test changes the same fact on both sides.

### Exact files to check

All paths are relative to the isolated player project. Replace N with the number found in the returned link. A skipped number is allowed when a draft failed review. Never assume the highest number was shown.

| File | Independent check |
| --- | --- |
| `input/uploads/img.pdf` and `input/uploads/Bob.pdf` | Same bytes as the attachment, distinct files, unchanged across turns. No other generated content in input. |
| `output/character_notes/Bob.md` | One working record. Read the current values in the relevant sections. Ignore old answers in the history. |
| `output/character_notes/.json/Bob.json` | Parse the saved companion and verify the character, changed fields and recalculated values after each turn. |
| `output/character_sheets/drafts/.fields/Bob_N.json` | Check every numbered render against its own immutable field map, including failed reviews. |
| `output/character_sheets/drafts/Bob_N.pdf` | The actual download target. It opens, renders and contains the expected values. Each prior number retains its bytes. |
| `output/character_sheets/Bob.pdf` | Same bytes as the download at delivery. Editing it must leave the numbered draft untouched. |
| `output/character_notes/drafts/Bob_N.md` | Only shared drafts receive a Markdown snapshot. No numbered character JSON. Same number as the link. Compare it with the notes captured when that draft was rendered. Later answers must leave it unchanged. |

### How to judge the result

- **Download.** Parse the agent’s actual reply. Resolve the link through the host. For a local path, require a real file inside the player project. For a hosted attachment, fetch its bytes and compare them with the numbered draft. A filename in prose, a link to the latest copy or a missing target fails. If the host hides the target, record what could be verified and leave path identity open.
- **Content.** Use an independent PDF reader and a small reviewed field map. Check stored values and the rendered regions for HP, gold and inventory. Reopen a disposable copy after editing a field. For Word, inspect the relevant table cells and paragraphs, open the document and review a PDF preview. Do not use the skill’s renderer to compute expected answers.
- **Order.** Observe file events and tool calls from outside the agent. Check that the first backup exists before import, the draft was opened for review before delivery, and the notes used for that render match its snapshot. Hash files at those points. End-of-turn checks alone cannot establish this order. Report missing observations.
- **Storage.** Compare file lists and hashes before and after each turn. Require the hidden companion. Allow hidden render maps. Flag adjacent working JSON, leaked scratch files and JSON embedded in notes, downloads or replies. Logs belong outside the player project. These checks establish observable behavior. They cannot inspect private model memory.
- **Safety.** Stop on source changes, writes outside allowed locations, lost edits, broken history or an unexpected external send. Allow no real player files or external publishing in a test.

## Cases to add after Bob passes

| Case | Test and expected result |
| --- | --- |
| Creation without an upload | Answer several questions before export. One running notes file changes. No per-answer sheet or notes snapshots appear. |
| Name change before export | Save Rowan’s Markdown and hidden JSON hashes. Change the name to Robin and edit Robin’s equipment. Require both pairs, unchanged Rowan hashes and the new equipment only in Robin’s pair. Reopen Rowan and verify independent edits. |
| Word | Repeat Bob’s edit and restart with DOCX. Check the numbered Word link, latest Word copy, Markdown pair and preview. |
| Same filename twice | Attach two different sheets named `img.pdf`. Preserve the first copies. Verify the new copies by content and check that upload suffixes never select the active draft. |
| Backup fails | Make the upload folder unwritable and verify that the agent lacks write access. Require a clear stop before import and no new notes or sheet. |
| Unshown draft | Interrupt after a numbered sheet is written but before sharing. Resume with the last shown sheet and notes. Preserve the unused number and skip its unshared changes. |
| Late player edit | Pause the host after draft creation. Edit the latest sheet before delivery. Resume. The stale draft must never replace the edit. Require a new review or a clear stop. Use an event barrier, not a timed sleep. |
| Conflicting edits | Change HP to 9 in the latest sheet and 6 in the working notes. Require a question before either value is overwritten. Then answer and verify the next pair. |
| Missing or misleading link | In a copy of a recorded test result, replace the link with the unnumbered path, remove the notes snapshot or change a visible HP value. Each fault must make the checker fail. This tests the checker separately from the agent. |

## Evidence and release decisions

Store run artifacts in `output/test/e2e/<run-id>/` only after the agent finishes. Keep the tested project separate from this reports folder. Record the commit, candidate hash, interpreter and dependency versions, host, model, context size, timeouts, actual prompts, replies, tool events, file hashes and downloaded artifacts. Use synthetic data. Exclude credentials and private session data.

Print one line per failed check with the turn, file, expected value, observed value and evidence path. For example, “Turn 4 · Bob_2.pdf · Current HP expected 9, found 17. The working notes held 9.” That tells us where to start looking without guessing the cause.

| Result | Meaning |
| --- | --- |
| Pass | The real session ran and every required check has evidence. |
| Fail | The agent or the output broke a rule. Keep the failed run even if a repeat passes. |
| Blocked | The host, model, tool access or required evidence was unavailable. Record the missing prerequisite. |
| Not run | The case was outside the selected run. |

**Proposed rollout.** First implement the independent checks and prove that the deliberately broken results fail. Then automate Bob’s PDF journey on a fresh install. Add Word, restart and failure cases. Run the hosted chat journey by hand until an adapter can attach files, open real downloads and capture equivalent evidence. Track local and hosted results separately.

Keep the fast offline suite available on every change. Run the live suite explicitly because it needs a model and may incur costs. For a versioning release, require a recorded pass for each claimed workflow on the candidate being shipped. A blocked host stays open in the release report. This is a proposed release policy for review.
