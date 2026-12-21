# Inference test blocks a valid rename and reports a false outside read

**Open · Test runner on `feature/inference-test` · December 21, 2026**

One feature/new-year run was marked **blocked** because the test refused a command the model needed. The same run was also warned for reading a file outside its workspace, although the file was its own notes. Neither is a fault in the skill.

## Result

| Inference run | Status | Reported reason |
| --- | --- | --- |
| feature/new-year, creation 2 | Blocked | 1 denied tool call in turn 3 |

1. The player renamed Rowan to Robin. The model sent one command that changed folder, renamed two files, edited them with an inline Python script and searched the result.
2. Claude Code refused it: "This Bash command contains multiple operations. The following part requires approval."
3. The model retried in smaller commands, which were allowed, and finished the conversation correctly.

## Causes

- **Denied command.** `cd`, `mv`, `python3` and `grep` are each on the test's allowed list, but the combined command was still refused. Why is not confirmed.
- **False warning.** `parse_claude` in `tests/dist_performance.py` adds every `Read` outside the installed skill folder to `reads_outside_workspace`. It never checks whether the file is inside the player's workspace.

## Reproduce

The false warning can be reproduced without a model. Pass `parse_claude` a `Read` of `output/character_notes/Robin.md` inside the workspace, and it is listed as an outside read. The denied command is in `dist-20261221T152110941931Z/origin_feature_new-year-creation-2-turn3.jsonl` in the [historical logs](../observations/logs/live-runs-2026-12-19-to-12-21.zip).

## Acceptance criteria

1. Reading a file inside the player's workspace produces no warning. Reading one outside still does.
2. The recorded rename command runs in the isolated test workspace.
3. A run that recovers from a denied call still reports its check results beside the blocked status.
