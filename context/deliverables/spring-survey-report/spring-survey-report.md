---
type: Deliverable
title: "Spring survey report"
description: "A short report of the counts for the garden club. One LaTeX project, with a table that a script makes from the data."
tags: [example, deliverable, spring-transect-survey]
status: draft
resource: main.tex
generated: { by: claude-code/claude-fable-5-2, at: "2026-04-12T15:00:00Z" }
x-wiki-linked-from:
  - /procedures/weekly-count.md
  - /projects/spring-transect-survey.md
---

# Spring survey report

A report for the garden club, from the project [Spring transect survey](../../projects/spring-transect-survey.md). It is one LaTeX project, next to this page.

## How it is built

```bash
make -C context/deliverables/spring-survey-report
```

- [tables.py](tables.py) makes [tables/counts.tex](tables/counts.tex) from the data of [the note of the first counts](../../notes/2026-04-first-count-observations/2026-04-first-count-observations.md). No one types a number of the table.
- In [main.tex](main.tex), a comment above each paragraph names the page behind its claims.
- [refs.bib](refs.bib) holds only works that have a page of `sources/`.

## State

Not signed off. A person signs off each deliverable before it goes out.

<!-- backlinks -->
## Linked from

- [Spring transect survey](../../projects/spring-transect-survey.md)
- [Weekly count](../../procedures/weekly-count.md)
<!-- /backlinks -->
