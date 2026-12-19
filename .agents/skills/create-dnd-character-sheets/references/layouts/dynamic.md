# Dynamic Classic and Modern

## Template

Fill the [selected base](modern.md) first. In the layout spec set `"template": "dynamic"` and set `base` to `classic` or `modern`. Use `Appendix Template Dynamic v2.pdf` with the default `"spell_layout": "flow"`. The [blank download](../export/blank-sheets.md) uses v1 with one page per level. Use `"spell_layout": "pages"` only when that older design is requested.

## Fields and pages

Use the [current Character Abilities document](../extended-character-sheet.md#prepare-the-appendix). After the base, place Character Abilities first, followed by spell pages, then Full Backstory and Sources.

### Character Abilities

On the first `abilities` page, set each section’s `box` key. The renderer sizes all four editable panels to the content and keeps unused boxes editable.

| Box | Placement | Content |
| --- | --- | --- |
| `racial` | Upper left | Species name on the first line, then traits |
| `background` | Below racial abilities | Background features and granted bonuses |
| `class` | Right | Class and subclass features |
| `feats` | Full width at the bottom | Feats and magic items |

Move entries that overflow to sections without a `box` key. The renderer places these on continuation pages. Set `column` for manually placed sections.

### Backstory and Sources

Put only Full Backstory and Sources on the final `text` page so they fill the template’s last page. Omit the backstory section and its box when the player has supplied none. Keep the complete story separate from background features.

## Spells

Apply the [shared appendix and detailed spell instructions](../export/appendix.md). Omit spell pages when there are neither spells nor slot pools.

Use a `spells` page with a running header for name, class, level and edition. Supply `stats` with casting ability, save DC and attack bonus. Start with Cantrips, then add one `Level N Spells` section per level with spells or slots. List prepared spells before unprepared spells within each level. Supply `spell_names` and complete text. Each spell gets a bold editable name and a separate description field.

Flow the full **Detailed Spells – Level N** header directly after the previous level. Keep whole entries together and repeat the level header with **(continued)** on subsequent pages.

## Trackers

Keep base fields interactive. On the first panel for each leveled group, use `slots` for one editable **Slots Total** and **Slots Expended** pair. Count free castings at their level. Keep recorded expenditure, use zero for a fresh character and leave unknown counts blank and editable. Leave the pair blank when the level has no slots of its own. Give Pact Magic its own pair at the pact slot level.

## Checks

[Render the appendix](../export/appendix.md#render-extended-and-dynamic-pdfs) and reopen the merged PDF. Compare names, level headers and full text with the approved source, including higher-level and cantrip scaling. Check section breaks for clipping and verify that edits persist independently in each tracker, spell and base field. Run the [final checks](../export/core.md#check-font-consistency-on-completed-exports) and deliver the PDF and [Word abilities](word.md).
