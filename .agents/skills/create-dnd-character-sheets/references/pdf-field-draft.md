# PDF field JSON

1. Save Character Notes and Character Abilities in Markdown as usual. Once the character selections and PDF layout are known, save a second, layout-specific draft named `$CHARACTER_NAME Character Sheet - $LAYOUT Fields_N.json` in the hidden `output/character_sheets/drafts/.fields/` directory or in the session’s hidden `character_sheets/drafts/.fields/` directory. Create the directory if needed. Match N to its PDF draft. Preserve existing revisions.
2. For Classic and Modern, generate the keys and seed confirmed structured values from the skill directory:

   ```sh
   python3 scripts/fill_base_sheet.py NOTES.md --field-template FIELDS.json
   ```

   For a supplied custom PDF, inspect its form and create the same JSON structure with the selected layout and a `fields` object keyed by the template's actual field names. Use the JSON when filling the custom PDF. For an appendix with its own editable fields, record the approved entries using the actual field names once available. The Extended appendix takes complete spell and ability entries from the approved notes. Use the summary workflow for fields intended to hold a summary, such as the base sheet’s backstory.
3. Populate blank JSON values only with information supported by the Character Notes Markdown. Put model-written field summaries here, such as a short backstory for a text box, alongside the directly mapped values. Keep the full story in the Markdown. Summarize faithfully and use only confirmed selections or rules derivable from them. Use `null` where the notes provide no relevant information or the control is inapplicable. Use zero and false only for confirmed values. Keep deterministic seeds unchanged. If the player corrects one, revise the notes and regenerate the JSON.
4. For a bundled base, pass the filled JSON to the renderer. The draft may have blanks even among required fields.

   ```sh
   python3 scripts/fill_base_sheet.py NOTES.md BASE.pdf --fields FIELDS.json --blank-json PATH_TO_HIDDEN_FIELDS_DIR/BLANKS.json
   ```

   Produce the requested appendix if applicable, reopen the initial PDF draft, and verify that the available information is visible and editable. Leave unsupported fields empty.
5. Present the draft and apply the [post-render question template](../assets/templates/question_template.md#stage-5-review-the-first-character-sheet). Use the blank report and reopened PDF to distinguish population errors from genuine gaps in the notes. Save the applicable review questions as `$CHARACTER_NAME Questions_v5.md` in `character_notes/` under the project or hosted output root. Save confirmed additions in the notes and create a new JSON/PDF draft pair.

## Generate the next Character Notes draft

From the skill directory, run `python3 scripts/revise_character_notes.py NOTES_V1.md --sheet FIRST.pdf` to prepare the model's review prompt from the current question template, notes, and actual blank controls. Inspect the rendered PDF as described in Stage 5. Supply any confirmed player or DM answers with `--answers ANSWERS.md`. Use these same answers when applying the review.

Follow the prompt and save your response under the hidden `.fields/` directory as JSON with an `updates` object, a `fields` object keyed by actual blank PDF widget names, and a `questions` array. Use the Character Notes keys for supported additions. Preserve confirmed prose, including complete spell text. Correct confirmed conflicts in the notes through the revision workflow before applying additions.

Run `python3 scripts/revise_character_notes.py NOTES_V1.md --sheet FIRST.pdf --review .fields/REVIEW.json --output "character_notes/drafts/Character Notes_2.md"`, substituting the character-specific paths under the output root and the next available draft number. Save outstanding questions in the Stage 5 questions Markdown and ask the player. After receiving answers, review the original notes with those answers and generate a new numbered draft. Rebuild field JSON and render from the resolved notes.

After merging the final PDF, run `python3 scripts/review_inventory.py FINAL.pdf .fields/FIELDS.json LARGE_EMPTY_FIELDS.md .fields/FINAL.review.json`. Save the Markdown report with the character notes. Review every listed box, including appendix widgets absent from the base JSON. Repair rendering errors, ask about unresolved content, and record the player’s explicit skips before closing the review.
