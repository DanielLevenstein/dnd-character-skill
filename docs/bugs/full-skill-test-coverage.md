# Standalone Qwen failures can be mistaken for full-skill regressions

**Status** Open · **Priority** High · **Branch** `develop` · **Reported** 2026-12-19

[GitHub issue #14 — Overhaul Skill Testing Framework](https://github.com/DanielLevenstein/dnd-character-skill/issues/14)

The standalone Qwen character creation benchmark cannot establish whether a change made the installed skill slower or less accurate. It gives Qwen a fixed prompt without access to the tools and references a player session can use. Moving instructions into linked guides can therefore change the benchmark result even when the installed skill still finds the instructions.

## What we're actually testing

| Capability | Qwen test runner | Full skill |
|---|:---:|:---:|
| Reads `SKILL.md` | ✅ | ✅ |
| Opens references as needed | ❌ | ✅ |
| Executes Python calculations | ❌ | ✅ |
| Looks up D&D rules | ❌ | ✅ |
| Maintains character notes and JSON | ❌ | ✅ |
| Generates and inspects PDFs | ❌ | ✅ |
| Corrects errors through tool feedback | ❌ | ✅ |

The full-skill column describes capabilities available to a tool-enabled host. A test must record which capabilities the agent actually uses.

## Reproduction and evidence

1. Run `./run_performance_tests.sh --qwen saint-nicolas` from the repository root with the installed Qwen weights and llama.cpp.
2. Run `./generate_performance_report.sh` and open `output/test/performance/report.html`. Inspect the Local Qwen turn and its scoring errors.
3. Trace the [case runner](../../tests/run_question_generation.py) into [inference_messages and qwen_completion](../../tests/skill_probe.py). Saint Nicolas receives the main instructions, a JSON response format and a scripted exchange. The [creation runner](../../tests/question_generation/creation.py) also injects one interview section per turn. Neither lets the model follow links or execute tools.
4. Compare the [holiday PDF fixture](../../tests/fixture_population.py) with the [saved notes](../../tests/fixtures/character_notes/v1/saint-nicolas.md). The renderer receives a saved Focus balance. A successful export verifies field population only.

On December 19, the [recorded Saint Nicolas run](../design/skill-size-results.md#qwen-performance-runner) returned edition 5 instead of 2024 and zero remaining Focus Points instead of ten. The v0.3.0 notes already document the zero-point error. The shipped calculator lacks a Monk Focus calculation, so giving the agent Python access alone cannot establish that it can derive this value. See the [calculation design](../design/live-fixture-calculations.md).

**Expected behavior** — The report distinguishes standalone inference errors, blocked runs and verified full-skill regressions. A regression requires evidence from comparable executions of the same scenario.

## Proposed release checks

| Test | Purpose | Release blocker |
|---|---|---|
| Unit tests | Validate deterministic business logic | Yes |
| Fixture population | Validate PDF and Word generation | Yes |
| Standalone Qwen inference | Measure unaided model capabilities | No |
| Full skill execution | Validate actual player experience and performance | Yes |

## Packaged skill comparison

The saved Claude Code Sonnet report `dist-20261219T213305753750Z.json` covers one run per scenario per version. Four-turn creation took 52.6 seconds on v0.3.0 and 27.0 seconds on the working tree. The runner detected the expected question on three of four turns and four of four turns respectively. For the open-ended ranger request, the question count rose from one to seven. Repeat that scenario and inspect the replies before treating this as a consistent change. This run did not cover Saint Nicolas, calculator use or final exports.

Review of the saved trace found that v0.3.0 asked a valid indirect subclass question. The working tree performed only three reads and reported no notes saved. The timings cover different amounts of work. See the [testing plan](../design/full-skill-testing-plan.md) for the first reproduction and proposed release checks.

## Acceptance checks

- [ ] Run the four-turn creation and Saint Nicolas scenarios through a freshly installed skill in an isolated player workspace. Reuse the [installed-skill harness](../../tests/run_e2e.py) and [benchmark instrumentation](../../tests/codex_updates.py) where appropriate. Keep expected answers outside the agent's context.
- [ ] Let the agent choose references and tools. Capture skill activation, files read, commands executed, tool feedback, elapsed time and token usage for each turn. Record unavailable measurements explicitly.
- [ ] Check the character state after each turn, including corrections, undecided choices and preserved edits. Review clarification questions and suggestions. Trace the source of the Focus balance independently of the PDF fixture.
- [ ] Honor requests to defer export. Add an explicit export request afterward and verify the resulting documents against the confirmed state.
- [ ] Compare v0.3.0 and `develop` using the same player transcript, model, host, context and tool permissions. Show each workflow separately in the report. Mark unavailable full-skill runs as blocked and keep the release check open.
