# Method: Knowledge Base

Prof. Dr. Reinhard König in collaboration with Claude by Anthropic · As of 25 Nov 2026 · Licence CC BY 4.0

**Page:** https://entwurfsforschung.de/lab/wissensbasis/ · **Source code:** `wissensbasis/` in the entwurfsforschung repository (`paket.py` builds the package, `seite.de.md` and `seite.en.md` are the texts of the page, `vorlagen/` the start files, `skills/` our own skills, `kachelbild.py` the tile image), built by `bauen.py` · **Entry point for agents:** `AGENTS.md` in the package

## Question

How can the groundwork of the AI Lab – methods, experience, checks, procedures – be made usable for new projects, so that a person with a coding agent builds on it instead of starting from scratch?

## Precedents and sources

- AGENTS.md, an open format for instructions to coding agents, supported among others by Codex, Gemini CLI, Cursor and GitHub Copilot: https://agents.md/
- Claude Code: CLAUDE.md with the import `@AGENTS.md` (https://code.claude.com/docs/en/memory) and skills under `.claude/skills/<name>/SKILL.md` (https://code.claude.com/docs/en/skills).
- Our own groundwork: the method catalogue and a METHODE.md per project (since 23 Nov 2026), the chapter “Continuing with a coding agent” in the apps of the KI Lernlabor (AI learning lab, since 20 Nov 2026), the recipes of the Early Simulations (21 Nov 2026) and of the Parametric Planning Catalogue (23 Nov 2026).

## Representation

Markdown files in a fixed folder layout. The knowledge lies in three layers: the catalogue (index, comparison, knowledge across all studies), a METHODE.md per project (one outline for all) and skills (procedures for kinds of tasks); in addition, recipes for series of similar apps. The start file `AGENTS.md` says what to read first; `CLAUDE.md` imports it. `PROJEKTE.md` connects each project with its app, method and source package.

## Corpus

The METHODE.md files of all projects of the Lab (on 25 Nov 2026 ten plus this one), the method catalogue with its template, three skills, two recipes and the concept of the coding-agent chapter. No outside corpus.

## Generator

No generator in the sense of the studies. `paket.py` assembles the package from the current state of the sources at every build of the website, adapts internal passages in the copy (list `anpassungen()`), creates `PROJEKTE.md` from `projekte.json` and the build, and writes the ZIP with a fixed timestamp (same content → same package).

## Checks

- Privacy at build time (`privat_befunde`): every file is checked against patterns for private paths, e-mail addresses, access keys and credentials, memory files, internal procedures and forbidden file names (BKI cost data, `.env`). A finding stops the build, and so does an adaptation that no longer applies.
- `pruefe.py` (`pruefe_wissensbasis`): package complete (all METHODE.md files from `projekte.json`, skills with name and description, recipes, licence and attribution), single files and links of the page present, page in German and English, only one tile with the rank “anfang” (first).
- Whether an agent starts better with the package than without it has not been measured: still open.

## Design signature

The working method of the Lab – yardstick and checks first, seeds, every request becomes a test, cite sources, publish openly – is laid down as working rules in `AGENTS.md` and as procedures in the skills. The design signature of the designer stays in the projects and their METHODE.md files.

## What works

- **One outline for all METHODE.md files** makes projects comparable and quick to read for agents (`methoden/VORLAGE_METHODE.md`).
- **One start file for all agents:** `AGENTS.md`; `CLAUDE.md` imports it, no duplicated text.
- **Package built from the sources at build time** instead of a manual copy: it does not go out of date (`paket.py`, `baue_paket`).
- **Adaptations as a list that must apply:** if a source changes, the build notices, instead of silently publishing internal passages.

## Pitfalls

- **Dot folders** such as `.claude/` are not served by some web servers, and file managers hide them: single files are under `dateien/skills/`, in the package under `.claude/skills/`; LIESMICH.md and the page point to the hidden folder.
- **Skills with internal paths** (tutorial site) cannot be understood from outside: leave them out instead of half adapting them.
- **Paths of the source repositories** in the METHODE.md files: explained in LIESMICH.md; the published parts are in the source packages.

## Open

A test with a fresh agent on a real new study; English versions of the catalogue and the skills; a route and a check for METHODE.md files that come back from outside; making the website repository public so that the recipes can be used with their tools.
