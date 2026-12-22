# PDF field JSON

After the latest answer, refresh the Character Notes companion with the [JSON calculation step](character-data.md#calculate-after-each-answer). The field draft uses those totals.

For new notes, copy the blank Markdown template into the notes folder and its [JSON companion](../assets/templates/Character%20Notes%20Template.json) into the notes folder's `.json` subfolder, using the same filename stem as the Markdown. Every key is listed in the [character notes rules](character-notes.md#json-companion). Record the ability scores and saves in Strength, Dexterity, Constitution, Intelligence, Wisdom, Charisma order. Use the Classic sheet's Acrobatics-to-Survival order for skill modifiers. The `saves` string lists zero-based indices of proficient saving throws, such as `"02"` for Strength and Constitution. Store each attack as a row with its name, attack bonus or DC, damage, and notes. For spellcasters, record `casting`, `dc`, `attack`, and `slots` in order from first level upward. Use numeric values for numeric stats and leave unconfirmed values blank.

1. Save Character Notes and Character Abilities in Markdown as usual. Once the character selections and PDF layout are known, save a second, layout-specific draft named `$CHARACTER_NAME Character Sheet - $LAYOUT Fields_N.json` in the hidden `output/character_sheets/drafts/.fields/` directory under the project root. Create the directory if needed. Match N to its PDF draft. Preserve existing revisions.
2. For Classic and Modern, generate the keys and seed confirmed structured values from the skill directory:

   ```sh
   python3 scripts/fill_base_sheet.py NOTES.md --field-template FIELDS.json
   ```

   For a supplied custom PDF, inspect its form and create the same JSON structure with the selected layout and a `fields` object keyed by the template's actual field names. Use the JSON when filling the custom PDF. For an appendix with its own editable fields, record the approved entries using the actual field names once available. The Extended appendix takes complete spell and ability entries from the approved notes. Use the summary workflow for fields intended to hold a summary, such as the base sheet’s backstory.
3. Edit the generated JSON draft in place. Use the model to summarize existing Markdown sections for blank summary boxes, such as Backstory. Keep the full text in the Markdown. Use confirmed companion data or player-approved entries for mechanical fields and leave unsupported fields as `null`. If the player corrects a mechanical value, update the companion and regenerate the field draft.
   Before rendering, read the filled fields as the player will see them. Turn working shorthand into playable text, such as “As a Bonus Action, regain 1d10 + 1 HP.” Keep usage limits and recharge rules. Preserve player quotes and official descriptions verbatim. For seeded fields, make any necessary wording changes in the display text of the notes companion and regenerate the field draft. Keep the original notes and confirmed mechanics intact.
4. For a bundled base, pass the filled JSON to the renderer. The draft may have blanks even among required fields.

   ```sh
   python3 scripts/fill_base_sheet.py NOTES.md BASE.pdf --fields FIELDS.json --blank-json PATH_TO_HIDDEN_FIELDS_DIR/BLANKS.json
   ```

   Produce the requested appendix if applicable, reopen the initial PDF draft, and verify that the available information is visible and editable. Leave unsupported fields empty.
5. Present the draft and apply the [post-render question template](../assets/templates/question_template.md#stage-5-review-the-first-draft). Use the blank report and reopened PDF to distinguish population errors from genuine gaps in the notes. Record the applicable review questions in the running Character Notes under **Questions and Answers**, in the order of importance from Stage 5. Save confirmed additions in the notes and create a new JSON/PDF draft pair.

## Generate the next Character Notes draft

From the skill directory, run `python3 scripts/revise_character_notes.py NOTES_V1.md --sheet FIRST.pdf` to prepare the model's review prompt from the current question template, notes, and actual blank controls. Inspect the rendered PDF as described in Stage 5. Supply any confirmed player or DM answers with `--answers ANSWERS.md`. Use these same answers when applying the review.

Follow the prompt and save your response under the hidden `.fields/` directory as JSON with an `updates` object, a `fields` object keyed by actual blank PDF widget names, and a `questions` array. Use the Character Notes keys for supported additions. Preserve confirmed prose, including complete spell text. Correct confirmed conflicts in the notes through the revision workflow before applying additions.

Run `python3 scripts/revise_character_notes.py NOTES_V1.md --sheet FIRST.pdf --review character_sheets/drafts/.fields/REVIEW.json --output "character_notes/drafts/Character Notes_2.md"`, substituting the character-specific paths under the output root and the next available draft number. Record outstanding questions in the running Character Notes and ask the player. After receiving answers, review the original notes with those answers and generate a new numbered draft. Rebuild field JSON and render from the resolved notes.

After merging the final PDF, run `python3 scripts/review_inventory.py FINAL.pdf .fields/FIELDS.json LARGE_EMPTY_FIELDS.md .fields/FINAL.review.json`. Save the Markdown report with the character notes. Review every listed box, including appendix widgets absent from the base JSON. Repair rendering errors, ask about unresolved content, and record the player’s explicit skips before closing the review.
