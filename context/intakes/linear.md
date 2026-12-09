---
type: Intake
title: "Linear"
description: "The Linear workspace of this bundle, as a source that a sweep reads."
tags: [example, intake]
status: stable
x-wiki-watermark: "2026-04-12T15:00:00Z"
x-wiki-every: 1d
generated: { by: claude-code/claude-fable-5-2, at: "2026-04-12T15:00:00Z" }
---

# Linear

An intake is a source that a sweep reads. Its watermark and its interval are in the frontmatter of this page. This page has the tag `example`, so the nudge at the start of a session does not name it. Remove the tag to make it a real intake.

## What the source is

The Linear workspace of this bundle: each issue and each comment that changed after the watermark.

## How to read it

Use the Linear connector of the session. List the issues with a change after the watermark, the oldest first. Read each one in full, with its comments.

## How to sort

| What you find | What to do |
|---|---|
| A person states a fact, a wish or a view in an issue or a comment | Ingest it. The words of the owner become a page of `statements/` |
| An issue was closed | Find the page that it names. If its result is not on that page, put it there, or open the issue again |
| A new initiative or project with no page | Tell the user. The two halves are made together, with `scripts/linear.py mint` |
| A change of state or of order only | Nothing. State is in Linear only |
