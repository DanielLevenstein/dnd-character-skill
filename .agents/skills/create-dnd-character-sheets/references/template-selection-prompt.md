# Template selection

Accept a layout directly from either menu. For a revision, keep the saved layout unless the player requests a change. If several sheets could be meant, ask which one to update.

- If the player has no preference for a new sheet, use Default Modern. Classic or Modern alone selects that Default base.
- For New Year without a design, ask which design. For Extended or Custom without a format, ask Word or PDF.
- If no layout is known, show the title and Current section below verbatim. Show only the Other section when the player asks for more options or selects Other.

Log each layout, output type and custom template name on a **Recorded** line. When selecting or changing a layout, immediately save the same canonical value in Markdown `Current layout:` and JSON `layout`. Keep earlier exports in the log. Verify both working files before [export](sheet-export.md#first-draft). For Fancy and Dynamic, `fill_base_sheet.record_appendix_choice(data, reply)` sets the layout and returns the log line. Keep the rules edition unchanged.

## Fancy and Dynamic

When the player selects Fancy or Dynamic, use the following priority:

1. The explicitly requested base layout.
2. The existing Classic or Modern base layout.
3. Modern.

Proceed directly to export.

## Choose your character sheet

### Current

| Layout        | Variant                 | What you get                                                          |
|---------------|-------------------------|-----------------------------------------------------------------------|
| **Christmas** | Christmas               | Festive sheet with room for your story, gear, and spells              |
| **New Year**  | Midnight Chimes         | Clock faces and brass Art Deco borders                                |
| **New Year**  | Festivals               | Fireworks and shooting stars over a torchlit town                     |
| **New Year**  | New Life                | Mountain sunrise with a light, ink-saving border                      |
| **Other**     | Classic, Modern, Fancy, Dynamic | A fully editable PDF character sheet with one of our selected layouts |

Which layout would you like?

For a custom PDF, upload the blank template.

### Other

| Layout       | Variant           | Appendix | What you get                                    |
|--------------|-------------------|----------|-------------------------------------------------|
| **Default**  | Classic or Modern | None     | Fillable 2014 or 2024 character sheet           |
| **Extended** | Word or PDF       | Editable | Detailed character abilities and spells         |
| **Fancy**    | Classic or Modern | Editable | Base sheet with a decorative appendix           |
| **Dynamic**  | Classic or Modern | Editable | Base sheet with a separate field for each spell |
| **Custom**   | Word or PDF       | None     | Your own character sheet template               |

Which layout would you like?

The Extended layout comes with an editable appendix in Word format.
