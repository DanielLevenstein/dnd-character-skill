# PDF field JSON

1. Save Character Notes and Character Abilities in Markdown as usual. Once the character selections and PDF layout are known, save a second, layout-specific draft named `$CHARACTER_NAME Character Sheet - $LAYOUT Fields_N.json` in the hidden `output/character_sheets/drafts/.fields/` directory or in a hidden `.fields/` directory alongside hosted PDF drafts. Create the directory if needed. Match N to its PDF draft. Preserve existing revisions.
2. For Classic and Modern, generate the keys and seed confirmed structured values from the skill directory:

   ```sh
   python3 scripts/fill_base_sheet.py NOTES.md --field-template FIELDS.json
   ```

   For a supplied custom PDF, inspect its form and create the same JSON structure with the selected layout and a `fields` object keyed by the template's actual field names. Use the JSON when filling the custom PDF. For an appendix with its own editable fields, record the approved entries using the actual field names once available. The Extended appendix takes complete spell and ability entries from the approved notes. Use the summary workflow for fields intended to hold a summary, such as the base sheet’s backstory.
3. Populate blank JSON values only with information supported by the Character Notes Markdown. Put model-written field summaries here, such as a short backstory for a text box, alongside the directly mapped values. Keep the full story in the Markdown. Summarize faithfully and use only confirmed selections or rules derivable from them. Use `null` where the notes provide no relevant information or the control is inapplicable. Use zero and false only for confirmed values. Keep deterministic seeds unchanged. If the player corrects one, revise the notes and regenerate the JSON.
4. For a bundled base, pass the filled JSON to the renderer. The draft may have blanks even among required fields.

   ```sh
   python3 scripts/fill_base_sheet.py NOTES.md BASE.pdf --fields FIELDS.json --blank-json BLANKS.json
   ```

   Produce the requested appendix if applicable, reopen the initial PDF draft, and verify that the available information is visible and editable. Leave unsupported fields empty.
5. Deliver the draft before asking to fill gaps. Use `BLANKS.json` and the final PDF to list the relevant blank fields in plain language. Group related fields. Omit unused repeat rows, controls for inapplicable features, and intentionally omitted pages. Flag unresolved rules fields separately from optional details. Ask whether the player would like help filling the listed fields. Proceed only with the blanks they select or delegate. Save confirmed additions in the notes and create a new JSON/PDF draft pair.
