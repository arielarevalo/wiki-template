---
name: sweep
description: Read an intake from its watermark to now, ingest what is new, and move the watermark. Use it when the session start names an intake with a sweep that is due, or when the user asks to sweep, catch up on, or check a source such as Linear, a chat or a mailbox.
---

# Sweep

The rules are in `SPEC.md`, section 8.

1. **See what is due**: `python3 scripts/sweep.py status`.
2. **Open the page of the intake** in `intakes/`. It says what the source is, how to read it, and how to sort what comes out of it. Follow that page.
3. **Read the source from the watermark to now.** Read each item. Do not sample.
4. **Sort each item**, as the page of the intake says. The usual sorts:
   - A fact, a statement or a decision: ingest it, with the `ingest` skill.
   - Work to do: an issue in Linear, with a link to the page that it names.
   - Nothing to keep: go to the next item.
5. **For the Linear intake**, also read each issue that was closed after the watermark. An issue closes only when its result is on the page that it names. If the result is not there, put it there, or open the issue again.
6. **Move the watermark**, also when you found nothing:
   `python3 scripts/sweep.py mark SLUG "what the sweep found"`.
   The command adds the line to `log.md`.
7. **Build and check**: `python3 scripts/build.py`, then `python3 scripts/check.py`.

If you cannot read the source in this session, do not move the watermark. Tell the user what is missing.
