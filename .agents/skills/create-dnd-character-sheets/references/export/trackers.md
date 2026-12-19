# PDF editing

### Editable trackers

Every character sheet PDF needs independent editable maximum and temporary HP boxes, even when originally printed or locked. Keep current HP separate. Give every denomination on the sheet its own text field beside its icon. Preserve zero and leave unknown values blank. Check Classic and Modern base pages after appendix assembly.

For a custom PDF, inspect a working copy first. Run [editable_trackers.py](../../scripts/editable_trackers.py) as `python3 scripts/editable_trackers.py WORKING.pdf PLAN.json NEW_DRAFT.pdf` using a new working PDF and a plan in the private temp folder. Map by field name or by a reviewed empty rectangle in unrotated PDF points on the indicated one-based page. Example for a three-coin sheet with a shared currency box and printed temporary HP:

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
