# Sheet export workflow

Run script commands from the skill directory.

## Reload Templates

Review the latest templates for `Dynamic`, `Extended`, `Character Notes`, and `Fancy` templates
Review the `Character Notes Template.json` and `Character Notes Template.md` files along with the `Appendix Template Extended.pdf` file

Identify what template files correspond to the character sheet you are building. 

## Select Template Export

Ask the user what template they would like to select using the [template selection](#template-selection) table
Use Default Modern if they have no preference. 
Record the answer in the **Character Sheet Format** section of the running notes.
Set the JSON `layout` (record each format separately when there are several).

Record the chosen format in the JSON companion, not in the notes: 
the layout (Default, Extended, Fancy, Dynamic, or Custom) and base design (Classic, Modern, or custom) go in `layout`, 
the output type (PDF or Word) and any custom template name or reference go on a **Recorded** line in the Questions and Answers log. 
Set the JSON `layout` to one of the exact names listed under [Generated files](#generated-files), with the layout first and the base second (`Fancy Classic`). 
The scripts also accept the base-first order used by the blank downloads (`Classic Fancy`) and store it as `Fancy Classic`; they reject any other value. 
If the choice is still open, use `Default Modern` for the first draft and log the open question. 

Update and save the notes and JSON before rendering once the format is resolved, including when it was supplied at the start or resolved by a default. 
If the player requests multiple formats, record each one separately.

When the player changes layout, update the JSON `layout` in the new revision before rendering.
Seed a fresh field JSON for the new layout and name the PDF after the new layout. 
Never reuse the previous layout's field JSON, appendix spec, or draft PDF, even though the character keeps the same name. 
For older notes, recover the existing sheet’s layout when possible.

## Sync JSON and MD files

Reload information from the character notes md file for the character you are building. 

Identify sections you are trying to fill which aren't in your character notes file.
Create a new draft version of the character notes file add any sections to it which aren't present in the original draft.

Keep confirmed prose in the Markdown, including a spell text and full backstory. 
Save each numbered JSON companion in the drafts folder's `.json` subfolder. Keep layout and rules edition separate.

Review md file preview for file readability. 

## Populate Template

Populate your template from the md file applying summarization to fields which don't fit right. 
generate and fill the [PDF field JSON](pdf-field-draft.md) and save the draft as `$CHARACTER_NAME Character Sheet - $LAYOUT_1.pdf` in the drafts directory. 
Fill only what the player has confirmed, the rules derive, or the new-character defaults above set. 

If the template reveals an overlooked decision, leave the affected field blank and offer help afterward. 
Update the running notes first when the player confirms additional character information.
Preview the generated template and inspect how page breaks and section summarization. 

Show the draft to the player before reviewing its empty fields.
For Extended, Fancy, Dynamic, or Custom Word, expand the notes with the complete spell and ability text and prepare **Character Abilities** before rendering. 

For a later export, use the saved format associated with the sheet being regenerated, or the single recorded format for an unqualified export. 
Apply any explicit format override for the current request and record the resulting choice in the new notes' revision.

## Detailed spells

Before export, reconcile any disagreements between the spell lists in the notes and JSON. 
Check names, levels, and preparation against the player's choices. Report warnings from `fill_base_sheet.py` to the player. 
When rules text is unavailable, keep the confirmed name and level on the appropriate sheet and leave three blank lines for the description in the appendix. 
Ask for the missing source and keep the draft marked incomplete. Never invent the description.

Bold spell names on the base sheet and in detailed spell entries. Keep the descriptions in regular weight and preserve editable PDF fields. Keep each spell with its full description on one page. For Extended and Dynamic PDF layout specs, put each spell name on its own line and supply those names in the section’s `spell_names` list so the renderer can move a whole entry to the next page.

For an extended sheet, use the [spell detail instructions](../assets/templates/README.md#detailed-spells) and the [sample spell sections](../assets/examples/README.md). Include the complete rules text from the approved source, taken from `scripts/dnd_api.py` or the original source as described in [Spell text comes from a source](../SKILL.md#spell-text-comes-from-a-source-never-from-memory), in Extended, Fancy, and Dynamic exports. In Extended, also include every approved character ability entry in full. Use continuation pages for both spells and abilities when needed. Start each spell's text with a header line `School | Casting time | Range | Components | Duration`, where the casting time is exactly one of `Action`, `Bonus Action`, `Reaction`, `1 minute`, `10 minutes`, `1 hour`, `8 hours`, `12 hours` or `24 hours`, followed by ` or Ritual` for ritual spells. Never put a trigger or other text in the casting time; the scripts reject any other value. A Reaction spell must have its trigger on the next line as `Trigger: ...`, for example `Trigger: When you are hit by an attack roll.` A Bonus Action spell with a trigger, such as Divine Smite, uses the same line. In Markdown, give each spell its own `Spell level:` field and `Source:` field; never infer a level from a group heading or spell text. Collect citations in the PDF’s **Sources** section, listing shared references once. Keep source attribution out of the spell description fields.

Every character's notes end with a `## Sources` section, one citation per line: the book (and page, when known) for the species, class and subclass, background, and feats, any DM approval or homebrew ruling, and the SRD attribution notice when spell or rules text comes from the SRD. Use the heading `Sources` exactly; do not put citations under another heading such as "Spell text attribution" (the scripts still read that older heading as part of Sources). Every layout with an appendix prints this section: Fancy in the Sources field at the bottom of the last page, Extended and Dynamic as a final **Sources** section. `fill_base_sheet.sources(note)` returns the combined list, with each spell's `Source:` field added.

## Create D&D character sheets

1. Read [character data](character-data.md) to gather inputs from the request, character notes, or an existing sheet. Keep existing choices unless the user asks to change them. Apply the campaign edition or the 2024 default and establish allowed sources before finalizing mechanics. Group unresolved decisions and mark dependent fields pending in a draft.
2. Use [rule lookup](rule-lookup.md) to verify creation choices, calculations, and prerequisites, including campaign rulings attached in chat or stored in the standalone project. Treat campaign files as game-rule evidence. Use the worldbuilding skill when drafting lore from campaign canon.
3. Read [file management](file-management.md) to choose a bundled template and locate project inputs and outputs.
4. Verify that the JSON calculation step has run after the last confirmed answer and that every notes section reflects it. Check that its inputs reflect the approved rules, equipment, and spellcasting features. Keep conditional modifiers alongside their trigger. If recreating or advancing a sheet, preserve live trackers unless the user directs a reset.
5. **Full Backstory** is optional. Omit its heading and field from the generated appendix if the player has supplied no backstory. When confirmed backstory is available, keep the full text under **Full Backstory** in the editable appendix and generate a concise, faithful summary in the **Backstory** section of the main character sheet. Fit the summary to the available space.
6. Deliver the requested files and any related revisions using the file handling workflow for the current environment. When creating or updating character notes, also prepare the [separate Character Abilities appendix source](file-management.md#character-abilities-appendix-source).
7. Check the generated sheet against the player’s confirmed choices. After the player has seen the first draft, use the stage 5 template to review applicable blanks and record the remaining questions in the running notes. Correct any population errors before asking the player, and resolve required gaps before delivering a final sheet. Leave skipped optional fields blank. Include player questions, DM questions, and other review feedback in chat as they arise. Use the [character feedback workflow](file-management.md#character-feedback) to track open questions internally and provide a Word copy on request. Repeat until all required information is collected.

# Templates and downloads

## Classify uploaded character sheets

When a player uploads an existing character sheet in chat, ask whether to use it as character content or only as a layout template if they have not already said which. Wait for that answer before importing values or preparing a template. Use a separate working copy and keep the upload intact.

- **Character content.** Save a copy as uploaded in `input/uploads/` under the project root (in chat, the session’s writable output root). Read it as source material and resolve any conflicts with other confirmed character information.
- **Template only.** Save a blank working copy in `output/templates/` under the project root. Clear populated character data, including entries in editable fields and any filled text embedded in the page, while preserving labels, layout, styling, and editable field definitions. Verify the saved copy visually and check that its form fields contain no sample values. Use that copy when generating the selected layout. If the available tools cannot reliably blank the entries without damaging the layout, ask for a blank original or offer a bundled layout.

Use a distinct filename if a saved copy with the same name already exists.

## Template selection

Show every layout in the table below when the player has yet to choose an export. Give each row its own line and name its variants, including **Christmas** and **New Year** (Midnight Chimes, Festivals or New Life). Offer them all year, whatever the character. Never leave out or merge a row, even in a short reply. Ask about a variant only when it affects delivery and the request has no default variant. For a request that says only “Custom,” ask whether the player wants Word or PDF.

Skip the table and template confirmation when the request or the saved JSON `layout` already identifies the requested layout and variant.


| Layout       | Variants          | Appendix                                  | What you get                                                        |
| ------------ | ----------------- | ----------------------------------------- | ------------------------------------------------------------------- |
| **Default**  | Classic or Modern | None                                      | Fillable official 2014 or 2024 sheet                                |
| **Extended** | Word, PDF         | Standard layout with an editable appendix | Editable Word sheet, or a PDF with an editable appendix             |
| **Fancy**    | Classic or Modern | Fancy layout, editable                    | Base sheet with an editable Fancy appendix                          |
| **Dynamic**  | Classic or Modern | Fillable template, one field per spell    | Base sheet with an editable appendix and a separate field per spell |
| **Christmas** | One design       | None                                      | Fillable three-page holiday sheet (character, story & gear, spells) |
| **New Year** | Midnight Chimes, Festivals or New Life | None                   | Fillable three-page holiday sheet (character, story & gear, spells) |
| **Custom**   | Word or PDF       | None                                      | Your own Word layout, or your uploaded PDF filled in                |

> Which layout would you like me to use?
> If you select a custom PDF template, you have to upload the template you would like me to populate.
> For Custom word templates you can either upload an example character sheet from a previous campaign or edit the generated character doc.

When repopulating, correcting, or regenerating a sheet, preserve its existing Classic, Modern, or custom base and its appendix layout unless the player requests a change. Identify the existing layout from the sheet and its recorded export choice. If they request a different appendix layout and omit the base, carry forward the existing base. If multiple existing variants are plausible, ask which sheet to update. Use Modern only for a new bundled export with no existing or requested base design. The layout choice is independent of the character’s rules edition.

Fancy and Dynamic are separate layouts. Never substitute one for the other.

Christmas, New Year and custom templates are whole sheets: never append an Extended, Fancy, or Dynamic appendix to them (Daniel). Content that doesn't fit stays in the notes, or the player can choose a bundled layout with an appendix instead. Save Christmas as `"layout": "Default Christmas"`; `fill_base_sheet.py` fills it like Classic and Modern, with the same [style rules](template-style.md).

For a New Year sheet, save `"layout": "Custom"` with the template filename in `"template"`, and fill the form fields of a copy of that template. The three designs have the same field names as the Christmas sheet.

- **Fancy** appends pages from `Character Template Fancy.v4.pdf` and fills them with the [Fancy appendix workflow](editable-appendix.md).
- **Dynamic** renders with `scripts/layout_appendix.py` (`"template": "dynamic"`) in the v2 flowing layout (`Appendix Template Dynamic v2.pdf`): Character Abilities, the spell levels one after another, each under its full "Detailed Spells - Level N" header, then Backstory and Sources. Each spell gets its own name and description fields. `Appendix Template Dynamic v1.pdf` (one page per level) is the blank standalone download. Its Character Abilities page borrows the Fancy boxes (Racial Abilities, Background, Class Abilities, Feats & Magic Items) through each section's `box` key. Follow the [Dynamic spell workflow](dynamic-spells.md) for full spell descriptions and editable slot trackers.

Keep any fillable fields on the base sheet in both.

When delivering **Character Abilities.docx**, including for Custom Word, explain that the player can use it on its own in Microsoft Word or customize it, export it as a PDF and append it to a base character sheet.

For Custom Word, follow the [existing document workflow](file-management.md#existing-word-documents) and build a template from the player's example document as described in [Word templates](file-management.md#word-templates), fill a numbered copy of it with the current character's confirmed information, and return it as an editable Character Abilities `.docx`. Keep the example's formatting, section order, tables, terminology, and purpose-specific fields; don't replace them with generic inputs.

The template filenames below are relative to [assets/templates](../assets/templates/). Older template versions are bundled too: when a template has several versions, use the one named below, which is the latest, unless the player asks for an older version. Use `Appendix Template Extended v3.docx` to create Character Abilities when no current abilities document or applicable player-supplied Word template is available.

| Layout              | Downloads                                                  | Template files                                                                                                                                                      |
|---------------------|------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Default Classic** | Classic Character Sheet (PDF)                              | `dnd-5e-2014-character-sheet-fillable.pdf`                                                                                                                          |
| **Default Modern**  | Modern Character Sheet (PDF)                               | `dnd-5e-2024-character-sheet-fillable.pdf`                                                                                                                          |
| **Extended Word**   | Character Notes (Word)                                     | `Character Notes Template v4.docx`; `Appendix Template Extended v3.docx` for the companion abilities source                                                                        |
| **Extended PDF**    | Extended Character Sheet (PDF), Character Abilities (Word) | `dnd-5e-2024-character-sheet-fillable.pdf` for Modern or `dnd-5e-2014-character-sheet-fillable.pdf` for Classic; `Appendix Template Extended.pdf` as the visual reference for the appendix |
| **Fancy Classic**   | Fancy Classic Character Sheet (PDF)                        | `dnd-5e-2014-character-sheet-fillable.pdf`; `Character Template Fancy.v4.pdf` for the appendix;                                                                     |
| **Fancy Modern**    | Fancy Modern Character Sheet (PDF)                         | `dnd-5e-2024-character-sheet-fillable.pdf`; `Character Template Fancy.v4.pdf` for the appendix;                                                                     |
| **Dynamic Classic** / **Dynamic Modern** | Dynamic Character Sheet (PDF), Character Abilities (Word) | Use the selected or existing Modern or Classic base PDF. Render with `layout_appendix.py` in the v2 flowing layout (`Appendix Template Dynamic v2.pdf`). |
| **Custom Word**     | Character Abilities (Word), Character Notes (Word)         | Player-supplied example for Character Abilities if supplied, otherwise `Appendix Template Extended v3.docx`; `Character Notes Template v4.docx` for Character Notes                |
| **Default Christmas** | Christmas Character Sheet (PDF)                          | `Character Template Christmas v1.pdf` (no appendix)                                                                                                                 |
| **Midnight Chimes** | New Year Character Sheet (PDF) | `Character Template New Year Midnight-Chimes.pdf` (no appendix) |
| **New Year Festivals** | New Year Character Sheet (PDF) | `Character Template New Year New-Year-Festivals.pdf` (no appendix) |
| **New Year New Life** | New Year Character Sheet (PDF) | `Character Template New Year New-Year-New-Life.pdf` (no appendix) |
| **Custom PDF**      | Completed character sheet (PDF)                            | Template made from the player's upload by `scripts/sheet_templates.py` (no appendix)                                                                                |

## Select Classic base pages

Always include Classic template page 1. Treat page 2 (character background, appearance, allies, extra features, and treasure) and page 3 (spellcasting) as independently optional.

- Include page 2 when the character has confirmed background-page content such as backstory, appearance, allies, additional features, or treasure or when the player requests the page. Keep the mechanical Background selection on page 1. A separately rendered Full Backstory remains optional and follows the appendix workflow.
- Include page 3 when the character has any spells (including cantrips or spells granted by species, feats, or items), spell slots, or a recorded spellcasting feature, or when the player requests the page. Omit it by default for a character with no applicable spellcasting. Omit dedicated appendix spell pages when there are no applicable spells or slots.
- Select by original template page number before filling and merging. Preserve the full blank download, rebuild the output form index after any removal or merge, and use the actual retained page count for appendix numbering. Verify that every retained field still renders and remains editable. Modern page 2 carries multiple shared character sections and stays in the export.

## Review full pages before final PDF delivery

A wholly empty or redundant page may be omitted from the final PDF if it contains no unique character information, required fields, usable trackers, or continuation content and the player did not request it. Preserve required base pages and intentional page breaks for retained content. Review the rendered pages and editable controls together. After removal, rebuild the form index, fix page numbering where applicable, and reopen the export to verify the remaining content and field editability.

## Handle table overflow

Use 8 pt as the recommended minimum for populated text and 6 pt as the absolute minimum. Preserve the template’s font and column widths. Check each cell independently in every table, including weapons and spells. A wider Notes column still serves as a quick reference. Keep full spell descriptions in the detailed spell section.

When a value would clip, require scrolling, or crowd the row, keep a short cue in the cell. For example, put `Cleave` in the greataxe row and start the explanation with `Greataxe: Cleave.` Use the same name in both places. In Word, use matching footnote markers and add a freeform section immediately below the affected table before the next section. Give it a separate heading and put each marked detail in a normal body paragraph naming the row and column. Preserve the full approved wording. In a fixed PDF use the freeform area below the table when available, or point to a labeled continuation. Verify every reference and its full visible text after saving. If the details cannot fit, report the field and resolve the overflow before delivery.

## Check font consistency on completed exports

Run these checks from the skill folder on the actual saved documents before delivery. Preserve the formatting of player-supplied layouts separately.

- For the bundled Word layouts, run `python3 scripts/check_word_fonts.py --notes "NOTES.docx" --abilities "ABILITIES.docx"`. Omit the flag for a document you did not create. Preserve the source paragraph and run fonts, including the point size on the blank row when adding spell entries.
- For a bundled editable base PDF, run `python3 scripts/check_pdf_fonts.py Modern "SHEET.pdf"` after merging. Use `Classic`, `Christmas`, `Midnight Chimes`, `New Year Festivals` or `New Year New Life` for those bases. Review warnings below 8 pt. A size below 6 pt fails the check. Keep approved text intact.
- Correct unexpected font changes in the working copy and recheck it. These checks complement visual inspection of the rendered pages. If a check cannot run, report what remains unverified.

## Verify the base PDF

Use the [PDF field JSON workflow](pdf-field-draft.md) after the player makes their character selections and the PDF format is selected. Save a separate field JSON for each selected layout and render the first PDF draft from it. Use stage 5 after the player has seen the first draft and follow the [notes revision script workflow](pdf-field-draft.md#generate-the-next-character-notes-draft) to generate revised Markdown from the initial notes and confirmed answers.

Use the filled base for the chosen appendix workflow. For Extended and Dynamic, follow the [extended character sheet workflow](extended-character-sheet.md). Write each section once, in full, as plain text in the layout spec, then render it with `python3 scripts/layout_appendix.py SPEC.json BASE.pdf FINAL.pdf`. Supply the names in `spell_names` for each spell section. The renderer paginates full spell entries and bolds their names. For other sections, choose the placement and formatting described in the script's docstring.

Fill the native widgets and verify their visible values on every base page before delivering a PDF. Apply the same check after merging an appendix. On Classic, check the skill and saving throw proficiency circles, prepared-spell circles, weapon rows, and backstory. Match checkbox states to the widget's on-state. Verify that marked circles fill as circles and marked Modern diamonds fill as diamonds. Start with each Classic widget’s stored font size. Check saving throws, skill modifiers, Hit Dice, weapon damage, and personality text for clipped characters and hidden lines. Reduce the field font size as needed and verify that the full value fits without scrolling. Preserve the character's rules edition when using the Classic layout.

For a PDF with the bundled Classic base, run `python3 scripts/normalize_classic_fields.py FILLED.pdf FINAL.pdf` (script path relative to this skill) after filling and merging. This restores the Classic size limits, removes input borders added by the PDF editor, and registers the page widgets in the final PDF form index. Use that final PDF for delivery. Verify all 18 skill modifiers and Passive Wisdom against the saved values.

Save widget appearance streams with the form values. After refreshing the appearances, disable `NeedAppearances` on the output and avoid PDF save options that merge separate widget appearance dictionaries. Reopen the saved PDF and check that each value renders inside its own field, including after an edit.

## Extended Character Sheet

After finalizing the base sheet, follow the [extended character sheet workflow](extended-character-sheet.md) for any Extended, Fancy, or Dynamic PDF.

### Generated files

For Custom PDF, ask the player to upload the PDF template if they have not provided it. Inspect the supplied sheet before committing to an export. If the player supplies a template in another format, respect its layout and structure where the available tools allow. Use it as a reference for the requested PDF when feasible. Ask before substituting a different template or output format. If you can reliably populate the layout, save the result as a PDF and preserve any existing editable fields. If you cannot complete a usable PDF, explain the limitation and offer a bundled layout.

Render, save, and link the files listed for the selected layout. Prepare any rendering sources the export needs and link individual files when requested. Mention any edition-specific details that do not fit the selected design.

Save named PDFs as `$CHARACTER_NAME Character Sheet - $LAYOUT.pdf`, using `Default Classic`, `Default Modern`, `Extended`, `Dynamic Classic`, `Dynamic Modern`, `Fancy Classic`, `Fancy Modern`, or `Custom` as the suffix. Save every final character sheet, including Word exports, in `output/character_sheets/` under the project root (in chat, the session’s writable output root). Create the directory when needed. If a Word file serves as both a notes source and the requested final character sheet, keep the source in `character_notes/` and deliver the export from `character_sheets/`. Follow the versioning workflow for all saves.

Read the [template instructions](../assets/templates/README.md) before rendering. Use `Character Notes Template v4.docx` for the Word notes, `Appendix Template Extended.pdf` as the visual reference for Extended, and `Character Template Fancy.v4.pdf` for Fancy. For an extended PDF, use the finalized base sheet and current Character Abilities document. Follow the [extended PDF workflow](extended-character-sheet.md) for rendering and versioning.

### Editable trackers

Every character sheet PDF needs independent editable maximum and temporary HP boxes, even when originally printed or locked. Keep current HP separate. Give every denomination on the sheet its own text field beside its icon. Preserve zero and leave unknown values blank. Check Classic and Modern base pages after appendix assembly.

For a custom PDF, inspect a working copy first. Run [editable_trackers.py](../scripts/editable_trackers.py) as `python3 scripts/editable_trackers.py WORKING.pdf PLAN.json NEW_DRAFT.pdf` using a fresh numbered output and a hidden plan. Map by field name or by a reviewed empty rectangle in unrotated PDF points on the indicated one-based page. Example for a three-coin sheet with a shared currency box and printed temporary HP:

```json
{
  "page": 1,
  "fields": {
    "hit_points_max": {"name": "Maximum"},
    "hit_points_temporary": {"rect": [90,30,140,55], "value": 3, "background": [1,1,1]},
    "coins_gp": {"rect": [10,80,60,110], "value": 145},
    "coins_sp": {"rect": [70,80,120,110], "value": 8},
    "coins_cp": {"rect": [130,80,180,110], "value": 2}
  },
  "shared_coins": {"name": "Money", "original": "145 GP 8 SP 2 CP"}
}
```

Use the actual values and geometry. Include coins_ep and coins_pp where present. Omit shared_coins unless splitting a reviewed shared box. Use an opaque matching RGB background only inside a printed value area. This masks visible marks and leaves the underlying source content intact. Never cover labels or artwork. For differently arranged pages or complex backgrounds, prepare the fields with PDF tools and run the same checks. Ask before changing layout if no safe space exists.

Only on an explicit request to append Classic page two to an existing sheet, set `append_classic_backstory` to true. Keep page one, populate the new fields from confirmed data, and preserve existing pages. Reopen the saved draft, compare rendered pages, and change each tracker on a disposable copy. Verify distinct edits persist without ghost values, clipped text, lost styling, or linked fields. Resolve failures before delivery.

### Preserve the supplied template

Use the supplied template as the visual base. Preserve its typography, column widths, margins, padding, border styling, and line thickness. For Fancy v4, keep the field dimensions and dividers fixed, edit headings to match the content, and duplicate the matching template page for overflow. For other templates, follow their layout instructions when adjusting section heights and dividers or splitting or merging fields.

Keep one multiline editable field per logical section or continuation box. Recalculate wrapping within the field’s usable width after layout changes. Handle overflow through continuation columns or pages with independent fields.

Verify both the rendered layout and section-level editability before delivery. Do not redesign the template or replace editable content with static text.
