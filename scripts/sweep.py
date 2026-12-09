#!/usr/bin/env python3
"""The watermarks of the intakes: show them, and move one after a sweep.

  python3 scripts/sweep.py status             each intake, its watermark, and if a sweep is due
  python3 scripts/sweep.py due                only the intakes with a sweep that is due
  python3 scripts/sweep.py mark SLUG "NOTE"   the sweep of SLUG is done: move its watermark to now

An intake is a page of `intakes/`. Its frontmatter holds the watermark, the
time up to which the source was read, and the interval between two sweeps.

`mark` also adds one line to `log.md` of the bundle. Give the result of the
sweep in NOTE, also when the sweep found nothing: "Nothing new".

This script reads no source. The `sweep` skill tells how to read one. The
script needs no package, because a hook runs it at the start of a session.
"""
import datetime
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def setting(name):
    text = open(os.path.join(ROOT, "kinds.yaml"), encoding="utf-8").read()
    return re.search(rf"^{name}:\s*\"?([^\"#\n]+?)\"?\s*(#.*)?$", text, re.M).group(1).strip()


BUNDLE = os.path.join(ROOT, setting("bundle"))
PREFIX = f"x-{setting('producer')}-"


def intakes():
    """Each intake: slug -> (path, title, watermark, interval, status)."""
    out = {}
    base = os.path.join(BUNDLE, "intakes")
    if not os.path.isdir(base):
        return out
    for name in sorted(os.listdir(base)):
        slug = name[:-3] if name.endswith(".md") else name
        path = os.path.join(base, name) if name.endswith(".md") else os.path.join(base, name, name + ".md")
        if name == "index.md" or not os.path.isfile(path):
            continue
        front = FRONT.match(open(path, encoding="utf-8").read())
        if not front:
            continue
        get = lambda key: (re.search(rf'^{re.escape(key)}:\s*"?(.*?)"?\s*$', front.group(1), re.M) or [None, ""])[1]
        status = "example" if re.search(r"^tags:.*\bexample\b", front.group(1), re.M) else get("status")
        out[slug] = (path, get("title") or slug, get(PREFIX + "watermark"), get(PREFIX + "every"), status)
    return out


def due(watermark, interval, now):
    try:
        at = datetime.datetime.strptime(watermark, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
        amount, unit = int(interval[:-1]), interval[-1]
    except (ValueError, IndexError):
        return True, None
    age = now - at
    return age > datetime.timedelta(**{"hours" if unit == "h" else "days": amount}), age


def report(only_due):
    now = datetime.datetime.now(datetime.timezone.utc)
    lines = []
    for slug, (_path, title, watermark, interval, status) in intakes().items():
        if status == "deprecated":
            continue
        late, age = due(watermark, interval, now)
        if only_due and (not late or status == "example"):
            continue
        since = "not readable" if age is None else f"{age.days}d {age.seconds // 3600}h ago"
        lines.append(f"{slug}: {title}. Read up to {watermark or 'no watermark'} ({since}), each {interval or '?'}."
                     + (" An example: no nudge." if status == "example" else " A sweep is due." if late else ""))
    return lines


def mark(slug, note):
    found = intakes().get(slug)
    if not found:
        raise SystemExit(f"sweep.py: no intake `{slug}`. The intakes: {', '.join(intakes()) or 'none'}")
    path, title = found[0], found[1]
    now = datetime.datetime.now(datetime.timezone.utc)
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    text = open(path, encoding="utf-8").read()
    key = PREFIX + "watermark"
    changed, count = re.subn(rf"^{re.escape(key)}:.*$", f'{key}: "{stamp}"', text, count=1, flags=re.M)
    if not count:
        raise SystemExit(f"sweep.py: {os.path.relpath(path, ROOT)} has no `{key}`")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(changed)
    log = os.path.join(BUNDLE, "log.md")
    entry = f"* **Sweep**: {title}, read up to {stamp}. {' '.join(note.split())}"
    lines = open(log, encoding="utf-8").read().split("\n")
    heading = f"## {now:%Y-%m-%d}"
    if heading in lines:
        lines.insert(lines.index(heading) + 1, entry)
    else:
        first = next((i for i, line in enumerate(lines) if line.startswith("## ")), len(lines))
        lines[first:first] = [heading, entry, ""]
    with open(log, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))
    print(f"{slug}: the watermark is {stamp}. One line added to log.md")


def main(argv):
    command = argv[0] if argv else "status"
    if command in ("status", "due"):
        lines = report(command == "due")
        print("\n".join(lines) if lines else ("No sweep is due." if command == "due" else "No intake."))
        return 0
    if command == "mark" and len(argv) == 3:
        mark(argv[1], argv[2])
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
