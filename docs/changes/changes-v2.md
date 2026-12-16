# Change List

## [Character consistency v2](https://github.com/DanielLevenstein/dnd-character-skill/tree/experiment/character-consistency-v2)

[Compare `d72cb9c` to `83b60d7`](https://github.com/DanielLevenstein/dnd-character-skill/compare/d72cb9cf033750a372964eed7e6e865774b3a0d9...83b60d7a20a1f124567e4ba4d19103aa86189f02) · [Original tracker test notes](https://github.com/DanielLevenstein/dnd-character-skill/blob/83b60d7a20a1f124567e4ba4d19103aa86189f02/docs/changes/changes-v2.md)

v2 started from `feature/character-consistency` independently of [v1](changes-v1.md).

### 2026-12-14

- **Made HP and coins independently editable** ([`83b60d7`](https://github.com/DanielLevenstein/dnd-character-skill/commit/83b60d7a20a1f124567e4ba4d19103aa86189f02))
  - Added temporary HP and the four missing coin denominations to the Character Notes JSON template. A confirmed zero stays visible. An unknown amount stays blank.
  - Added a custom PDF tool that uses a reviewed field map to split shared trackers. It reopens the result and checks for missing, locked or linked fields and changed values.
  - Required an explicit request before appending Classic page two. Added guidance for preserving Word styles, tables and page layout when editing a copy.
  - Kept maintenance questions out of new-character conversations. Added instructions to confirm conflicting annotations and check whether imported totals already include a bonus.
  - Recorded three passing tracker tests for bundled and synthetic sheets. Gaston’s actual documents and live rules lookups remained open.
