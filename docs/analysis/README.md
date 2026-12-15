# Context Consolidation Experiment

Could a coding agent pick up a D&D Character Creator project from a written summary of earlier conversations and preserve the player’s decisions?

**The roadmap captured priorities that the implementation still missed.** The developer needed only one priority adjustment to the consolidated plan. Yet Code v2 delivered editable HP and currency fields while leaving two higher-priority safeguards incomplete. The skill needed to protect uploaded originals and recognize handwritten level-up changes before applying them a second time.

## How the experiment worked

Claude Code worked from a conversation that included selected ChatGPT screenshots. Two sessions separately extracted requirements from the Claude and original ChatGPT threads. A third model combined the available documents into a prioritized roadmap. Codex used that plan for Code v2. The developer then reviewed individual changes and directed the v3 reconciliation.

## What the review found

- **Transfer.** One requirements document ended mid-sentence at 20,000 characters. The cutoff went unnoticed until after Code v2.
- **Implementation.** Both missed safeguards appeared in the roadmap despite the cutoff. Human review brought them back into v3. A player’s direct edits and rejected changes still required careful reconciliation.
- **Delivery.** All four snapshots contained the same downloadable ZIP. Players installing it would miss the newer file protection and editing tools.

The experiment shows why a reviewer should compare the player’s request with the plan, the resulting behavior and the installed package separately. The model and transfer method changed together, so the results cannot isolate the effect of the *Offline Recurrence*-inspired approach.

[Read the combined experiment report](context-consolidation-experiment.md) · [Detailed results](full-experiment-results.md) · [Release evidence](automated-verification.md) · [Current roadmap](../../ROADMAP.md)
