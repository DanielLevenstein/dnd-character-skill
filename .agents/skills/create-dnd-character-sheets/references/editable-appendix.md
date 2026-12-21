# Fill the Fancy appendix

Use Fancy v4 only for the Fancy Classic and Fancy Modern layouts. Extended and Dynamic PDFs use `scripts/layout_appendix.py` instead. Use the finalized character sheet and latest Character Abilities document as the sources for confirmed content. Read the [template README](../assets/templates/README.md) for shared appendix instructions and use the [file rules](directory_management.md) for draft numbers and downloads.

## Select the PDF

- If the player supplied a merged template, use its base design. The standalone Fancy downloads are available at `dist/templates/Classic-Fancy-Sheet.pdf` and `dist/templates/Modern-Fancy-Sheet.pdf`. Populate the base pages from the finalized sheet. If a merged template has the earlier two-column backstory page and the player wants the full-width layout, use the bundled standalone appendix with the finalized base pages. If the finalized base PDF already has its own edits or custom layout, append the appendix to that PDF instead.
- By default, append the applicable pages from the bundled [Character Template Fancy.v4.pdf](../assets/templates/Character%20Template%20Fancy.v4.pdf) to the finalized Classic or Modern base sheet. Preserve both PDFs’ form fields during the merge and make the appendix footer numbers follow the actual base page count.

## Decide whether to include Character Abilities

For the Modern base layout, compare the filled, rendered base sheet with the Character Abilities source. Omit Fancy v4 template page 1 when the base sheet already shows every applicable class, subclass, and species feature, background benefit, feat, and magic item from that page, including the mechanics needed for play. A clipped entry or a name without its needed rules still needs space on the abilities page. When including the page, use it for the details the base sheet does not cover. For the Classic layout, include the abilities page by default.

Select applicable appendix sections before assembly. For a supplied merged PDF, retain intermediate pages and follow the [final-page review](sheet-export.md#review-full-pages-before-final-pdf-delivery). Number the appendix from the actual base page count. Keep the complete Character Abilities Word source.

## Arrange and populate the form fields

Follow the skill’s [template preservation instructions](sheet-export.md#preserve-the-supplied-template) for the selected appendix. Measure wrapped content using the template’s typography and usable field widths. Adjust section heights and dividers together, and add continuation fields or pages when needed.

- On **Character Abilities**, put race features in **Racial Abilities** and the background name and benefits in the separate **Background** field directly below it. Put class and subclass features in the right field. Use the full-width **Feats & Magic Items** field for feats (including origin feats) and magic items.
- Use Fancy v4 template page 4 for **Full Backstory**, after the spell sections. If it overflows, continue at a paragraph boundary in a full-width editable field on a **Full Backstory (continued)** page. Keep the Sources field at the bottom of the last page only. If only sources apply, use a **References** page and remove the empty backstory box. Omit this page when both sections are empty. Keep background features with Character Abilities.
- Use the full-width **Sources** field below the final backstory text for rulebooks and relevant pages, campaign rulings, and approved homebrew references. Move each spell’s Markdown `Source:` citation here when populating the sheet. List repeated references once and keep the spell text in the detailed spell fields.

Keep the **Detailed Spells** and **Full Backstory** page headings in separate, prefilled single-line text fields. Preserve their typography and placement, and give each continuation heading its own field name. When removing an unused Full Backstory section, remove its heading field as well. Bold every spell name in the Fancy spell fields. Put each spell name on its own line at the start of its entry, fill the appendix, then run `python3 scripts/pdf_spell_names.py FILLED.pdf FINAL.pdf` (add `--spell "Name"` for any spell missing from the base sheet's spell list). Run it again after any later edit to a spell field, and check the rendered page shows the names in bold and the descriptions in regular weight.

Keep each section independently editable with one multiline AcroForm field per section box. Match the widget rectangle to the box interior and regenerate its visible appearance whenever its dimensions or content change. Keep the base sheet and appendix fields interactive in the saved copy.

For each repeated continuation, use `pdf_spell_names.fancy_template_key(widget.field_name)` for page-local lookup of headings, casting information and both columns. Keep the unique PDF names, including numeric suffixes. Clear unused titles and their saved appearances. Reopen the numbered draft and use `is_fancy_column` to check every complete entry once in stored and visible text. Verify each footer and the final sources.

## Lay out Detailed Spells by level

Include the full rules description for every cantrip and prepared spell, the spells in the notes' `### Cantrips` and `### Prepared Spells` groups. Leave unprepared spells, such as the rest of a Wizard's spellbook, out of the Fancy appendix. Use the character’s rules edition and approved sources from the [rule lookup guide](rule-lookup.md). Use the Character Abilities source when it contains the complete entry. If it contains only a name, a first line, or a summary, retrieve the full entry from the approved source and carry it into the Character Abilities source before export. Include every description paragraph, rules table or list, and any higher-level casting or cantrip scaling text. If complete text is unavailable, identify the affected spell and ask the player for its source or text.

1. Group spells by their printed spell level. Label the first group **Cantrips**, then label each populated level in ascending order (**Level 1 Spells**, **Level 2 Spells**, and so on). Skip empty levels. Give each group its own labeled box and multiline field.
2. Replace the starting spell boxes with boxes sized to the wrapped content. See [Bera’s Fancy v3 example](../assets/examples/Bera-Stonewick-Character-Sheet-Fancy.pdf) for a page that carries 1st-level overflow in the left column and 2nd-level spells in the right. Account for the heading, field padding, and spacing between boxes. Place the next box after the preceding box within the template’s column grid. Keep the visual reading order and form tab order aligned with the level order.
3. When a spell level fills the first column, continue it at the top of the second column in its own box labeled with the same level and **(continued)**. Start the next level in the next available space, including the right column beside a lower-level continuation. Move the entire spell entry to the next column or page when it will not fit. If a spell is too tall for an empty column, use a full-width spell page. Use unique field names for every box, including continuations. Place all spell pages before **Full Backstory**.

## Handle overflow on the Character Abilities page

1. Keep racial, class, and subclass abilities together on the first appendix page whenever they fit at a readable size. If a field overflows at the template’s default font size, first remove any stat blocks or values already shown on page one of the main character sheet and summarize the affected entries. Keep the mechanics needed to use each feature, including any bonus the feature grants, its triggers, limits, and recharge. Keep the full details in the Character Abilities source. Adjust section heights within the template’s column grid, then re-render to check the fit.
2. If an abilities or background field still overflows, put complete entries in independently editable fields on a **Character Abilities (continued)** page immediately after the first appendix page. Use section labels that show where each entry continues. Keep these continuation pages before Detailed Spells and Full Backstory.
3. If Feats & Magic Items still overflows, continue it in its own editable field on an abilities continuation page. Break between feats or items where possible.

Render the filled page to check that every entry is visible without scrolling. If a field clips text, redistribute the entries and render again.

## Verify the result

Reopen the exported PDF. Confirm that the base sheet and appendix fields remain editable, that the saved field values match the visible text, and that duplicated pages have independent fields. For each included Detailed Spells or Full Backstory heading, verify that its value can be changed and saved independently of the body fields. Check the rendered pages for clipped or scrolling-only text, correct title placement, sequential appendix footers, and the full confirmed backstory after the spells. Verify that each populated spell level has its own labeled, independently editable box, with separate fields for continuations and no unused template fields left on those pages. Check for an empty column followed by spell entries that could fit there. Compare each Detailed Spells entry against the complete source description and verify that all of its text is visible across the filled pages. Verify that the main sheet’s Backstory field carries the summary when a summary is needed.
