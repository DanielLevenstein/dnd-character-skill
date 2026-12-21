# Model skips the calculation step during creation

**Open · Character creation · Live inference tests, December 21, 2026**

The skill says to run `calculate_character_data.py` after recording each answer and before asking the next question. No inference run on either version did so.

## Results

| Inference run | v0.2.2 (`85ce5e4`) | feature/new-year (`d57d684`) |
| --- | --- | --- |
| Creation 1 | 0 calculator runs | 0 calculator runs |
| Creation 2 | 0 calculator runs | 0 calculator runs |
| Creation 3 | 0 calculator runs | 0 calculator runs |

In the performance suite, which plays the same conversation, the calculator ran in 1 of 3 runs on v0.2.2 and 0 of 3 on feature/new-year.

## Reproduce

From a checkout of `feature/inference-test`, run

```sh
bash run_live_inference_tests.sh --ref origin/feature/new-year --scenario creation --repeat 3
```

**Expected.** At least one calculation run in the conversation, which is what the test requires.

**Actual.** The report lists `calculation step ran` as failed for every creation run.

## Impact and limits

The test conversation ends before the player picks ability scores, so few totals could be calculated and no wrong total was shown. The live tests do not yet show what happens once scores are chosen. The calculator needs a saved or temporary JSON file, so this may follow from the [missing notes](inference-notes-not-saved.md).

## Evidence

- [v0.2.2 raw output](../observations/baseline-v0.2.2/inference) and [comparison report](../observations/2026-12-21-v0.2.2-vs-new-year.md)
- feature/new-year: `dist-20261221T152110941931Z` in the [historical logs](../observations/logs/live-runs-2026-12-19-to-12-21.zip)

## Acceptance criteria

1. Add a test turn that sets ability scores. The calculator runs before the next question in three of three runs.
2. The totals shown to the player match the calculator's output.
3. Decide whether the step is required before any scores exist, then make the skill and the test agree.
