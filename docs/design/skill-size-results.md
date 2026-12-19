# Skill size results · 2026-12-19

The [size design](skill-size-reduction.md) counts source bytes for a defined set of files per task. These totals estimate what a reader opens once. They do not measure host caching, model tokens or response time. The comparison uses v0.3.0 (`2e8c58d`), develop (`eb20da5`) and the working tree.

## Instruction bytes

| Path | v0.3.0 | develop | Revised |
| --- | ---: | ---: | ---: |
| SKILL.md | 22,838 | 20,775 | 5,019 |
| Creation | 59,202 | 60,830 | 42,167 |
| Creation with recommendations, lookup and chat | 80,399 | 80,486 | 64,752 |
| Modern draft after creation | 65,428 | 59,534 | 19,704 |
| Additional Fancy instructions | 10,608 | 10,558 | 21,468 |
| Creation through Fancy | 135,238 | 130,922 | 83,339 |
| Creation through Fancy with recommendations, lookup and chat | 156,435 | 150,578 | 105,924 |

Creation includes SKILL.md, file versioning, the full interview, character data, notes rules and both blank notes templates. The revised count also includes the companion key table. The optional worked example is separate. Recommendations add building well-rounded characters, rule lookup and chat workflow.

The Modern path includes file management and PDF field draft plus export core and the base guide. Previously it included sheet export and the templates README. Fancy now bears the cost of the shared appendix, trackers, extended workflow, Fancy guide and editable appendix. Earlier figures follow the original design’s narrower incremental count of the editable appendix and examples README. The revised count includes the whole shared workflow even if only one section applies.

## Change sequence

| Step | SKILL.md | Modern draft | Notes guide |
| --- | ---: | ---: | ---: |
| Repair links | 20,775 | 59,414 | 14,306 |
| Split export and templates | 20,710 | 19,689 | 14,306 |
| Move the interview | 20,690 | 19,671 | 14,306 |
| Route from SKILL.md | 5,012 | 19,671 | 15,254 |
| Split notes and finish layout routing | 5,019 | 19,704 | 7,854 |

The separate key table is 2,734 bytes. Review prompts use only the 3,089-byte fifth section. The four creation turns use sections 2, 4, 1 and 1, respectively 1,606, 1,041, 1,386 and 1,386 bytes. The fixed offline chat prompt still includes the entire 7,566-byte interview. SKILL.md and the guide together occupy 12,585 bytes before chat-specific instructions.

## PDF baseline

Median seconds from three runs per fixture with `bash run_performance_tests.sh`. The develop column uses the existing report `pdf-20261219T204507113116Z.json`. The v0.3.0 column uses an isolated source export of the tag. Other local work overlapped the historical run, so avoid drawing latency conclusions from the difference.

| Fixture | v0.3.0 | develop |
| --- | ---: | ---: |
| Fighting Fred | 3.254 | 3.197 |
| Saint Nicolas | 0.832 | 0.825 |
| Barbra Bard | 3.630 | 3.604 |
| Wired Wizard | 10.698 | 7.535 |

## Live creation

The sandbox denied local Ollama connections for `bash run_live_model_tests.sh --creation` on all three trees. No comparable Ollama turn timings or question-quality results are available. Keep this release check open.

### Local Qwen diagnostic

The installed Qwen 2.5 7B model ran directly through `llama-completion` on CPU with a 16,384-token context and temperature zero. This used the creation runner and its actual reply history during the router change, before the last link adjustments and CLI changes. The old develop prompt exceeded 600 seconds on turn one. The runs overlapped other checks, and the revised run failed one assertion. These figures describe that run only.

| Turn | Seconds | Clarification and suggestions | JSON result |
| --- | ---: | --- | --- |
| 1 | 171.01 | Asked for a subclass. Suggested Beast Master and “Beast Ranger” after discussing Hunter. | Failed. Recorded Longbow while the player was only considering it. |
| 2 | 192.31 | Asked the player to choose longbow or shortsword. | Passed. Applied the level correction and kept the weapon open. |
| 3 | 173.02 | Offered standard array, point buy or rolling. | Passed. Applied Robin, Guide and Longbow. |
| 4 | 190.06 | Repeated the ability generation choices. | Passed. Removed the weapon without treating the shortsword as confirmed. |

The scorer checks JSON state. Suggested options still require human review. Reproduce with `bash run_live_model_tests.sh --creation`. Add `--ollama` for the server comparison.

The updated CLI also returned live JSON for `bash run_live_model_tests.sh --probe` in 124.05 seconds. Both context markers survived. The model reported edition 5 instead of 2024, so the probe failed. The deterministic Saint Nicolas export passed separately.

### Qwen performance runner

The first `./run_performance_tests.sh --qwen saint-nicolas` run used the installed Qwen 2.5 7B weights. The report `qwen-20261219T211350297687Z.json` records 76.89 seconds elapsed, including 62.31 seconds of prompt processing (1,292 tokens) and 10.63 seconds of generation (124 evaluation steps). The balance was 3.95 seconds. llama.cpp's load timer overlaps prompt processing and is excluded from that sum.

The response had two incorrect fields. Edition was 5 instead of 2024 and remaining Focus Points were 0 instead of 10. The report keeps the failed turn for diagnosis. No passing latency baseline has been established for this case. Compare only the same task on the same backend and settings. The live test supplies no calculator or external tools.
