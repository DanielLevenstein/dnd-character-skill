# Live-run observations

This folder records what people noticed when the skill ran against a real model: behaviour, wording, judgement calls and anything the automated scores can't capture. An observation is not a bug. File a bug in `docs/bugs/` when a behaviour breaks a requirement.

One file per session of live runs, named `YYYY-MM-DD-<short-topic>.md`. Every file starts with the versions block below, so the result can be reproduced or compared later.

## Template

```markdown
# <What was compared> · YYYY-MM-DD

## Versions

| Role | Ref | Version | Commit | Skill source | ZIP SHA-256 |
| --- | --- | --- | --- | --- | --- |
| Baseline | v0.3.0 | v0.3.0 | `2e8c58dbac` | committed dist/ ZIP | `d2acd23ccc51` |
| Candidate | WORKTREE (branch develop) | ... + N uncommitted changes | `...` | ZIP built from working tree | `...` |

Harness, model, runs per scenario, runner command and report path.

## Results
Metrics table from the runner's `.md` report.

## Observations
What a person noticed, quoting the transcript where it matters.

## Verdict
The owner's call (keep, change, follow up) and who made it. "Not judged yet" is allowed.
```

The versions table comes from the `## Versions` section of the Markdown report that `bash run_dist_performance_tests.sh` writes next to its JSON in `output/test/performance/`. A WORKTREE build has no commit of its own, so record the base commit, the uncommitted change count and the ZIP hash.
