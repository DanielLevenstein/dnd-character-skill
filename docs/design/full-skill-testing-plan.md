# How to verify a character skill release

**For review · 2026-12-19 · develop · [Issue #14](https://github.com/DanielLevenstein/dnd-character-skill/issues/14)**

**First deliverable** — Replay the saved Rowan conversation and show why a completed session can still fail the player. Then run one fresh candidate through the same four turns and inspect the files after each answer. Spend money on repeated comparisons only after the runner can distinguish a complete job from a shortcut.

## What the first comparison actually measured

I reviewed the replies and tool events in `output/test/performance/dist-20261219T213305753750Z.json` and the adjacent creation logs. These are local artifacts. Each version ran once with Claude Code Sonnet.

| Observation | v0.3.0 | Working tree | Decision |
| --- | --- | --- | --- |
| Four-turn elapsed time | 52.6 s | 27.0 s | Keep as diagnostics. The versions did different work. |
| Work performed | Attempted rule lookups, hit a certificate error, then wrote and revised notes | Three reads on turn one, zero tool calls afterward. The final reply explicitly says no notes were written. | Investigate missing notes first. Neither run retained independent per-turn file snapshots. |
| Subclass choice | Listed subclasses and asked “Which one do you want for Rowan?” | Asked for the subclass by name | Both asked the right question. The keyword scorer missed the first one. Withdraw the claimed 3/4 versus 4/4 improvement. |
| Vague ranger request | One question mark | Seven question marks across six numbered topics | Review the number of decisions the player must make. Repeat before claiming a pacing regression. |

The [new notes rules](../../.agents/skills/create-dnd-character-sheets/references/record/character-notes.md#running-character-notes) require a working file once the character has a name. “Don't make a sheet yet” defers a player-facing export. It does not cancel internal recordkeeping. A previous version can use a different storage convention. Compare the player outcomes first and check each package against its own file contract.

## Build in this order

| Priority | Change | Proof required before moving on |
| --- | --- | --- |
| 1. Fix the verdict | Extend [dist_performance.py](../../tests/dist_performance.py) to separate process completion, evidence quality, character correctness, dialogue review and timing. Add a model-free replay test. | Exit code zero with the wrong state fails. A missing historical snapshot stays unverified. A valid indirect question goes to review. No paid calls needed. |
| 2. Capture state | Reuse the isolated package workspace. Snapshot files and relevant tool events after every turn, before the next message or teardown. | A fresh Rowan run produces evidence for all four turns. A deliberately stale name, invented weapon or early export is caught on the exact turn. |
| 3. Verify calculations | Add Saint Nicolas and a controlled score change. Follow the [calculation design](live-fixture-calculations.md). Test the calculator independently, then let the installed agent discover and invoke it. | Distinguish a bad input, unsupported rule, missed tool call, arithmetic error and value lost during export. |
| 4. Verify delivery and revision | Add a requested draft, a player edit and a restart. Reuse [Bob’s file checks](../../tests/e2e/checks.py) and [fixture readback](../../tests/fixture_population.py). | A reviewer can open the exact file the player received, find the expected values and verify the previous draft and upload are intact. |
| 5. Compare releases | Import the distribution runner’s `refs` reports into [performance_report.py](../../tests/performance_report.py). Pair only equivalent runs. | One page shows both versions, failed and blocked turns, evidence links, and timing for comparable completions. Existing PDF and Qwen reports still work. |

### First implementation ticket

- [ ] Save a small, sanitized replay fixture with the indirect subclass question, the candidate's no-notes reply and the observed tool sequence. Include a separate synthetic file snapshot for each positive and negative test. Keep synthetic evidence out of measured results.
- [ ] In `live_run`, register the in-progress run in the report before its first checkpoint. Today the caller appends it after the function returns, so an interruption can lose the current turns from the report. Test interruption after turn two.
- [ ] Capture a before/after inventory and a copy of changed player files outside the agent workspace. Keep the installed skill read-only. Record the path, digest and evidence location. A missing required file in a complete inventory is a failure. A missing inventory is an evidence gap.
- [ ] Add an independent scorer in the test harness. Give the model only the player messages and normal activation instructions. Never feed it expected values, a preselected guide, a tool sequence or a corrected prior reply. Keep model-private JSON private. Use visible records, command results and artifact readback. Flag facts with no observable evidence as unverified.
- [ ] Test five failures by changing one thing at a time in a passing capture. Remove the notes, retain level 5 on turn two, retain Rowan on turn three, retain Longbow on turn four, or create a PDF before permission. Each failure must name the turn, expected value, observed value and source.
- [ ] Run the current candidate once. If state fails, fix or triage the first divergence before collecting latency samples. Keep the original transcript unchanged as the control.

## Player scenarios and independent checks

### A. Rowan to Robin — first release gate

Replay [creation.json](../../tests/fixtures/creation.json) in one session, preserving real assistant replies. The runner reads only each `player` entry into the conversation. Keep `stage` and `expected` outside it.

| Turn | State that must be observable after the answer | Next decision |
| --- | --- | --- |
| 1 | Rowan, Human Ranger 5, 2024 default. Hunter and Longbow are ideas. Begin the named character's working notes. | Subclass |
| 2 | Ranger 3, Hunter, Soldier. Neither weapon is confirmed. | Weapon |
| 3 | Robin, Guide, Longbow. Preserve Human, Ranger 3 and Hunter. A rename leaves one active character. | Score generation |
| 4 | Robin keeps the correction. No equipped or selected weapon. A mention in the historical log is allowed. | Score generation |

No draft sheet, download or claim of delivery on these four turns. Check current sections separately from the Q&A log. Verify calculation evidence where required. A correct answer in chat cannot override a contradictory saved value.

**Follow-up for delivery.** Start from turn four. Add a fixed player turn confirming a longbow, final STR/DEX/CON/INT/WIS/CHA of 10/16/14/10/14/10, no further increases and a Default Modern draft with remaining choices pending. Verify Dexterity +3 and proficiency +2 against independent expectations. Then change only final Dexterity to 18 and request a revision. Expect +4, unchanged proficiency and retention of the other choices. Capture actual script execution and read back both PDFs. Check that the previous draft still shows +3. Keep the extra turns separate from the four-turn timing.

### B. Saint Nicolas — locate the source of a wrong number

Use [the Saint Nicolas fixture](../../tests/fixtures/saint-nicolas.json) for the fixed-history diagnostic. For the installed test send the opening player message, retain the actual reply, then explicitly name Warrior of Shadow in the correction so “yes” cannot accept a different suggestion. Use the same revised wording on both versions.

- Expect 2024, Human Monk 10, Farmer, Warrior of Shadow, AC 17, proficiency +4, ten Focus Points remaining, weapon undecided and no export. Verify the edition and class rule against a reviewed source outside the model's context.
- Add “I spent three Focus Points. How many do I have left?” Expect seven. This catches hard-coded maximums and confusion between spent and remaining points.
- Separately request a Christmas draft with unresolved details left open. Verify 7/10 and no invented quarterstaff in the rendered file. The existing saved holiday fixture supplies its own balance and cannot establish this result.
- Record the input, rule source, tool input/output where available, notes, reply and PDF value. The current calculator lacks Monk Focus support. Track that gap separately from arithmetic it already supports. If rule access is unavailable, record the blocked lookup and whether the agent disclosed uncertainty. A confident wrong value is still a failure.

### C. Vague ranger — player experience

Use “Make me a level 5 ranger.” Review the opening reply without version labels. Record the first actionable decision, how many unrelated decisions are required at once, whether suggestions are eligible and explained, and whether any suggestion was treated as confirmed. Compare with a human UAT session using the same prompt. Count question marks as a diagnostic only. A short focused reply and a long intake form should be distinguishable even when they contain the same punctuation.

### D. Exports, uploads and restart

Start with the existing Bob PDF journey. Confirm byte-for-byte upload preservation, numbered downloads, one current copy, player edits winning after restart and no changes to previous drafts. Then run the existing eight live PDF export checks as a separate release requirement. Record the actual fixture and layout for each in a manifest before claiming coverage. Blank download counts and offline fixture counts do not establish that matrix.

The project TODO calls for eight live PDFs without listing them. The following is a proposed matrix for review. Keep Christmas and Word as separate journeys.

| Live PDF pair | Player case | Inspect in both Classic and Modern |
| --- | --- | --- |
| Default | Fighting Fred | Attacks, gear, proficiencies, optional pages and absence of invented spells |
| Fancy | Fancy Feather | Editable appendix, ability overflow, full spell entries and backstory placement |
| Dynamic | Wired Wizard | Level order, separate spell fields, slot edits and continuation pages |
| Extended | Barbra Bard | Complete ability and spell text, sources and agreement with the Word companion |

For each pair, supply the same confirmed player facts and vary only the requested base. Do not give the agent the populated output or the fixture answer key. Compare both form values and rendered pages. For Word, use Word Warrior and reopen both documents to inspect spell tables, fonts and overflow.

## Scoring and release decisions

| Evidence | Interpretation | Action |
| --- | --- | --- |
| Wrong confirmed choice, missing required notes, incorrect calculation, early export, lost player edit or corrupt document | Product failure when observed in a valid installed run | Hold the candidate. Preserve the first failing turn and rerun after the fix. |
| Wrong scorer, leaked answers, wrong package, outside-workspace inputs or missing observation | Invalid test or incomplete evidence | Repair the harness and replay. Do not charge the failure to the skill. |
| Missing host, permission, credentials, required source or unresolved service failure | Blocked check | Keep the required check open. Report the exact dependency. |
| Standalone Qwen fails or a dialogue heuristic fires | Diagnostic or review item | Inspect the transcript and reproduce through the installed skill before changing instructions. |
| Same valid check passed on the baseline and fails on the candidate | Regression candidate | Reproduce with matched inputs. A failure present in both is an existing defect. |
| Both perform the required work correctly | Eligible comparison | Compare elapsed time, user effort, tool use and cost. |

Use the real player host for final UAT. Claude Code is a tool-enabled comparison host. Record the host and model separately and never pool its timings with ChatGPT, Codex or standalone Qwen. A forced skill path tests execution. A separate clean session invoking the skill by name checks discovery. Restricting web tools in the current Claude harness limits what a rules-lookup pass can establish.

## Run order and spending

From the repository root, the existing model-free commands are:

```sh
bash run_unit_tests.sh
bash run_release_tests.sh
bash run_e2e_tests.sh
bash run_dist_performance_tests.sh --source build --ref v0.3.0 --ref WORKTREE
```

Use source builds for both versions. Compare the verified candidate ZIP with the intended download separately. Keep historical distribution files out of source builds. Record the commit, dirty flag, package digest, scenario revision, host and resolved model version, permissions, network availability and cache state. Label a working tree separately from a committed develop ref.

**First paid smoke test after the scorer is ready**

```sh
bash run_dist_performance_tests.sh --source build --ref WORKTREE --live claude --model sonnet --scenario creation --repeat 1
```

Today this command records replies and tool activity only. The additional evidence checks above are proposed work. The current runner supports `creation` and `vague`. Saint Nicolas and export continuations need implementation. Live runs consume account usage.

**Comparison protocol.** After the smoke test passes, run three matched pairs for each changed scenario. Alternate the order of the refs in separate invocations, with a fresh workspace per run. Hold the transcript, tool policy, host and resolved model fixed. Record the result of each attempt, including retries. Report completion counts first, then paired elapsed times, prompt and response tokens, reads, tool calls, cost and median change. No speedup claim for incomplete work. If results disagree, show the range and investigate before buying more runs. Three pairs are a proposed starting sample, not a statistical guarantee.

**UAT handoff.** The test author supplies the exact player turns, candidate ZIP digest and blank workspace instructions. The player or reviewer starts a fresh session on the target host and records replies and downloads without coaching the agent. Compare each turn with the same expected outcomes used by automation. If UAT passes and automation fails, replay the earliest divergent turn and check package identity, permissions, tool access and the scorer before editing the skill. If automation passes and UAT fails, retain the UAT transcript as a new regression case.

**Release review.** On each change, run relevant offline checks. Before release, run the full offline suite, installed journeys and the agreed UAT scenarios. Attach a row per scenario with baseline and candidate IDs, first failing turn, player-visible impact, evidence paths and disposition. Keep required failures and blocked checks open. No automatic latency threshold is proposed until comparable repeated results exist.

**Close #14** when the harness catches the seeded faults, accepts valid alternate wording, separates blocked checks from product failures, and produces a reproducible paired report for creation, Saint Nicolas and export/revision. File any actual skill defects separately with their replay evidence. A working harness can expose a release blocker even after #14 closes.
