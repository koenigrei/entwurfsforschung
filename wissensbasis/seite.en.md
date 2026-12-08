## What this is about

Every project in the AI Lab leaves more behind than an app: the source code with tests, a description of the method, lessons on what works and what does not, and the workflows that were followed. Together they form a knowledge base. A coding agent such as Claude Code reads it in a few minutes and builds on it instead of starting from scratch: it knows the precedents, the checks, the pitfalls and the rules that have proven themselves.

This page shows how to use the knowledge base for a new project. The package above contains all overarching files; the source packages of the individual projects can be added as needed.

## What there is

| Building block | Where | What for |
|---|---|---|
| Apps | tiles in the [AI Lab](../../) | look, try out, generate variants |
| Source package per app | in the app under “Source code · Develop further”, overview below | code, tests, `README.md`, `AGENTS.md`, mostly also `QUELLE.md` and `METHODE.md` |
| `METHODE.md` per project | [Methods](../methode/), in the package under `methoden/projekte/` | question, precedents and sources, representation, corpus, generator, checks, style, what works, pitfalls, open points |
| Method catalogue | in the package `methoden/README.md` | index of all projects, comparison, how the methods capture style, lessons across all studies |
| Template | in the package `methoden/VORLAGE_METHODE.md` | outline for the METHODE.md of a new project |
| Skills | in the package `.claude/skills/<name>/SKILL.md` | workflows the agent loads before it takes on a kind of task |
| Recipes | in the package `rezepte/` | how old programs and Grasshopper modules became series of web apps |
| Start file | in the package `AGENTS.md` and `CLAUDE.md` | tells the agent what to read first and which rules apply |
| Working papers | in the package `working-paper/` and skills `working-paper-*` | process from concept to explainer page, template of a paper project, briefs for independent reviewers, Zenodo template for PDF and HTML, tools |

A **skill** is a short instruction in a file `SKILL.md`: name and description of when it applies at the top, the workflow below. Claude Code finds skills in the project folder `.claude/skills/` and loads one as soon as a task matches its description. Other coding agents such as Codex or Gemini CLI read `AGENTS.md` and, from there, the matching `SKILL.md` as an instruction.

Most files in the package are in German; coding agents read them without trouble. Where an English version exists, it lies next to the German file (`METHODE.en.md`, `methoden/README.en.md`).

## Projects and their packages

{{PROJEKTE}}

## Starting a new project

1. **Download the package:** download [KI-Lab_Wissensbasis.zip](KI-Lab_Wissensbasis.zip) and unpack it.
2. **Create a project folder** and put the contents of the folder `KI-Lab_Wissensbasis/` into it. The folder `.claude/` is hidden and must come along (Windows Explorer: View › Show › Hidden items).
3. **Add precedents** (as needed): unpack the source package of the one or two most closely related projects into a subfolder `vorbilder/<project>/`.
4. **Set up Git** (`git init`) so that every step stays traceable and reversible.
5. **Start the agent:** open the folder in VS Code or a terminal and start the agent there, e.g. `claude` for Claude Code. Claude Code reads `CLAUDE.md`, which includes `AGENTS.md`; Codex and others read `AGENTS.md` directly.
6. **Begin with a question,** not an assignment: the agent reads first and reports what it would take over.

## Example: a new generative study

Suppose a study is to generate terraced houses in the style of a 1920s housing estate. The closest projects in the Lab are the shape grammars Duarte/Siza and Palladio in the [Shape Grammar Study](../formgrammatik/). The workflow can look like this; each prompt is a stage, after which the result is reviewed. The prompts can be written in English just as well.

### 1 · Get oriented, change nothing

```
Read AGENTS.md, methoden/README.md and PROJEKTE.md. My question: can the style of the terraced houses of the <name> estate be captured as a generator? Which two or three projects of the AI Lab are closest? Read their METHODE.md and summarise what I can take over and which pitfalls I should avoid. Do not change anything yet.
```

### 2 · Plan following the skill

```
Use the skill generative-studie. Write a plan in PLAN.md: question, precedents and sources with DOI, corpus with selection rules, representation, checks, generator, app. Mark what is documented and what is an assumption. Wait for my OK.
```

### 3 · Corpus and checks first

```
Download the source package of the Shape Grammar Study (link in PROJEKTE.md) into vorbilder/formgrammatik/; Duarte/Siza is in it under konzepte/2026-11-20_Experiment_Siza_Malagueira/. Set up our corpus in the same format the generator will use (model: korpus/katalog.json and prototyp/korpus.js in the package). Write the checker with tests: key figures of the originals and hard rules. Show me the key figures of the originals as a table.
```

### 4 · Generator with a seed

```
Write the generator following the pattern “grammar as genes with a seed and a visible derivation” from the METHODE.md of Duarte/Siza: same seed, same house. Run 200 seeds through the checker, report the hit rate and the three largest differences from the originals, and fix them in the generator, not in the checker.
```

### 5 · App for viewing

```
Build an app as a single HTML file: an image wall of many variants, a detail view with the derivation, German and English, dark and light, author line and licence, no content from third-party servers. Check it in the browser at 1440 and 390 px width and show me screenshots.
```

### 6 · Feed back

```
Use the skill methode-dokumentieren: write METHODE.md following methoden/VORLAGE_METHODE.md, using only facts from our files and figures with dates, and propose a row for the table “Projekte” in methoden/README.md.
```

After each stage: review the results yourself, run the tests, record decisions with a date (the agent writes them into `STAND.md`).

## Continuing an existing app

For smaller plans the source package of a single app is enough, for instance to extend the generator of the Palladio tab of the [Shape Grammar Study](../formgrammatik/formgrammatik.html#tab:palladio) by a rule or to apply [Procedural Cities](../procedural-cities/) to different terrain. Unpack the package, put the skill `lab-projekt-weiterentwickeln` from the knowledge base into `.claude/skills/` and begin like this:

```
Read README.md, AGENTS.md and METHODE.md. Explain the structure to me, run the tests and tell me which rules must not break. Do not change anything.
```

## Working papers: from concept to explainer page

The AI Lab produces not only apps but also scientific working papers, the InfAU Working Papers (see [Publications](../../publikationen/)). Each paper is its own GitLab project in the chair's subgroup Lab Projects, and a **handbook** describes how it is made there. A copy of the handbook is in the package, in the folder `working-paper/`, so that a coding agent can follow the route with another topic: the process, the template of a paper project, five skills for the phases, briefs for independent reviewers, the template from which PDF and web version are built, and tools.

**Put simply:** First, write down what the paper wants to show and whom it helps in planning. A second AI system reviews this plan before anything is computed. Whoever tests a hypothesis decides beforehand what counts as support and freezes that verifiably. Then the analysis is run and the text written. Two independent readers check the manuscript like a reviewer and an editor of a journal, every reference one by one. Only then does the paper appear with a DOI on Zenodo. On the website, a page explains in five minutes what came out and what follows for planning; it grows with the work (stage 1 "in preparation", without results).

| Phase | What happens | What the lead author decides |
|---|---|---|
| 1 Concept | plan with key message and value for planning; review by a second AI system | approves the revised concept |
| 2 Pre-registration and analysis | fix hypotheses and decision rules, have them reviewed, freeze them with a checksum; then compute exactly that; record deviations | makes the open decisions before freezing |
| 3 Writing and review | manuscript in the skeleton, understandable for planners; reviewer and editor check it, every reference one by one; summaries in plain language | approves publication |
| 4 Publishing | reserve the DOI, series number, PDF and HTML from one source, code and data in a separate record, re-run in an empty folder | clicks "Publish" on Zenodo |
| 5 Explaining | explainer page "What it is about" ending with "What follows for planning?", number check | approves the upload |

Each phase has a skill, in this order: `working-paper-concept`, `working-paper-analysis`, `working-paper-writing`, `working-paper-publishing` and `working-paper-explaining`; plus `lab-project-create` and `lab-project-continue` for creating a paper project and continuing work in it.

What has proved its worth:

- **One core question through all phases:** what value does the paper create for urban planning, urban design or architecture, even with a null result?
- **One person stays in control:** only the lead author takes over changes to concept, article and explainer page; contributors and their agents propose them as merge requests.
- **One key message,** recognisable in the title. Two topics are two papers.
- **Numbers only from the results file** of the analysis, never typed; an error is fixed in the analysis.
- **Independent reviewers** get material and standard, never the agent's own judgement. Every finding is checked and adopted or rejected with a reason.
- **Written for planners:** results first in words and pictures (traffic light, map), technical terms explained at once, as cautious as the result.

To start, the agent reads `working-paper/README.md` and `working-paper/process/README.md`. The pages `working-paper/process/SETTINGS.md`, `COLLABORATION.md`, `WEBSITE.md` and `ZENODO.md` describe the chair's own arrangements (series, GitLab, Zenodo community, website); adapt them when you use the handbook for your own group. A chat assistant without file access can follow the process too if it is given this overview and the skill of the current phase as text; computing, building and uploading are then up to the person. The prompts for the five phases could read:

### Concept

```
Read working-paper/process/README.md and ask me the questions under "Clarify with the lead author before you start". Create a paper project from working-paper/template/ and use the skill working-paper-concept. My notes in research/ are to become a working paper on the question <question>. Write concept/CONCEPT.md following the template, with section 2 "Value for planning", and prepare the brief for the reviewer. Do not compute anything yet.
```

### Pre-registration

```
The concept is approved. Use the skill working-paper-analysis: download the data by script with a manifest and checksums, draft the pre-registration (analysis/PREREG_draft.md) with numbered open decisions and write the scripts with tests. Do not analyse anything yet.
```

### Analysis

```
My decisions are in analysis/PREREG_draft.md. Freeze the pre-registration, let the script check the checksum, compute exactly the pre-registered tests and write analysis/REPORT.md and analysis/DEVIATIONS.md.
```

### Writing and review

```
Use the skill working-paper-writing: write the manuscript in article/article.template.md, understandable for planners, numbers only from analysis/data/results/results.json. Then two independent reviews (reviewer and editor); incorporate the findings and show me what you rejected and why.
```

### Publishing and explaining

```
I approve the manuscript. Use the skill working-paper-publishing: create the Zenodo drafts, assign the number, build PDF, HTML and the code package and re-run it in an empty folder. I will click Publish myself. Then the explainer page with the skill working-paper-explaining.
```

### New to the team: how a chatbot reads in

New colleagues at the chair start with `working-paper/ONBOARDING.md` (in the package; members clone the handbook from GitLab): accounts (GitLab with the role Maintainer, token, ORCID, Zenodo), getting the handbook, letting the chatbot read in, and creating a paper project once as a trial without creating anything. Start the coding agent in the handbook folder (or in the folder `working-paper/` of the unpacked package) and tell it:

```
I am new at the chair and will write working papers with Lab Projects. Read, in this order: README.md, ONBOARDING.md, AGENTS.md, process/README.md, process/COLLABORATION.md, process/SETTINGS.md, then skim every skills/*/SKILL.md (front matter and steps only). Do not change any file. Then explain to me, in my language and in at most one page: 1. what a paper project is and who decides what (lead author, contributors, Reinhard König), 2. the five phases with what I deliver in each and what the lead author approves, 3. the explainer page stages 1–3 and what may go online when, 4. the three things I must never do (and why), 5. which command I run first for a new paper, and which skill my agent loads in each phase. Then ask me three questions to check that I understood, and correct my answers.
```

A chat assistant without file access gets the same text plus the content of these files from the package.

## Feeding results back

A knowledge base only grows if new projects give their knowledge back:

- **METHODE.md** in the new project following the template, with all sections; “still open” is an allowed answer.
- **Catalogue row** for the table “Projekte” in `methoden/README.md`; new lessons across studies under “Was über alle Studien trägt”.
- **Package** of the new project with `README.md`, `AGENTS.md`, `METHODE.md`, tests and licence, so that others can continue there.

To contribute a project to the AI Lab, send METHODE.md and the catalogue row to the Chair InfAU at Bauhaus-Universität Weimar (contact in the [legal notice](../../impressum/)).

## Limits

- **Check quality:** agents are wrong with the same confidence with which they are right. Look at results, run tests, read the changes. A checker measures only what it measures; a blind judgement by people is still missing in all studies.
- **Internal review does not replace review by experts:** reviews by AI systems find many errors, but not all; working papers are preprints, not peer-reviewed articles.
- **Figures age:** the METHODE.md files give measurements with dates. Measure again before quoting.
- **Sources:** facts only from files and documented sources with author, year and DOI. What the agent “knows” without evidence does not belong in a METHODE.md.
- **Licences:** contents of the AI Lab are under CC BY 4.0 with the attribution “Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic” (in collaboration with Claude by Anthropic). Originals by others have their own licences (in the packages under `QUELLE.md` and `LICENSE.md`). Third-party plans stay local; licensed cost data such as BKI figures are in no package.
- **No credentials:** API keys only in environment variables, never in files, prompts, commits or packages.
- **No personal data:** no data of students or third parties in prompts and repositories.
- **Recipes:** they describe work in the website repository, whose tools are not in the package; the `quellcode.zip` of an existing app serves as template for a new one.

## Contents of the package

As of {{STAND}}. The package is assembled from the current sources at every build of the website and checked for private information (paths with user names, e-mail addresses, access keys, memory files). The files can also be viewed one by one; for that the skills are under `skills/`, in the package under `.claude/skills/`.

{{DATEIEN}}

{{ANPASSUNGEN}}
