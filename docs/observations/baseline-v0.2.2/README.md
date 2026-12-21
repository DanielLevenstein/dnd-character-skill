# Baseline: v0.2.2 live results

Daniel chose these v0.2.2 results as the baseline on December 21, 2026. Compare later versions with them. **Do not rerun v0.2.2 for a new round of tests** unless Daniel asks.

| Role | Version | Commit | Skill source | ZIP SHA-256 |
| --- | --- | --- | --- | --- |
| Baseline | v0.2.2 | `85ce5e4900` | committed dist/ ZIP | `c999b67b8141` |

Recorded with Claude Code 2.1.353, model `sonnet` (reported as `claude-sonnet-5-5`), 3 runs per scenario per suite. If a later round uses a different model or Claude Code version, say so in its report, because part of any difference may come from that change.

## Numbers to compare with

| Metric | Performance suite | Inference suite |
| --- | ---: | ---: |
| Vague: seconds per run | 8.2 | 9.6 |
| Vague: required checks passed | not scored | 3/3 |
| Creation: seconds per run | 54.4 | 33.0 |
| Creation: reported cost per run | $0.70 | $0.38 |
| Creation: questions per turn | 1.08 | 1.50 |
| Creation: runs that saved notes | 2/3 | 0/3 |
| Creation: runs that ran the calculator | 1/3 | 0/3 |
| Creation: required checks passed | not scored | 24/39 |

Compare each suite with its own column. The two suites allow different shell commands.

## Files

- [performance.json](performance.json) and [inference.json](inference.json): every v0.2.2 metric and reply, extracted from the full reports.
- [performance/](performance) and [inference/](inference): raw model output, one `.jsonl` file per turn. The runs' stderr files were empty and are left out.
- [All historical runs](../logs/live-runs-2026-12-19-to-12-21.zip): reports and raw logs from every recorded run on December 19 and 21, including the stopped one. Copies of the skill inside old test workspaces are left out.

## Test only the new version

```sh
bash run_dist_performance_tests.sh --ref NEW_REF --live claude --model sonnet --repeat 3
```

```sh
bash run_live_inference_tests.sh --ref NEW_REF --repeat 3
```

The inference runner exists only on `feature/inference-test` (`ee003cf` for this baseline).

[First comparison: v0.2.2 and feature/new-year](../2026-12-21-v0.2.2-vs-new-year.md)
