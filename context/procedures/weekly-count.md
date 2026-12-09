---
type: Procedure
title: "Weekly count"
description: "The steps that an agent runs after Robin does a count: type the sheet, add it to the data, build the table."
tags: [example, procedure, spring-transect-survey]
status: stable
generated: { by: claude-code/claude-fable-5-2, at: "2026-04-12T15:00:00Z" }
x-wiki-linked-from:
  - /methods/timed-transect-count.md
---

# Weekly count

A procedure is steps that an agent runs. This one follows the method [Timed transect count](../methods/timed-transect-count.md). The method is the standard of the owner. This page is only the steps.

1. Robin does the count with the [tally sheet](../kits/transect-counting/tally-sheet.md) and gives the filled sheet to the session.
2. Add one row for each plant to the data of [the note of the counts](../notes/2026-04-first-count-observations/2026-04-first-count-observations.md). Do not change a row that is there.
3. Change the table and the totals of the note. Each number comes from the file.
4. Build the table of [the report](../deliverables/spring-survey-report/spring-survey-report.md): `python3 tables.py` in its directory.
5. Add a line to the log, run the build and the check.
6. Close the Linear issue of the count of that week, with a link to the note.

<!-- backlinks -->
## Linked from

- [Timed transect count](../methods/timed-transect-count.md)
<!-- /backlinks -->
