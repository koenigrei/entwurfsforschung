---
# Gerüst eines Arbeitspapiers aus der Wissensbasis des KI Lab (Skill arbeitspapier-schreiben).
# Diesen Ordner als <papier>/artikel/ kopieren. Geschrieben wird nur in artikel.vorlage.md; artikel.md entsteht daraus:
#   python arbeitspapier/werkzeuge/fuelle.py <papier>/artikel/artikel.vorlage.md <papier>/daten/ergebnisse/ergebnisse.json <papier>/artikel/artikel.md
#   python arbeitspapier/werkzeuge/zenodo-vorlage/baue.py <papier>/artikel/artikel.md [--nur-html]
# Zum Ausprobieren statt der echten Ergebnisdatei ergebnisse.beispiel.json aus diesem Ordner nehmen.
# Zahlen stehen als Pfad in doppelten geschweiften Klammern (Schreibweise in fuelle.py); {EINFACHE KLAMMERN} ersetzt man selbst.
# reihe, nummer, doi und zitiervorschlag erst einkommentieren, wenn die DOI auf Zenodo reserviert und die Nummer vergeben ist
# (Skill arbeitspapier-veroeffentlichen); ohne eigene Reihe reihe und nummer weglassen, dann steht „Preprint“ im Plankopf.
title: "{Main title as a statement or question}"
subtitle: "{Design and scope, e.g. A pre-registered comparison of … in …, 2012–2026}"
kurztitel: "{Short title for the running head}"
projekt: "{Project · website}"
# reihe: "{Series, e.g. InfAU Working Paper}"
# nummer: "{JJJJ-NN}"
version: "1.0"
date: "{JJJJ-MM-TT}"
# doi: "10.5281/zenodo.{N}"
lizenz: "CC BY 4.0"
lang: en
author:
  - name: "{Name}"
    affiliation: "{Chair · University}"
    orcid: "{0000-0000-0000-0000}"
ki-kennzeichnung: "Prepared with AI: analyses, code and text were produced in collaboration with {model} by {provider}; the author is responsible for the content (see Acknowledgements)."
ohne-nordpfeil: true
# titelbild: "abb/titelbild.png"
# titelbild-alt: "{what the picture shows, including the key numbers}"
# titelbild-unterschrift: "{one line}"
# zitiervorschlag: "{Surname}, {I.} ({JJJJ}). {Title}. {Subtitle} ({Series} No. {JJJJ-NN}, Version 1.0). Zenodo. https://doi.org/10.5281/zenodo.{N}"
bibliography: literatur.bib
abstract: |
  {Question and why it matters. Data and design in one or two sentences. The main result in words, with the one number a reader
  should remember. The main limitation. What the result does and does not mean.}
keywords: ["{keyword}", "{keyword}", "spatial planning"]
---

# Introduction {#sec:introduction}

{The question, why it matters for planning, and the one main message of this paper. Cite the strand of research you build on,
for example space syntax [@hillier1984].}

::: {.kern data-label="Key statement"}
{The main message in one or two sentences, as cautious as the result.}
:::

# Background and expectations {#sec:background}

{What is established, what is missing, the hypotheses with direction (H1, H2 …), and what was known before the analysis.}

# Data and design {#sec:design}

{Cases, units, data sources with licence, measures, models, decision rules. Every technical term explained in one sentence at first
use. Formulas and estimators belong in the appendix.}

::: {#tbl:hypothesen}
| Hypothesis | Expectation | Decision rule |
|---|---|---|
| H1 | {…} | {…} |

: Pre-registered hypotheses and how they are decided
:::

# Results {#sec:results}

{The verdict first, in words and as a figure (traffic light per hypothesis or case, map). Then each result with the number that
carries it and a reading aid. Numbers come only from the result file, as placeholders, for example:}

In {{n_gebiete:,}} local areas, for the same starting conditions, an area losing 10 % of its inhabitants had a rise about
{{h1.pp10:.1f}} percentage points larger (95 % interval {{h1.ki.0:.1f}} to {{h1.ki.1:.1f}}).

# Exploratory observations {#sec:exploratory}

{Everything not pre-registered, labelled as exploratory.}

# Discussion {#sec:discussion}

## What the result says, and what it does not

## What follows for planning

{Three to six points for planners and architects, each resting on a result above. Mark interpretations as such. Say what one should
not conclude.}

## Limitations

# Conclusion {#sec:conclusion}

# Declarations {.unnumbered}

**Funding.** {…} **Conflicts of interest.** {…} **Ethics.** {…} **Use of AI.** Analyses, code and text were prepared with the AI
model {model} ({provider}); the author is responsible for the content (see Acknowledgements).

# Data availability {.unnumbered}

{Where the pre-registration lies, with SHA-256 checksum and archived copy (e.g. Internet Archive, date and time). Where code, tests,
result files and the report of deviations are deposited (own Zenodo record, DOI). Data sources with licences; which files are not
redistributed and how the scripts obtain them.}

# Acknowledgements {.unnumbered}

This working paper was prepared in collaboration with the AI model {model} by {provider}. Data preparation, code, analyses and drafts
of the text were produced under the author's direction; the author defined the question and the pre-registration, reviewed the results
and is responsible for the content. The text was revised after internal reviews (a subject review and an editorial review).

# Appendix {#sec:appendix}

## Statistical details {#sec:statdetails}

# Zusammenfassung {.unnumbered}

{Deutsche Zusammenfassung in fünf bis acht Sätzen: Frage, Daten, Ergebnis, Grenzen, Bedeutung für die Planung.}

# References {.unnumbered}

::: {#refs}
:::
