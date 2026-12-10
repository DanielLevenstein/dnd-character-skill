# Dynamic spell pages

Use the spell blocks in `Appendix Template Dynamic v2.pdf` as the reference for the casting statistics, level groups, and **Slots Total** and **Slots Expended** controls. The same pages serve both bases. Lay out the detailed spell pages with `scripts/layout_appendix.py` (a `spells` page with `stats`, one section per level, and `slots` on leveled sections). Insert these pages after Character Abilities and before any Full Backstory.

## Template

`Appendix Template Dynamic v1.pdf` has one fillable page per spell level (Cantrips to Level 3), each with the full **DETAILED SPELLS - LEVEL N** header, and a Backstory and Sources page last. Write one section per level, headed `Cantrips` or `Level N Spells`, in one `spells` page; the renderer lays them out (see **Export layout** below) and gives each spell its own bold name field and description field. Give `slots` when a count is known; otherwise the slot fields stay blank and editable, including for a level with no slots of its own (for example a Warlock's Level 1 spells cast with higher-level Pact Magic slots).

**Export layout:** exports use the v2 Dynamic layout (`Appendix Template Dynamic v2.pdf`): each spell level's full header starts directly below the last spell of the previous level, with the space between spell levels compressed. This is `layout_appendix.py`'s default (`"spell_layout": "flow"`); `"spell_layout": "pages"` fills the v1 page-per-level template instead. The v1 template above is the blank standalone download.

## Content

Work from the verified notes. Put the character name, class, level, and edition in a running header, then the spellcasting ability, save DC, and attack bonus. Give each level with recorded spells or slots its own panel, starting with cantrips, with every spell's complete text. Every leveled spell level gets one editable **Slots Total** and **Slots Expended** pair on its first panel; free once-per-rest castings count as slots of their level. Preserve recorded expenditure, use 0 on a fresh sheet, and leave an unknown existing count unset. For Pact Magic, add a separate pact slot pair in the panel matching its slot level.

Reopen the merged export. Verify all spell names, headings, and spell paragraphs against the source, including higher-level and cantrip-scaling text. Check for clipping at section breaks. Confirm every slot tracker renders its saved value and can be edited independently of the other trackers and the base sheet. When neither spell entries nor slot pools apply, omit the Dynamic spell pages.
