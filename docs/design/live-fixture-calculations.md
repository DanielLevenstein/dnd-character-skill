# Run Python calculations in live character tests

**Proposal for review · 19 December 2026 · develop at f6ab297, with local JSON scoring changes**

## Decision to review

Let the test runner call the same Python calculator that ships with the skill. **The current fixture needs no reduction in skill size for this to work.** The model reads the player's choices and returns JSON. Python runs on the computer, so its source code takes up no space in the model's context.

Keep a separate live agent test to answer a different question. Can the model discover the calculator, choose when to run it and use its result without help? A passing scripted run cannot establish that.

## What happened to Saint Nicolas

The [live runner](../../tests/run_question_generation.py) gives Ollama the main instructions, a [short conversation](../../tests/fixtures/saint-nicolas.json) and a JSON format. The [scorer](../../tests/skill_probe.py) compares the response with an answer key. The request gives the model no way to run Python. Making the instructions shorter would leave that limitation in place.

The player changed Saint Nicolas from Monk level 5 to 10 and said he had spent no Focus Points. The model returned level 10 and zero points remaining. The [2024 Monk Features table](https://www.dndbeyond.com/sources/dnd/br-2024/character-classes#Monk) gives a level 10 Monk 10 points. All 10 remain. The response alone cannot tell us why the model returned zero.

The [shipped calculator](../../.agents/skills/create-dnd-character-sheets/scripts/calculate_character_data.py) already calculates proficiency and ability modifiers. It has no Monk Focus calculation. The [PDF fixture](../../tests/fixture_population.py) prints a saved balance. A correct PDF therefore proves the saved value reached the sheet, while the calculation still needs its own test.

## How much space is needed?

I measured the local Qwen 2.5 7B model with llama-tokenize. The live runner defaults to 16,384 tokens and allows 512 tokens for a reply. The first two prompt counts use the local ChatML format. Ollama may add its own formatting. The longer paths combine each file once, separated by blank lines, following the [size proposal](skill-size-reduction.md). They are planning estimates for loading everything together.

| Material counted | Tokens | What fits in 16,384 |
| --- | ---: | --- |
| Main instructions alone | 4,361 | Fits |
| Saint Nicolas request, including main instructions | 4,617 | 11,255 left after reserving the reply |
| First creation request, including main instructions and question template | 6,062 | 9,810 left after reserving the reply |
| All creation references and templates together | 13,715 | Little room for tools or later turns |
| Creation through Fancy export | 27,605 | Exceeds the window |
| Same path with recommendations, rule lookup and chat guidance | 31,894 | Exceeds the window |

For a full agent run, try **10,000 tokens of active instructions per turn** as a starting budget. That leaves 6,384 tokens for the host, tool definitions, conversation, character data, tool results and reply. Reaching that budget would mean reading about 64% less of the Fancy path per turn, or 69% less with the extra guidance. The [proposed file layout](skill-file-structure.md) could achieve this by loading only the files needed for the current step. The package can keep the other files.

This is a trial budget. The earlier 32,768-token agent run returned a reply without a successful tool call. It did not establish that the agent read the guide or that the context window caused the failure. Measure host overhead and actual prompt tokens before setting a size limit.

## Proposed test flow

1. Build a fresh candidate ZIP and extract it in a temporary folder. Reuse the [offline release checks](../../tests/offline_release.py) to verify its contents. Use the guide and calculator from that same copy.
2. Ask for confirmed facts in JSON. For Saint Nicolas, capture edition, class, class level, final scores and points spent since the last recovery. Keep an unknown value distinct from zero. Keep the answer key out of the request.
3. Save the raw response for diagnosis. Validate field types and map confirmed facts into a temporary character companion outside the player project. Never fill missing facts from expected answers or pass model-generated totals through as calculated results.
4. Run the packaged calculator on that companion and reopen it. Compare each supported result with an independently written fixture expectation. Report an unsupported calculation explicitly. Never substitute a formula in the test runner.
5. Report model extraction, Python calculation and optional PDF readback separately. Keep the existing model-only result visible for comparison. Score structured fields only. Leave chat wording for human review.

For offline runs, use saved input facts in step 2. Run the same mapping and calculator as the live path. A saved-input pass covers the Python work only.

## First implementation and acceptance checks

Start with the calculator as it exists. Then review a separate change for 2024 Monk Focus. Keep 2014 Ki and other class resources outside this first change.

| Case | Evidence required |
| --- | --- |
| Existing calculation | Level 10 and final Dexterity 18 yield proficiency +4 and Dexterity modifier +4. A deliberately wrong expected value fails the test. |
| Corrected level | The model returns Monk level 10 and zero spent. The earlier level 5 never replaces the correction. |
| Focus support missing | Report the gap even if the model guessed 10 or the saved PDF contains 10. |
| Once Focus is supported | Zero spent leaves 10. Three spent leaves 7. Missing spending history stays unknown. Spending 11 fails validation. |
| Wrong model input | A stale level or an invented spending amount fails extraction. Preserve the raw result for inspection. |
| Agent control | First ask the agent to run a small known calculator case with minimal guidance. Then repeat with the full guide. Record the tool call, exit status, changed fields and token counts. |

If the minimal control fails, investigate the host and model's tool use first. If it succeeds, add one instruction group at a time and repeat the same case. That comparison can show where loading more guidance affects the result.

**Recommended first step:** approve the runner change for existing calculations. Leave the skill-size work and new Monk rule as separate review decisions.
