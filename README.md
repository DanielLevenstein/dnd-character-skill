# D&D Character Sheet Skill

Use [Create D&D Character Sheets](.agents/skills/create-dnd-character-sheets/SKILL.md) to create or update character sheets for the 2014 or 2024 fifth-edition ruleset.

## Use in Codex

1. Clone or download this repository, keeping the hidden `.agents/` directory.
2. Open the `dnd-character-skill` checkout as your project in Codex, or start Codex from that directory. Codex discovers the bundled skill in `.agents/skills/` automatically.
3. Invoke `$create-dnd-character-sheets` in your prompt and tell Codex what character to create or update.

## Included Skills

This package includes a copy of the anthropic PDF editing skill to ensure output files don't get corrupted.
Formatting differences may occur between the PDF and Word versions of the same files, but the file text should be the same.  

If importing a full rulebook, I would recommend a document indexing skill as well.
```aiignore
brew install sqlite
npm install @tobilu/qmd
npx skills add tobi/qmd --skill qmd -a codex
```

## Project inputs and outputs

The paths below are relative to whichever project you opened in Codex.

Put any existing character notes in `input/character_notes/`. Generated character sheets go in `output/character_notes/`.

See [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills) for details.

