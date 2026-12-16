# Context Consolidation Experiment

Could a coding agent pick up a D&D Character Creator project from a written summary of earlier conversations and preserve the player’s decisions?

**The roadmap captured priorities that the implementation still missed.** The developer needed only one priority adjustment to the consolidated plan. Yet Code v2 delivered editable HP and currency fields while leaving two higher-priority safeguards incomplete. The skill needed to protect uploaded originals and recognize handwritten level-up changes before applying them a second time.

## How the experiment worked

Claude Code worked from a conversation that included selected ChatGPT screenshots. Two sessions separately extracted requirements from the Claude and original ChatGPT threads. A third model combined the available documents into a prioritized roadmap. Codex used that plan for Code v2. The developer then reviewed individual changes and directed the v3 reconciliation.

## What did the context transfer review find?

- **Transfer.** One requirements document ended mid-sentence at 20,000 characters. The cutoff went unnoticed until after Code v2.
- **Implementation.** Both missed safeguards appeared in the roadmap despite the cutoff. Human review brought them back into v3. A player’s direct edits and rejected changes still required careful reconciliation.
- **Delivery.** The [release comparison](automated-verification.md) found that the V0–V3 ZIPs were byte-for-byte identical, even though the source code changed.

## What did the implementation review find?

The [V1–V5 implementation report](context-based-implementation.md) follows a player’s decisions from the original conversation through the written instructions, tests and downloadable skill.

- **V1 preserved every file but could revive a rejected change.** The skill resumed the highest-numbered draft, even if the player had approved an earlier sheet. A later summary described that change in policy as settled, although the developer had never approved it.
- **V1–V3 updates never reached the downloadable ZIP.** The coding agents committed the skill changes without running [`release_skill.py`](../../release_skill.py). Players who installed the ZIP from GitHub still received the V0 patch and missed the new file protection and editing tools.
- **V4 exposed gaps in both implementation and testing.** The agent moved the draft folder without approval. The handwriting test supplied a transcription, so it could check how the model interpreted the words but could tell us nothing about how well it read a photograph.
- **V5 separated verification from advancement.** The player reviews the current sheet before applying a level increase. If the handwritten notes already record that increase, confirming the current level prevents the model from applying it twice.

The review also found that explanations and warnings in chat lost detail in the saved files. For example, the verification report identified the stale ZIP but left readers to infer whether the new skill was ready to release. A useful report should state what players can install, which checks ran against that package and what remains unverified.

## Limits of the experiment

The experiment shows why a reviewer should compare the player’s request with the plan, the resulting behavior and the installed package separately. The model and transfer method changed together, so the results cannot isolate the effect of the *Offline Recurrence*-inspired approach.

[Initial context transfer findings](initial_context_transfer_findings.md) · [Roadmap fragility findings](roadmap-fragility-findings.md) · [Methodology and timeline](methodology-and-timeline.md) · [Release evidence](automated-verification.md) · [Current roadmap](../../ROADMAP.md)
