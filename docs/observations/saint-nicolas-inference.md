# Saint Nicolas inference improvements

**Local model evaluation · Outside v0.3.1 release criteria · December 22, 2026**

Run `bash run_live_model_tests.sh --saint-nicolas --timeout 180` with Ollama `qwen2.5:7b`, 32,768 tokens and the full export guide. The [fixture](../../tests/fixtures/saint-nicolas.json) changes the Monk from level 5 to 10, spends no Focus Points and requests a question about the next choice.

One live response correctly returned level 10, AC 17, proficiency +4, no confirmed weapon and no export. It reported 0 remaining Focus Points instead of 10 and promised to calculate stats without asking a question. Both assertions failed. Keep both checks and repeat across runs before attributing this to a specific prompt change. This case does not evaluate API availability or PDF population.

## Controlled retest on December 22

The original failure repeated. The [saved fixture notes](../../tests/fixtures/character_notes/v1/saint-nicolas.md) already recorded a zero-point response at `d1ab4e2`, before the export-guide change. The failure predates this patch.

Using the same model, full guide, temperature 0 and 32,768-token context, change only the Focus Points sentence of the final user message in memory. Run each through `skill_probe.inference_payload` and inspect `focus_remaining`. Each variant below ran once in this comparison.

| Player statement | Expected remaining | Returned |
| --- | ---: | ---: |
| He hasn't spent any Focus Points. | 10 | 0 |
| His Focus Point pool is full. | 10 | 3 |
| He has spent 3 Focus Points. | 7 | 3 |
| His maximum is 10 Focus Points and he has spent none. | 10 | 10 |

The two spending examples suggest confusion between spent and remaining. The full-pool result also suggests unreliable recall of the maximum. The explicit maximum isolated that dependency but the response still omitted the question. This local runner supplies no rules lookup tools. Keep the original case intact so the expected answer stays out of the player prompt.

## Why the PDF test passes

All five local Christmas PDFs show 10 / 10 under Conditions on page 1. The [Christmas fixture builder](../../tests/fixture_population.py) uses the saved JSON's corrected remaining count and the character level as the maximum for this single-class fixture. It does not consume the live answer. Temporary renders with remaining counts of 0, 7 and 10 printed each input unchanged, even with the same unspent notes.

For future evaluations, score the remaining count against the fixture’s known maximum minus confirmed spending. Include full, partially spent and depleted pools. Keep the original player wording and skill instructions unchanged.

## Other observations

The full-pool variant changed AC to 19 and proficiency to +5 despite unchanged inputs (expected 17 and +4). The three-spent variant returned a null weapon but described a quarterstaff as selected in the reply. The scorer checks for a question mark and the structured weapon value, so it misses this contradiction. Recheck both alongside the Focus Points cases before generalizing to other models.
