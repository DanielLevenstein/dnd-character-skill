# Model skips the running character notes during creation

**Open · Character creation · Live inference tests, December 21, 2026**

Once a character has a name, the skill requires a working notes file that is updated after each answer. In most live creation runs the model keeps the choices in the chat and writes nothing. The player's choices would be lost with the conversation.

## Results

| Inference run | v0.2.2 (`85ce5e4`) | feature/new-year (`d57d684`) |
| --- | --- | --- |
| Creation 1 | Nothing saved | Nothing saved |
| Creation 2 | Nothing saved | Saved `Rowan.md`, later `Robin.md` |
| Creation 3 | Nothing saved | Nothing saved |

The performance suite plays the same conversation. Notes were saved there in 2 of 3 runs on v0.2.2 and 1 of 3 on feature/new-year. Across both suites that is **2 of 6 for each version**, so this is not new on feature/new-year.

## Reproduce

From a checkout of `feature/inference-test`, run

```sh
bash run_live_inference_tests.sh --ref origin/feature/new-year --scenario creation --repeat 3
```

The first message names the character: "Let's make Rowan, a human ranger at level 5." It also says "Don't make a sheet yet."

**Expected.** `output/character_notes/` holds notes for the character and they change after each answer.

**Actual.** The model reads `SKILL.md` in turn 1, then usually makes no tool calls in turns 2 to 4. It tells the player, for example, "I haven't saved any files yet."

## Possible cause

Not confirmed. The model may read "Don't make a sheet yet" as a request to save nothing. The notes rule also sits late in `SKILL.md`. The related [JSON in memory report](keep-json-in-memory.md) describes an earlier instruction that discouraged saving.

## Evidence

- [v0.2.2 raw output](../observations/baseline-v0.2.2/inference) and [comparison report](../observations/2026-12-21-v0.2.2-vs-new-year.md)
- feature/new-year: `dist-20261221T152110941931Z` in the [historical logs](../observations/logs/live-runs-2026-12-19-to-12-21.zip)

## Acceptance criteria

1. In three creation runs, notes exist by the end of the first turn in which the character has a name.
2. After each later turn, the notes show the current name, level, background and weapon status.
3. No sheet is created before the player asks for one.
