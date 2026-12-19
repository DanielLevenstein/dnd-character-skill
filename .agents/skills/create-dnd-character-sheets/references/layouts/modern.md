# Classic and Modern base PDFs

## Template

Use `dnd-5e-2024-character-sheet-fillable.pdf` for Modern and `dnd-5e-2014-character-sheet-fillable.pdf` for Classic. Deliver the filled PDF alone for Default.

## Fields and pages

Always include Classic template page 1. Treat page 2 (character background, appearance, allies, extra features, and treasure) and page 3 (spellcasting) as independently optional.

- Include page 2 when the character has confirmed background-page content such as backstory, appearance, allies, additional features, or treasure or when the player requests the page. Keep the mechanical Background selection on page 1. A separately rendered Full Backstory remains optional and follows the appendix workflow.
- Include page 3 when the character has any spells (including cantrips or spells granted by species, feats, or items), spell slots, or a recorded spellcasting feature, or when the player requests the page. Omit it by default for a character with no applicable spellcasting. Omit dedicated appendix spell pages when there are no applicable spells or slots.
- Select by original template page number before filling and merging. Preserve the full blank download, rebuild the output form index after any removal or merge, and use the actual retained page count for appendix numbering. Verify that every retained field still renders and remains editable. Modern page 2 carries multiple shared character sections and stays in the export.

## Spells

Modern shows cantrips and prepared spells only. Classic shows all spells with prepared circles filled only for prepared spells.

## Trackers

Check HP and coins again after appending pages. Keep editable controls independent.

## Checks

Fill the native widgets and verify their visible values on every base page before delivering a PDF. Apply the same check after merging an appendix. On Classic, check the skill and saving throw proficiency circles, prepared-spell circles, weapon rows, and backstory. Match checkbox states to the widget's on-state. Verify that marked circles fill as circles and marked Modern diamonds fill as diamonds. Start with each Classic widget’s stored font size. Check saving throws, skill modifiers, Hit Dice, weapon damage, and personality text for clipped characters and hidden lines. Reduce the field font size as needed and verify that the full value fits without scrolling. Preserve the character's rules edition when using the Classic layout.

For a PDF with the bundled Classic base, run `python3 scripts/normalize_classic_fields.py FILLED.pdf FINAL.pdf` (script path relative to this skill) after filling and merging. This restores the Classic size limits, removes input borders added by the PDF editor, and registers the page widgets in the final PDF form index. Use that final PDF for delivery. Verify all 18 skill modifiers and Passive Wisdom against the saved values.

Run [final checks](../export/core.md#check-font-consistency-on-completed-exports).
