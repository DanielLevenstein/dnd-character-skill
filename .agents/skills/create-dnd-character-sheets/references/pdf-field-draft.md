# PDF field JSON

After the latest answer, refresh the Character Notes companion with the [JSON calculation step](character-data.md#calculate-after-each-answer). The field draft uses those totals.

Run all commands below in a [private temp folder](file-management.md#temporary-files) with copies of the saved Markdown and hidden companion. Use full paths to the scripts. Every key is listed in the [character notes rules](character-notes.md#json-companion). Record the ability scores and saves in Strength, Dexterity, Constitution, Intelligence, Wisdom, Charisma order. Use the Classic sheet's Acrobatics-to-Survival order for skill modifiers. The `saves` string lists zero-based indices of proficient saving throws, such as `"02"` for Strength and Constitution. Store each attack as a row with its name, attack bonus or DC, damage, and notes. For spellcasters, record `casting`, `dc`, `attack`, and `slots` in order from first level upward. Use numeric values for numeric stats and leave unconfirmed values blank.

1. Build a fresh field map for the chosen layout. Pass the exact finalized map to [render_draft](file-management.md#render-a-draft) for permanent storage before review.
2. For Classic and Modern, generate the keys and seed confirmed structured values from the skill directory:

   ```sh
   python3 scripts/fill_base_sheet.py NOTES.md --field-template FIELDS.json
   ```

   For a supplied custom PDF, inspect its form and create the same JSON structure with the selected layout and a `fields` object keyed by the template's actual field names. Use the JSON when filling the custom PDF. For an appendix with its own editable fields, record the approved entries using the actual field names once available. The Extended appendix takes complete spell and ability entries from the approved notes. Use the summary workflow for fields intended to hold a summary, such as the base sheet’s backstory.
3. Edit the generated JSON draft in place. Use the model to summarize existing Markdown sections for blank summary boxes, such as Backstory. Keep the full text in the Markdown. Use confirmed companion data or player-approved entries for mechanical fields and leave unsupported fields as `null`. If the player corrects a mechanical value, update the companion and regenerate the field draft.
4. For a bundled base, pass the filled JSON to the renderer. The draft may have blanks even among required fields.

   ```sh
   python3 scripts/fill_base_sheet.py NOTES.md BASE.pdf --fields FIELDS.json --blank-json BLANKS.json
   ```

   Produce the requested appendix if applicable, reopen the initial PDF draft, and verify that the available information is visible and editable. Compare the blank report with the working pair and frozen map. Correct any missing confirmed values in a fresh numbered render before sharing. Leave unsupported fields empty.
5. [Share the draft](directory_management.md) and apply the [post-render question template](../assets/templates/question_template.md#stage-5-review-the-first-draft). Ask only about remaining genuine gaps. Record the applicable review questions in the running Character Notes under **Questions and Answers**, in the order of importance from Stage 5. Reload the visible sheet and merge player edits into the notes and field data before creating the next JSON/PDF pair.

## Generate the next Character Notes draft

In the temp folder, run `python3 scripts/revise_character_notes.py CURRENT.md --sheet LAST_SHOWN.pdf` to prepare the model's review prompt from the current question template, notes, and actual blank controls. Inspect the rendered PDF as described in Stage 5. Supply any confirmed player or DM answers with `--answers ANSWERS.md`. Use these same answers when applying the review.

Follow the prompt and save your response in the temp folder as JSON with an `updates` object, a `fields` object keyed by actual blank PDF widget names, and a `questions` array. Use the Character Notes keys for supported additions. Preserve confirmed prose, including complete spell text. Correct confirmed conflicts in the notes through the revision workflow before applying additions.

Run `python3 scripts/revise_character_notes.py CURRENT.md --sheet LAST_SHOWN.pdf --review REVIEW.json --output "REVISED.md"`, using private temp paths. Record outstanding questions in the running Character Notes and ask the player. Merge confirmed changes from both scratch files into the working Markdown and hidden JSON before making the next draft. Rebuild field JSON and render from the resolved notes.

After merging the final PDF, run `python3 scripts/review_inventory.py FINAL.pdf FIELDS.json LARGE_EMPTY_FIELDS.md FINAL.review.json`. Save the Markdown report with the character notes. Review every listed box, including appendix widgets absent from the base JSON. Repair rendering errors, ask about unresolved content, and record the player’s explicit skips before closing the review.
