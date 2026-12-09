---
name: ingest
description: Turn a source, a file of the inbox, or what the user just said into pages of the bundle, each fact with its source. Use it when the user gives new material to record, asks to file or ingest something, or when inbox/ holds an item.
---

# Ingest

The rules are in `SPEC.md`, sections 3 and 4. These are the steps.

1. **Read the material in full.** Do not work from a summary or from memory.
2. **Give the material itself a home, if a fact will cite it.**
   - An external work: a page of `sources/`. Open the work before you write its `resource`. If you keep a copy, mint the page with `--dir` and put the copy next to it.
   - Words of a person: a page of `statements/`, word for word, with the actor `human:<id>`. Then seal it: `python3 scripts/seal.py add <file>`. Never change it afterwards.
   - Your own working text: a page of `notes/`.
3. **List the facts.** For each one, find the page that owns it. Search the index of the kind before you mint a page: one thing has one page.
4. **Write each fact on its page.** Add the material to `sources` of the frontmatter, with an `id`. End the fact with a footnote that has that `id`, and a tag: `(stated, who, date)`, `(decided, who, date)` or `(observed, how, date)`. Start an inference with "Inference:".
5. **A page of the inquiry changes only on a statement of the owner.** If the material is not such a statement, do not change the page. Tell the user what disagrees.
6. **A fact that is no longer true leaves its page.** Record the old fact in `log.md`.
7. **Work that the material implies goes to Linear**, as an issue with a link to the page that it names. Do not write a task on a page.
8. **Mint with the script**: `python3 scripts/new.py KIND SLUG --title "..." --description "..." --by <your actor>`.
9. **Delete the inbox item**, if the material came from `inbox/`.
10. **Build and check**: `python3 scripts/build.py`, then `python3 scripts/check.py`.
11. **Add one line to `log.md`** of the bundle, below the heading of today.
