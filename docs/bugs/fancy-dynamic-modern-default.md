# Model asks for a base when Fancy or Dynamic should default to Modern

**Open · Template selection · December 20, 2026**

The model lost the instruction to default to Modern when a player selects
**Fancy** or **Dynamic** without specifying a base. In New Light's live test,
the player had to answer an extra question before the export could start.
Fancy was observed directly. Dynamic needs the same regression coverage.

## Reproduce with New Light

1. Start with New Light's standalone New Year New Life sheet. It has no Classic or Modern base to carry forward.
2. Ask to skip to template selection.
3. Reply **Fancy**.

## Observed conversation

After reloading the working tree on `feature/new-year`, the model showed the
Current menu. The player selected Fancy directly from the Other row, without
opening the second menu. The following excerpt captures the extra turn.

> **Player** — Fancy
>
> **Model** — Which Fancy variant would you like?
>
> Classic — 2014 character sheet with an editable decorative appendix.
>
> Modern — 2024 character sheet with an editable decorative appendix.
>
> Both include detailed character abilities and spell descriptions.

The model waited for **Modern**. It should have recorded `Fancy Modern` and continued directly.
Repeat from the same starting state with **Dynamic** and expect `Dynamic Modern`.

## Instruction gap

The [template selection rules](../../.agents/skills/create-dnd-character-sheets/references/sheet-export.md#template-selection)
still mention Modern for a new bundled export. They also tell the model to
preserve an existing base. They do not explicitly resolve a switch from a
standalone holiday sheet to Fancy or Dynamic. The general default was present
in both `251036b` and `179093a`. The live test establishes a behavioral
regression but does not identify a commit that removed wording.

## Acceptance criteria

| Starting point | Player reply | Expected layout |
|---|---|---|
| New character or standalone holiday sheet | Fancy | Fancy Modern |
| New character or standalone holiday sheet | Dynamic | Dynamic Modern |
| Any sheet | Fancy Classic | Fancy Classic |
| Any sheet | Dynamic Classic | Dynamic Classic |
| Existing Classic base | Dynamic | Dynamic Classic |
| Existing Modern base | Fancy | Fancy Modern |

Test the player-facing conversation and recorded layout together. For each
case, skip the Classic-or-Modern question and any redundant confirmation.
Preserve the requested appendix style, character data and rules edition.
When the character is ready, generate the selected sheet in the same turn.
