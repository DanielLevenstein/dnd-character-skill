# Update the release process

Proposed design · 19 December 2026 · Measured on `develop` at `f6ab297` (working tree)

**Status:** For review. This document changes no code, test or skill file. It is independent of [skill-file-structure.md](skill-file-structure.md): every proposal here works with the skill's current layout and with any future one.

## Summary

Releasing today means running `python3 release_skill.py`, which tests the templates, builds the ZIP and the blank downloads, and writes them straight into the tracked `dist/` folder. `./run_release_tests.sh` checks a temporary copy first. Version numbers, release notes and tags are kept by hand.

That works, but five gaps make a release harder to trust than it should be:

1. There is no single version number. The tags say v0.3.0, `plugin.json` says 0.1.0, and the ZIP carries none.
2. Packaging picks files with a fixed glob, and the check that verifies the ZIP uses the same glob. A file the glob misses is dropped from the ZIP and the check still passes.
3. One download, `Holiday-Christmas-Sheet.pdf`, was added to `dist/templates/` by hand. The release neither builds nor checks it.
4. Nothing records which checks a release passed. The live model tests are optional and their result is not tied to the release.
5. Legacy templates and example PDFs ship in every ZIP with no record of why. Daniel wants to keep them for now, so the process should make that an explicit, reversible choice rather than an accident of the glob.

The proposal: a small release manifest that names the version and every file that ships, one command with a check mode and a publish mode, a release record that lists what passed, and an install script for manual testing. No template is removed.

## How a release works today

| Step | Command | What it does |
| --- | --- | --- |
| Check a candidate | `./run_release_tests.sh` | Runs `release_skill.py` into a temporary folder, compares every ZIP entry with source, checks six blank PDFs and two Word downloads, then runs Bob's PDF versioning test, the unit suite, fixture population and preset field questions against the extracted skill |
| Publish | `python3 release_skill.py` | Runs template, distribution, Word font, PDF font, caption and Rambling Ranger tests, then replaces `dist/create-dnd-character-sheets.zip` and the files in `dist/templates/` |
| Live checks | `./run_e2e_tests.sh --live`, `./run_live_model_tests.sh` | Optional. Not linked to the release |
| Notes | Edit `RELEASE.md` | Written by hand from memory and `CHANGELOG.md` |
| Version | `git tag vX.Y.Z` | By hand. `plugin.json` is not updated |

### Findings

| # | Finding | Where | Effect |
| --- | --- | --- | --- |
| F1 | Packaging takes only top-level files of `assets/examples`, `assets/templates`, `references` and `scripts`, with suffixes `.md .json .pdf .docx .py` | `release_skill.py`, `package_skill` | A file in a subfolder, or with another suffix, is silently left out |
| F2 | The ZIP check rebuilds its expected list with the same rule | `tests/offline_release.py`, `verify_candidate` | F1 can never fail the check |
| F3 | `Holiday-Christmas-Sheet.pdf` is in `dist/templates/` but is not generated, copied or verified by the release | commit `31d4fcd` | It can go stale when the Christmas template changes. The docstring still says "eight" downloads; there are nine |
| F4 | `plugin.json` version is 0.1.0; latest tag is v0.3.0; the ZIP has no version | `plugin.json`, tags | A player or tester cannot tell which skill they installed |
| F5 | Publish writes into tracked `dist/` on whatever branch is checked out | `release_skill.py` | Every rebuild on `develop` adds a 2.4 MB binary diff, and `dist/` on `develop` may not match any tag |
| F6 | The ZIP is not reproducible: entry timestamps come from the file system | `ZipFile.write` | Two builds of the same source differ byte for byte, so `git` always sees a change |
| F7 | No record of which tests a published ZIP passed | — | "Release remains on hold" decisions live only in the changelog prose |
| F8 | `CLAUDE.md` says to install the latest skill from `dist/` before manual testing, but there is no install command | `CLAUDE.md` | Each tester unzips by hand, into different places |
| F9 | Legacy templates (Character Notes v0–v2, Extended v1, Dynamic v0, Fancy v2) and four example PDFs (2.2 MB) ship because the glob catches them | `assets/` | About half the package; kept by accident rather than by decision |

## Proposals

### 1. A release manifest

Add `release.json` at the repository root. It is the one place that says what a release contains:

```json
{
  "version": "0.4.0",
  "skill": ".agents/skills/create-dnd-character-sheets",
  "package": {
    "core":     ["SKILL.md", "references/**", "scripts/*.py", "assets/templates/*"],
    "legacy":   ["assets/templates/Character Notes Template v0.docx", "…"],
    "examples": ["assets/examples/*"],
    "exclude":  ["**/__pycache__/**", "**/.*", "**/~$*"]
  },
  "ship": ["core", "legacy", "examples"],
  "downloads": [
    {"name": "Classic-Default-Sheet.pdf", "from": "generate"},
    {"name": "Holiday-Christmas-Sheet.pdf", "from": "assets/templates/Character Template Christmas v1.pdf"},
    {"name": "Extended-Character-Notes.docx", "from": "assets/templates/Character Notes Template v3.docx"}
  ]
}
```

- **Groups, not a glob.** Files are listed by group. `**` patterns cover any future subfolders (fixes F1).
- **Independent check.** The verifier compares the ZIP with `git ls-files` for the skill folder, minus `exclude`. A tracked file that no group claims fails the release with its name (fixes F2). Adding a file to the skill then means deciding which group it belongs to.
- **Every download has a source.** Generated or copied, each download is built and checked by the release (fixes F3).
- **Legacy is a decision, not an accident.** `ship` lists all three groups today, so the ZIP keeps every legacy template and example. Dropping or splitting them later is a one-line change Daniel makes when he is ready (F9). Nothing is removed by this proposal.

### 2. One version number

- `release.json` holds the version.
- The release writes it into the ZIP as `create-dnd-character-sheets/VERSION` and updates `plugin.json` to match (fixes F4).
- Publish refuses to run if the tag `vX.Y.Z` already exists, or if `CHANGELOG.md` has no entry mentioning the version.
- Use semantic versions: a new template or layout is a minor bump; fixes to rules, wording or scripts are a patch.

### 3. One command, two modes

```bash
python3 release_skill.py --check      # build into a temp folder and run the full offline suite
python3 release_skill.py --publish    # same checks, then write dist/ and the release record
```

- `--check` replaces `run_release_tests.sh` as the thing people run; the shell script stays as a thin wrapper so existing habits keep working.
- `--publish` runs everything `--check` runs. It never writes `dist/` unless the whole suite passes (today the offline release suite and the publish tests are separate lists).
- Both print a size report: bytes per group (core, legacy, examples), total Markdown, and the ZIP size. This is information only; it sets no budget.

### 4. A release record

`--publish` writes `dist/release-record.json` next to the ZIP:

| Field | Example |
| --- | --- |
| `version` | `0.4.0` |
| `commit` | `f6ab297` and whether the tree was clean |
| `zip_sha256` | checksum of the ZIP |
| `offline` | each suite with pass or fail and its count |
| `live` | `not run`, or the report path and result of `run_e2e_tests.sh --live` and the local model probe |
| `groups` | which manifest groups shipped and their sizes |

Live checks stay optional to *build*, but the record makes their status visible. Tagging (step 6 below) refuses a record whose `live` is `not run` unless `--allow-no-live` is passed, so skipping them is deliberate (fixes F7).

### 5. Reproducible ZIP

Write entries in sorted order with a fixed timestamp and fixed permissions. The same source then builds the same bytes, so `dist/` only changes in git when the content does (fixes F6). The checksum in the record becomes meaningful.

### 6. Publish only at release time

- Day-to-day work on `develop` uses `--check`, which writes nothing tracked.
- `--publish` runs on a release branch (`release/vX.Y.Z`) cut from `develop`. Its commit holds the new `dist/`, `RELEASE.md` section, `plugin.json` and record, and gets the tag. The branch merges to `main` and back to `develop`.
- `dist/` on `main` then always matches a tag, and `develop` stops collecting binary diffs (fixes F5).

### 7. Release notes from the changelog

`--publish` drafts a new `RELEASE.md` section from the `CHANGELOG.md` entries since the last tag, grouped under the headings `RELEASE.md` already uses (templates, character creation, spells and sheets). Daniel edits the draft before committing. The version table at the top of `RELEASE.md` gets a row added automatically, including the templates column.

### 8. Install for manual testing

Add `install_skill.sh`, which unzips `dist/create-dnd-character-sheets.zip` (or a `--check` candidate) into a chosen skills folder, prints the installed `VERSION`, and refuses to overwrite a newer version without `--force` (fixes F8). `CLAUDE.md`'s "install the latest version from dist" step becomes one command.

## Legacy templates and examples

Daniel's direction is to keep them. Under this design they keep shipping exactly as today. What changes is that they are named:

| Option | ZIP size | When |
| --- | ---: | --- |
| A. Ship everything (proposed default) | ≈ 2.4 MB | Now |
| B. Core ZIP + optional `create-dnd-character-sheets-legacy.zip` with legacy templates and examples | ≈ 1.2 MB + ≈ 1.2 MB | If upload size becomes a problem |
| C. Core ZIP only; legacy files stay in the repository | ≈ 1.2 MB | Only after upgrades no longer need old templates |

Sizes are compressed bytes measured in the current `dist/` ZIP: core 1.18 MB, example PDFs 1.10 MB, legacy templates 0.10 MB. Moving from A to B or C is a change to `ship` in `release.json`, plus a release note. The repository keeps every file in all three options.

## Rollout

| Phase | Change | Risk |
| --- | --- | --- |
| 1 | Add `release.json` with all groups shipped; make packaging and verification read it; verify against `git ls-files` | Low. The ZIP contents should be identical; the check proves it |
| 2 | Build and verify the Christmas download from the manifest; fix the "eight downloads" docstring | Low |
| 3 | `VERSION` file, `plugin.json` sync, reproducible ZIP, size report | Low |
| 4 | `--check` / `--publish` modes and the release record | Low; `run_release_tests.sh` keeps working |
| 5 | `install_skill.sh` | Very low |
| 6 | Release branch flow and drafted release notes | Process change; agree with Daniel first |

Each phase is tested by building a candidate before and after and comparing the ZIP entry list, which must not change unless the phase says so.

## Open questions for Daniel

1. **Version for the next release.** Is the next release 0.4.0 (new versioning features) and should `plugin.json` jump from 0.1.0 to match?
2. **Live gate.** Should tagging require a passing live run, or only require that skipping it is recorded?
3. **`dist/` on `develop`.** Are you happy for `develop` to stop carrying rebuilt downloads between releases, with `dist/` updated only on release branches and `main`?
4. **Christmas download.** Should it be copied from `Character Template Christmas v1.pdf` as is, or generated blank like the other layouts?
5. **Install location.** Where should `install_skill.sh` install by default: `~/.claude/skills/`, the repository's `.agents/skills/`, or ask each time?
