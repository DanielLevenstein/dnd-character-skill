# Modular distributions of the skill

**Status:** Roadmap only, not ready to implement. It lives in `docs/roadmap/` rather than `docs/design/` for that reason, and changes no skill, script, test or release file.\
**Prepared:** 2026-12-19\
**Measured on:** `develop` at `f6ab297` (working tree)\
**Related:** [Release process design](../design/release-process.md) (independent; this document works with or without it)

## Decision already made

The initial release ships **every template file** in one ZIP, as today. Nothing in this document changes that release. It describes where the release system goes next: several distributions of the same skill, each with a different set of templates.

## Why

- **Size.** The ZIP is 2.4 MB. Four example PDFs (2.2 MB uncompressed) and two base sheets (1.1 MB) make up most of it. A player who only wants a Modern sheet still uploads the Christmas sheet and three generations of Word templates.
- **Speed.** A smaller skill gives the model fewer layouts to describe and choose between. This helps the local `qwen2.5:7b` target in [ROADMAP.md](../../ROADMAP.md) most.
- **Seasonal and themed sheets.** Christmas exists and a New Year's sheet is planned. Themed sheets suit add-on releases better than permanent residence in every ZIP.
- **Keeping old templates without making everyone carry them.** Legacy templates stay available for players with older files, without growing the default download.

## Template modules

A module is a set of files that are installed together because they only work together. Every template file belongs to exactly one module.

| Module | Templates | Instructions and scripts that need it | Depends on | Size |
| --- | --- | --- | --- | ---: |
| **core** (always installed) | `dnd-5e-2014-character-sheet-fillable.pdf`, `dnd-5e-2024-character-sheet-fillable.pdf`, `Character Notes Template.md`, `Character Notes Template.json` | `SKILL.md`, `references/character-interview.md`, creation and notes references, `fill_base_sheet.py`, `normalize_classic_fields.py`, `revise_character_notes.py`, `calculate_character_data.py`, `dnd_api.py`, file versioning | — | 1.07 MB |
| **fancy** | `Character Template Fancy.v4.pdf` | `editable-appendix.md`, Fancy parts of `sheet-export.md`, `layout_appendix.py`, `pdf_spell_names.py` | core | 88 KB |
| **dynamic** | `Appendix Template Dynamic v1.pdf`, `Appendix Template Dynamic v2.pdf` | `dynamic-spells.md`, Dynamic parts of `sheet-export.md`, `layout_appendix.py` | core | 115 KB |
| **extended** | `Appendix Template Extended.pdf` | `extended-character-sheet.md`, `layout_appendix.py` | core, dynamic (Extended renders with the v2 flowing layout) | 92 KB |
| **word** | `Character Notes Template v3.docx`, `Appendix Template Extended v2.docx` | Word parts of `sheet-export.md`, `check_word_fonts.py`, `editable_trackers.py` | core | 40 KB |
| **holiday** | `Character Template Christmas v1.pdf` (later: New Year's) | Custom-template parts of `sheet-export.md`, `checkbox_appearances.py`, `check_pdf_fonts.py` | core | 416 KB |
| **legacy** | `Character Notes Template v0–v2.docx`, `Appendix Template Extended v1.docx`, `Appendix Template Dynamic v0.pdf`, `Character Template Fancy.v2.pdf` | Template history in `assets/templates/README.md`; `file-management.md` names Fancy v2 | core | 141 KB |
| **examples** | The four Fancy example sheets | `assets/examples/README.md`, `editable-appendix.md` | fancy | 2.16 MB |

Sizes are uncompressed bytes. Module boundaries come from which scripts and references name each file today. Where a script serves several modules (`layout_appendix.py` renders Fancy, Dynamic and Extended), the script stays in core and checks at run time that the module it needs is installed.

## Distributions

A distribution is a named list of modules. Each one is released as its own complete skill ZIP, so a player installs exactly one.

| Distribution | Modules | Approx. ZIP | For |
| --- | --- | ---: | --- |
| **Full** (initial release) | all | 2.38 MB | Everyone today; the reference build every test runs against |
| **Standard** | core, fancy, dynamic, extended, word | 0.90 MB | Most players once modules exist |
| **Lite** | core | 0.66 MB | Local models, quick character builds, Classic and Modern Default only |
| **Holiday** | core, fancy, holiday | 0.99 MB | Seasonal release |
| **Archive** | core, legacy, word | 0.80 MB | Players upgrading files made with old templates |

ZIP sizes add up the compressed size of each module's entries in the current ZIP, with every reference and script counted in core. Names are placeholders for Daniel to choose.

### One ZIP per distribution, not add-ons

Hosted Claude installs each uploaded ZIP as a separate skill, so a base ZIP plus an add-on ZIP would become two skills that do not see each other's files. Each distribution is therefore a complete, self-contained skill. Local installs could later support add-ons that extract into the same folder, but that is not needed for the first version.

All distributions share the skill name `create-dnd-character-sheets`, so switching distributions replaces the installed skill rather than adding a second one.

## What the skill needs to know

The model must never offer a layout whose template is not installed. Three changes make that work:

1. **A module list in the ZIP.** The release writes `modules.json` at the skill root, listing the distribution name, version and installed modules. Scripts and instructions read it instead of assuming every template is present.
2. **Layout choice reads the module list.** The template-selection step offers only installed layouts. If the player asks for one that is missing ("Can I get the Christmas sheet?"), the model says which distribution includes it, in plain language, and offers the closest installed layout.
3. **Scripts fail clearly.** A script asked to render a missing layout exits with one line naming the module and distribution that provide it, not a missing-file traceback.

### Instructions per module

Instructions that only serve one module ship only with it. A Lite ZIP should not contain Fancy appendix instructions it can never use, because the model would still read them. This works best once instructions are split by layout (see the [skill file structure proposal](../design/skill-file-structure.md)), but it does not depend on that: until then, every distribution can ship all references, and only templates differ.

`SKILL.md` stays identical across distributions. Anything that varies lives in `modules.json` or a module's own files, so there is one entry point to test.

### Upgrades from older files

When a player uploads a sheet or notes file made with a template that is not installed (for example Character Notes v1), the skill still reads it as data. It needs the legacy template only to reproduce the old layout exactly. In that case the model offers to continue in the current template or names the Archive distribution. This is the main reason the legacy module is kept rather than deleted.

## Release system changes

| Area | Change |
| --- | --- |
| Definition | One file in the repository lists modules (files and dependencies) and distributions (module lists). Adding a template means adding it to a module |
| Build | The release builds every distribution in one run: `create-dnd-character-sheets-full.zip`, `-standard.zip`, and so on, plus the blank downloads each distribution offers |
| Dependency check | The build fails if a distribution includes a module without its dependencies (for example extended without dynamic), or if any tracked template belongs to no module or to two |
| Coverage check | Every distribution must offer at least one complete export path: core always provides Classic and Modern Default |
| Tests | Unit and fixture tests run against each distribution. Fixtures declare the modules they need and are skipped, with a note, when those are absent. Full runs everything |
| Missing-module test | For each distribution, ask for a layout it lacks and check that the reply names the right distribution and that the script error is the one-line message |
| Downloads | `dist/` holds one ZIP per distribution and a `dist/README.md` table saying which layouts each contains |
| Versions | All distributions share one version number. A distribution is never released alone |

## Phases

| Phase | Work | Ships |
| --- | --- | --- |
| 0 | Initial release with every template (decided) | Full only |
| 1 | Write the module and distribution definitions; build Full from them and check its contents are unchanged | Full only |
| 2 | `modules.json` in the ZIP; scripts check it and fail clearly | Full only |
| 3 | Layout selection reads `modules.json`; missing-layout replies | Full only |
| 4 | Per-distribution builds and tests; publish Standard and Lite alongside Full | Full, Standard, Lite |
| 5 | Holiday and Archive distributions; module-specific instructions | All |

Each phase is measured against the Full build: ZIP contents, the offline release suite, and the live creation test. Phases 1–3 must not change anything a Full user sees.

## Open questions for Daniel

1. **Distribution names and set.** Are Full, Standard, Lite, Holiday and Archive the right five, and is Full still the default download once the others exist?
2. **Word in core?** Should Character Notes v3 be in core, since many players want editable notes, or stay a separate module?
3. **Examples.** Should the example sheets ship only in Full, or also in Standard with Fancy?
4. **Holiday timing.** Should holiday sheets ship only in their season's release, or stay in the Holiday distribution all year?
5. **Local add-ons.** Is a base-plus-add-on install for local use worth supporting later, or is one ZIP per distribution enough?
