# Why the input/output and versioning rules were skipped (2026-12-14)

Checked: the release zip in project files (`dnd-character-skill/dist/create-dnd-character-sheets.zip`, built Dec 8)
and the newest SKILL.md snapshot (`dynamic-spell-headers/src/...`, Dec 10). The Mac was offline, so not the live repo.

## 1. input/ and output/ only apply in a "standalone project", and a fresh folder doesn't look like one
- SKILL.md "Choose the workflow": "In Claude chat or ChatGPT without a standalone project folder, follow the chat
  workflow ... In a local project opened in Claude Code or Codex, use the file management instructions below."
- file-management.md: "When working in the standalone repository, use `dnd-character-skill/` as the project root"
  and "In hosted chat sessions replace `output/` with the session's writable output root."
- chat-workflow.md never mentions `input/` or `output/`; it uses "the session's `character_notes/`" and downloads.
- The zip ships no `input/` or `output/` folders and nothing tells the model to create `input/`.
=> In a fresh folder (or Claude chat / Cowork / ChatGPT) the model has no repo and no folders, so it reasonably
   picks the hosted-chat path, where the folder rules are explicitly switched off.

## 2. The skill never said uploads go into input/
- `input/` is only something to read from ("Read character files from `input/character_notes/`").
- Uploaded character content goes to `output/character_notes/sources/` (standalone) or "the chat session
  workspace" (chat). Templates go to `.templates/`. So rule 1 (uploads stored verbatim in input/) was never written.

## 3. Overwriting is part of the designed workflow
- Versioning workflow step 2-3: save a numbered draft, then "atomically replac[e] the unnumbered path" after approval.
- "Publish first-time outputs directly unless the user asks for drafts only."
- Dec 10 SKILL.md: the running `$NAME Character Notes.md` is "Update[d] in place after each answer" (from the Dec 8
  one-running-notes-file change). That directly conflicts with "never overwrite".
- Nothing covers documents that live outside the folder (Google Drive / Google Docs). An existing Drive doc is
  naturally treated as the "current copy", so "publish" meant replacing it in Drive.
- Approval is pure model judgment; nothing marks which version was approved.

## 4. Source priority puts the old document above the photo with handwriting
- Versioning step 1: "Use the current copy as the editing baseline ... use inputs for facts the saved files do not
  provide." The old Google Doc counts as the current copy, so it wins; the photo (an input) only fills gaps.
  That is a direct path to dropping handwritten spells and skills.
- Upload classification is binary per file (content vs template only). There's no idea of three kinds of
  authority (content / template / version), so a formatting reference can be read as character facts.

## 5. No upgrade / level-up workflow
- The question stages are all new-character creation. There's no step to extract existing choices, preserve them,
  separate "picked now" from "considering", or show a sourced change summary. The model improvised progression.

## 6. Word files aren't tied to a template
- "When generating files, use docx as your output format", and for Custom Word "use it as a layout and style
  reference where possible". "Where possible" lets the model (or a generic docx skill) build a new document from
  extracted text. The deterministic Word renderer was rolled back on Dec 8, so no script fills a .docx template.

## 7. Nothing enforces the rules in code
- Only `fill_base_sheet.py --fields` refuses an existing output path. The other writers save to any path, nothing
  checks a destination against `input/` or an uploaded original, and no helper creates folders or the next version.

## Proposed fix direction (not applied yet)
- One file-handling rule set for every environment: create `input/` and `output/` in the working folder (or the
  session's writable root) on first use; copy each upload verbatim into `input/`; never write inside `input/`.
- Drop "replace the unnumbered current copy": every save is a new versioned file in `output/`; "current" = highest
  version. Running notes file becomes versioned too.
- External docs (Drive): read only; publishing needs explicit approval for that version.
- Source priority for upgrades: newest player-marked record (incl. handwriting) is content authority; old docs are
  template authority unless the player says otherwise.
- Add an "Update an existing character" workflow (reconcile, preserve/clarify/offer, sourced change summary).
- Small script `scripts/safe_paths.py` (copy upload to input/, next free version path, refuse writes into input/),
  used by every writer, plus a test.
