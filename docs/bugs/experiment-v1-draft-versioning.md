# Experiment v1 treats the newest draft as the current character

**Open · P0 · Blocks adoption of [experiment/character-consistency-v1](https://github.com/DanielLevenstein/dnd-character-skill/tree/experiment/character-consistency-v1)**
patch v0.2.2 only removed the language specifically instructing the model to ignore versioning rules while in chat mode so it's not affected by this. 

## What went wrong

The [December incident analysis](v0.2.2_patch_RCA.md) proposed eliminating the managed current copy to prevent overwrites. The branch adopted flat numbered outputs, including one notes version per changed turn. [Changes v1, T1](https://github.com/DanielLevenstein/dnd-character-skill/blob/350f3f7f65f8afaf38b84f5e291fe24ebca80f9e/docs/changes/changes-v1.md) then labeled the original drafts workflow SUPERSEDED. That label turned a proposed remedy into an apparent user decision during context consolidation.

**Daniel did not approve removing the drafts folder or making the highest number current.** He confirmed this during the v2 review. [Requirements v1 §2.12](../specs/requirements-extraction-v1.md) explicitly retains “storing drafts in the drafts folder and then keeping a single downloaded file for the final sheet.” The [original workflow, R16–R18](../specs/requirements-extraction-v0.md) supplies the mechanics.

## Reproduction scenario

1. Start with an approved current sheet A and its numbered snapshot.
2. Generate B with a proposed change. Reject B without publishing it.
3. Reopen the character without naming a draft and request an unrelated correction.

Under the branch’s highest-number rule, B becomes the baseline. Rejected changes can reappear even if every historical file remains intact. This is a walkthrough of the documented rule, not a live reproduction.

## Expected behavior and closure checks

- Keep one working notes file and hidden companion during creation. Begin numbered snapshots at first export in the matching drafts/ folder. Keep notes and sheets separate.
- Resume A by default. Resume B only when requested. If A is missing, treat the latest draft as a working fallback without inferring approval.
- Allocate C after B without reusing its number. Keep A and B intact in history. Preserve legacy drafts and numbering.
- Detect intervening edits to A before promoting C. Reconcile changes and obtain approval for the exact revised candidate. Maintain a single managed current final per deliverable.
- Never modify an original or backup. Never publish a rejected or revised candidate using an earlier approval. On Drive failure retain the approved local file and report the failure.
- Verify in hosted chat and a fresh local project, including the packaged skill. Correct instructions, writers and future summaries together. Preserve the historical experiment record as evidence.

See the [roadmap](../../ROADMAP.md) and [v2 priority review](../specs/requirements-extraction-v2.md).
