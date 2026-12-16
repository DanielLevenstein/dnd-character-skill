# A marked sheet can already contain the requested level-up

**Design recorded, implementation and live verification open · 2026-12-16**

Gaston’s printed sheet says level 8. The player has already written level 9, 75 HP and new abilities. If the player asks to level up, which changes describe the character today and which changes are they asking us to make?

## What went wrong

The original test took observations straight into an update. A pencil run produced a draft with 67 maximum HP, 47 current HP, 8d8 Hit Dice, both slot levels and the crossed-out rope. A later guard stopped the entire upgrade test on any recognition mismatch. Neither outcome tells us whether the upgrade works with correct input. The earlier run included transcription errors, so an independent rules defect remains unproven. See [recognition evidence](live-level-up-handwriting.md).

## Reproduce the upgrade independently

Run `python3 tests/e2e_level_up.py` from the skill repository. It loads Gaston’s level 8 record and uses `tests/fixtures/existing_sheets/gaston-level-9-marks.json` as a reviewed set of changes. It needs the rules API and runs once regardless of ink or Ollama availability. The offline counterpart is `test_reviewed_changes_export_once_without_vision` in `tests/test_level_up.py`.

Check the record and PDF for level 9, 75 current and maximum HP, 9d8 Hit Dice, two level 5 slots and no level 4 slots. Check Hold Monster, Contact Patron, Gift of the Depths and the replacement rope. Preserve the flask. Wisdom stays 12 and the Love Bites question stays pending. A rules lookup failure leaves the live result unverified.

## Product decision

Every level-up begins with a digital copy of the character as played today. This applies to uploaded digital files, printed sheets, photos and existing notes. The player approves that copy before the model starts advancement. The approved copy remains available separately from the proposed upgrade.

1. Reconcile the sources into a numbered current sheet. Keep uncertain readings, spent resources and current HP distinct from maximum values. Check statistics against the current level and campaign rules.
2. Fill the ability score calculation section from available evidence and the player's answers. Include it in Character Notes when the layout has no space. Identify missing history explicitly. A verified current total can stand even when its history is incomplete.
3. Show conflicting values side by side. For example, “Your sheet shows Stealth +5. Dexterity +3 and proficiency +3 give +6. Is there another modifier, or should I use +6?” Recalculate affected fields and issue a revised copy after corrections.
4. Deliver the current digital sheet and wait for explicit approval of that version. A fresh edit invalidates approval. Only then establish the target and begin a separate upgrade if needed. Approval of the current sheet does not approve the upgraded draft.

For Gaston, if the player approves level 9 and asked to reach level 9, the task ends with the approved copy. If the request was simply “level me up,” ask whether level 10 is intended after approval.

## Acceptance for the player workflow

1. Test clean digital and conflicting handwritten inputs. Deliver the current draft in both cases. Withhold advancement choices, calculations and changes until the player confirms the current state and target level. A recognition score cannot grant approval.
2. Replay the same confirmed changes twice. The level stays 9, the features appear once and the rope is replaced once. An explicit request to advance again starts a separate review.
3. Exercise partial confirmation, conflicts, rejected changes and an unavailable rules service. Preserve the prior sheet and unresolved questions. Show the source of each proposed change.
4. Verify the accepted record and exported sheet agree. Record recognition, reconciliation, progression and export failures separately.

The independent fixture checks cover a single reviewed update. Player confirmation, repeat application and the full transition from a photograph remain open.
