# Character Creator — Requirements extraction v2

14 December 2026 · Priority review of [experiment/character-consistency-v1](https://github.com/DanielLevenstein/dnd-character-skill/tree/experiment/character-consistency-v1) at `8f54e70fbb163615e1af70a11e49eb9c7021a380`

**Recommendation — keep the safeguards and correct the versioning regression before adopting the branch.** A player must be able to reject a draft without changing the current sheet. The next priority is preserving the actual character when records disagree. Extra pages cannot recover a lost original or undo a second level-up.

## 1. Evidence and decision authority

- [v0](requirements-extraction-v0.md) records the written v0.2.0 baseline at `092a694`. Its R numbers identify instructions, including details v1 leaves to the original design.
- [v1](requirements-extraction-v1.md) records player requirements and decisions. The available text ends mid-sentence in §3.2. No missing continuation is assumed.
- [Extraction prompt](requirements-extraction-prompt.md) supplies the evidence labels. Explicit user decisions and later clarifications govern conflicts. Implementation changes and model summaries cannot independently supersede them.
- [Incident analysis](../bugs/v0.2.2_patch_RCA.md) describes the December 13 failure using earlier snapshots. Its proposed fixes are proposals. The v0.2.2 emergency patch addressed chat and fresh-folder coverage. It did not establish safe upload handling.
- [Changes v1](https://github.com/DanielLevenstein/dnd-character-skill/blob/350f3f7f65f8afaf38b84f5e291fe24ebca80f9e/docs/changes/changes-v1.md) T1–T7 summarizes an earlier develop snapshot. The branch’s [CHANGE_LIST.md](https://github.com/DanielLevenstein/dnd-character-skill/blob/8f54e70fbb163615e1af70a11e49eb9c7021a380/CHANGE_LIST.md) records the changes and identifies specific Daniel decisions. The work labeled uncommitted there is now committed on the experiment branch. The distribution tree is unchanged from a51427f. A source commit does not establish packaged behavior.
- The rankings and acceptance checks below are **PROPOSALS** based on potential loss, observed failures, explicit decisions and dependencies. P0 blocks adoption, P1 covers the next functional work, P2 covers enhancements and P3 records explicit deferral.

## 2. P0 — Protect player work and character continuity

### 1. Restore drafts and a single current final

**DECISION** — v1 §2.12 retains “storing drafts in the drafts folder and then keeping a single downloaded file for the final sheet.” **CLARIFICATION** — During this review Daniel rejected attribution of the opposite decision to him. The SUPERSEDED label in T1 is unsupported. The incident report’s numbered-only proposal became branch behavior without establishing approval.

| Event | Required behavior | Branch disposition |
| --- | --- | --- |
| New character before export | Maintain one working notes file and hidden companion. Keep notes separate from sheets. | Restore v0 R16–R18. Remove mandatory numbered output per answer. |
| First export or revision | Preserve immutable numbered snapshots in the corresponding drafts/ folder. Increment the highest matching stem and extension, including the Extended abilities-version exception. | Reuse collision checks. Remove flat numbering as the sole publication model. |
| Open an existing character | Reread inputs, current copy and latest draft. Preserve direct edits. Resume proposals on request. If current is absent, use the latest draft as a working fallback without treating it as approved. | Highest number identifies the newest draft only. Preserve legacy files and locations. |
| Approve or reject | Present the exact candidate. Maintain one current final per requested deliverable. Recheck intervening edits and safely promote the approved copy. Retain earlier snapshots. Rejection leaves current untouched. | Replace only the managed current output under the approved workflow. Never replace a player source or historical version. |
| Publish to Drive | Require approval of that exact version, preserve folder structure and retain approved local output on failure. Report failure. | Keep the publication safeguard. A correction requires fresh approval. |

**Boundary** — v0 permits a first local copy unless drafts-only was requested. V1 requires presenting final output for approval and explicitly gates Drive upload. Local generation grants no permission to publish externally. The exact handling of a pre-existing managed Drive final versus a linked player original needs clarification before any remote replacement.

**Acceptance check** — With approved A and newer draft B, reopen A, reject B, create C without reusing B’s number, and edit A directly before promotion. Reconcile the edit and obtain approval for the changed candidate. Simulate failed upload. Verify intact history, one current local final and no unauthorized remote change.

### 2. Enforce immutable inputs in every environment

**REQUIREMENT** — v0 R15–R19, v1 §§2.12, 3.1–3.2, incident §§1–3 and 7, T1. Keep the patch across hosted chat, empty folders, Codex and Claude Code. Store uploads verbatim under input/uploads/ before processing. Stop on backup failure. Read from the protected copy, work separately under output/ and leave roots, linked originals and backups untouched. Keep JSON hidden. Move writable rules and caches out of input/.

**DISCOVERY** — The branch guard checks protected directories and collisions. It does not by itself enforce an output-only destination. Calculation, notes revision and blank generation use `allow_existing=True` in some paths. Review these exceptions by file role. A working companion and an approved snapshot require different protections.

**Acceptance check** — Exercise every writer with identical upload names, a failed copy, a player-controlled root file, a protected backup and an existing draft. Compare original bytes and paths before and after. Repeat in chat and a fresh project. The nine reported helper tests alone cannot establish this workflow.

### 3. Reconcile existing characters before progression

**REQUIREMENT** — v0 R2–R10 and R15–R16, v1 §§2.2–2.5 and 2.10–2.11, incident §§4–5, T2–T3. Separate character facts, layout, prior versions and supporting references. Ask about unclear roles. A photo may be current while an older document defines style. The player decides which differences matter. Never force physical and digital records into agreement.

Read all pages, margins, corrections, strikeouts and misplaced entries. Record each item and location. Keep clear choices, clarify ambiguous ones and offer options only for genuinely open choices. Confirm apparent prior advancement before applying benefits. Preserve live trackers. Show old value, proposed value, source, unchanged values and each annotation’s destination before saving.

**Acceptance check — Gaston**. Use the branch’s manual case at `tests/fixtures/existing_sheets/Gaston-level-up.md`. The original photo is absent, so a transcript test cannot establish visual recognition.

- Printed level 7, “Level up” and +8 HP warrant confirmation of level 8. Confirm maximum and current HP separately. Apply benefits once. Preserve remaining Hit Dice and slots.
- Keep Staggering Smite, account for crossed-out Blight and ask about the unclear Hunger of Hadar annotation by location. Preserve the existing skill and Love Bites. Considering Wisdom does not authorize an increase.
- Preserve the supplied spelling of the unidentified entry. V1 says “Psionic Whips” in equipment while the fixture says “Psyonic whips” under Languages. Resolve against the actual record or player. Do not invent its origin or mechanics.

## 3. P1 — Complete maintenance without disrupting creation

| Rank and evidence | Change to retain or correct | Acceptance check |
| --- | --- | --- |
| 4. Document fidelity · v0 R12–R15, v1 §§2.4–2.7, incident §6, T1/T5 | Preserve existing Word structure and styling in a copy. Use bundled templates when appropriate. Keep Extended Word preservation distinct from restructuring notes into Dynamic. Support third-party PDFs and custom appendices. | For Gaston retain page one and add Classic page two only. Compare Word styles, tables and order. Verify editable fields after reopening. Ask before substitution. |
| 5. Source verification · v0 R5–R11, v1 §§1.2, 2.9–2.11, T3/T7 | Keep static default references and edition-specific retrieval. Ask before using third-party rulebooks. Search beyond the API, including approved homebrew and web discovery. Verify original text and preserve unresolved entries. | A failed Love Bites lookup triggers further search. Missing sources leave mechanics pending. Trace feat grants, score increases, equipment and temporary effects separately. Recalculate only confirmed effects. |
| 6. Creation regression coverage · v0 R1–R14 and R19–R20, v1 §§1.1, 2.1 and 2.7, T4–T5 | Preserve the working K&C dialogue, player delegation limits, edition defaults, spell states, complete sourced appendix text, first-draft review and whole-layout selection. | Run a fresh build and a maintenance case separately. No update-only prompts or automatic Fancy-to-Dynamic switch during creation. Check blanks, trackers, overflow and editability. |

## 4. P2 and P3 — Scope optional work

- **P2 · DECISION** — T4–T5 and branch change list refine v1 §2.7. Keep six reusable modules for updates. Classic Backstory, Character Abilities, Full Backstory, Fancy spells, Dynamic spells and Equipment & Session Notes. Honor explicit selections. For an unspecified spell module use Fancy if two pages suffice, otherwise Dynamic. Agree on replacements, prevent field collisions and align frames, borders and page sizes. Verify independent fields after merging.
- **P2 · DECISION** — Offer Equipment & Session Notes once when an existing sheet is tight. Append only on yes. Agree before moving entries and leave a cross-reference. Keep notes left, extra equipment right, magic items below and currency on the base. This resolves the proposed combined layout for the branch.
- **P2 · DECISION** — T6 keeps Fancy v4 for character exports. Generate v5 from v4 for blank Fancy downloads only, with the extra page before Full Backstory. Verify both Classic and Modern downloads independently.
- **P3 · CLARIFICATION** — v1 §2.8 explicitly defers separate editable denomination fields to a future app version. Preserve existing amounts now. A new generic currency field on the supplemental page would not satisfy this request.

## 5. Remaining decisions and verification limits

- **UNRESOLVED** — V1 warns that pagination varies. T7 removes all page numbers, while v0’s source instructions allow known pages. Confirm scope before treating a universal citation ban as a user decision. Preserve attribution regardless.
- **UNRESOLVED** — Keep Dynamic minimum areas of one quarter usable page height and 7 pt minimum text limited to updates pending a creation decision. Third-party fallback verification and detailed bonus stacking remain open in v1.
- **DISCOVERY** — [Dynamic Classic](../screenshots/dynamic_model_output1.png), [Dynamic Modern](../screenshots/dynamic_model_output2.png) and [Fancy](../screenshots/fancy_dist.png) show level headers, trackers and column flow. They provide visual comparisons only. They cannot prove field independence, full text or branch rendering.
- **PROPOSAL** — Before release, verify P0 scenarios against the packaged skill as well as source. Rebuild and inspect the ZIP, standalone pages and blank downloads after corrections. No runtime tests or release builds were performed for this review.

## 6. Persistent state for future compression

Preserve the working creation dialogue. Treat maintenance separately. In every environment back up uploads before use, stop on failure and protect originals, roots and backups. Separate content, template and version authority. Keep hidden JSON, separate notes and sheets, numbered drafts and one current final per deliverable. Highest draft is not approval. The flat numbered-only experiment conflicts with Daniel’s decision. Protect direct edits and history. Publish only the exact approved version. Retain local output on Drive failure.

Reconcile handwriting and player decisions before progression. Confirm Gaston’s apparent level 8 once. Preserve trackers, spells, feats, unknown items and formatting. Ask about uncertainty. Verify edition and sources, obtain third-party permission and show sourced changes. Preserve Word and custom layouts. Mix pages only on updates. Offer extra equipment space only when needed and accepted. Fancy v5 is for blanks, v4 for characters. Verify packaged behavior separately.
