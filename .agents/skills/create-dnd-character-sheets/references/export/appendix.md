# Appendix content

## Shared appendix instructions

Use these instructions for the editable Character Abilities Word appendix and every PDF layout. Edit the appendix content in the Character Abilities Word document.

Omit the character’s general stat block from the appendix. Within each section, include a stat bonus only when a feature in that section directly grants it. List the bonus with the feature that grants it.

Full Backstory is optional. Include it once at the end when the player provides it, including through existing notes. Otherwise, omit its heading and field from the generated appendix.
Keep the Full Backstory separate from Background Features.

## Detailed spells

Bold spell names on the base sheet and in detailed spell entries. Keep the descriptions in regular weight and preserve editable PDF fields. Keep each spell with its full description on one page. For Extended and Dynamic PDF layout specs, put each spell name on its own line and supply those names in the section’s `spell_names` list so the renderer can move a whole entry to the next page.

Include the complete rules text from the approved source, taken from `scripts/dnd_api.py` or the original source as described in [Spell text comes from a source](../rule-lookup.md#spell-text-comes-from-a-source-never-from-memory), in Extended, Fancy, and Dynamic exports. In Extended, also include every approved character ability entry in full. Use continuation pages for both spells and abilities when needed. Start each spell's text with a header line `School | Casting time | Range | Components | Duration`, where the casting time is exactly one of `Action`, `Bonus Action`, `Reaction`, `1 minute`, `10 minutes`, `1 hour`, `8 hours`, `12 hours` or `24 hours`, followed by ` or Ritual` for ritual spells. Never put a trigger or other text in the casting time; the scripts reject any other value. A Reaction spell must have its trigger on the next line as `Trigger: ...`, for example `Trigger: When you are hit by an attack roll.` A Bonus Action spell with a trigger, such as Divine Smite, uses the same line. In Markdown, give each spell its own `Spell level:` field and `Source:` field; never infer a level from a group heading or spell text. Collect citations in the PDF’s **Sources** section, listing shared references once. Keep source attribution out of the spell description fields.

Include a table-ready entry for every spell listed on the sheet, including cantrips. Verify each entry against the approved source for the character’s rule edition. In Character Notes Markdown, give each spell an explicit `Spell level: Cantrip` or `Spell level: <1-9>` line immediately below its heading; never infer a level from a group heading or spell text. Include the complete spell rules text, including all description paragraphs, lists, tables, higher-level effects, and cantrip scaling. Keep headings and spell metadata with their entries. Add the verified entries to the Character Abilities Word source before rendering the PDF. If an approved source is unavailable, identify the spell and ask the player for the rules text or source.

Include printed level, casting time (one of the fixed values above) with any trigger on its own `Trigger:` line, range, valid targets or area, components and any cost or consumption, and duration including concentration. Preserve attacks and saves, success and failure outcomes, damage or healing, conditions, repeat triggers, follow-up actions, and ending or escape rules as applicable. Include ritual availability and preparation or granting-feature restrictions when relevant.

Show the character’s current damage dice, attack bonus or save DC where used, and the effects of any higher slots they can use for that spell. Keep the source’s future-level scaling text. Keep every currently usable choice and its consequences. Use a continuation page when the mechanics need more room.

## Sources

Include a `## Sources` section in the notes, one citation per line: the book (and page, when known) for the species, class and subclass, background, and feats, any DM approval or homebrew ruling, and the SRD attribution notice when spell or rules text comes from the SRD. Use the heading `Sources` exactly; do not put citations under another heading such as "Spell text attribution" (the scripts still read that older heading as part of Sources). Every layout with an appendix prints this section: Fancy in the Sources field at the bottom of the last page, Extended and Dynamic as a final **Sources** section. `fill_base_sheet.sources(note)` returns the combined list, with each spell's `Source:` field added.

## Render Extended and Dynamic PDFs

For Extended and Dynamic only, use the finalized base. Set section order and font sizes. Preserve interactive base and slot fields. Move overflowing sections to the next page or split them between entries or paragraphs. Write each section once, in full, as plain text in the layout spec, then render it with `python3 scripts/layout_appendix.py SPEC.json BASE.pdf FINAL.pdf`. Supply the names in `spell_names` for each spell section. The renderer paginates full spell entries and bolds their names. For other sections, choose the placement and formatting described in the script's docstring.
