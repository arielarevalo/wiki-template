#!/usr/bin/env python3
"""Make this copy of the template an instance. Run it one time, first.

  python3 scripts/init.py --owner-id ID --owner-name "Name" --title "Title" \
                          --description "One sentence" --workspace URLKEY

  --owner-id      the id of the owner. The actor of the owner is `human:<id>`
  --owner-name    the name of the owner, as prose uses it
  --title         the title of the bundle
  --description   one sentence: the subject of the bundle, and when to use it
  --workspace     the URL key of the Linear workspace: linear.app/<URLKEY>

The command writes these bindings in kinds.yaml and in the root index of the
bundle, and then runs the build. It changes nothing else.

The example pages stay. They have the tag `example`, and they show one page of
each kind. Delete them when you do not need them. The example statement has a
seal, so only a person ends it: `python3 scripts/seal.py retire <file>`.

To add a kind, add it to `kinds` in kinds.yaml with `instance: true`, and
describe it in AGENTS.md.
"""
import os
import re
import subprocess
import sys

import ctx
import new

FIELDS = ("owner-id", "owner-name", "title", "description", "workspace")


def set_key(text, key, value, indent=""):
    quoted = new.quote(value)
    changed, count = re.subn(rf"^{indent}{key}:.*$", lambda _: f"{indent}{key}: {quoted}", text, count=1, flags=re.M)
    if not count:
        raise SystemExit(f"init.py: kinds.yaml has no key `{key}`")
    return changed


def main(argv):
    opts, _flags, _rest = new.options(argv)
    for field in FIELDS:
        if field not in opts:
            if not sys.stdin.isatty():
                print(__doc__)
                raise SystemExit(f"init.py: no --{field}")
            opts[field] = input(f"{field}: ").strip()
    if not re.match(r"^[a-z0-9][a-z0-9-]*$", opts["owner-id"]):
        raise SystemExit("init.py: the owner id is lower case letters, digits and hyphens")

    path = os.path.join(ctx.ROOT, "kinds.yaml")
    text = open(path, encoding="utf-8").read()
    text = set_key(text, "title", opts["title"])
    text = set_key(text, "description", opts["description"])
    text = set_key(text, "owner", "human:" + opts["owner-id"])
    text = set_key(text, "owner_name", opts["owner-name"])
    text = re.sub(r"^  workspace:.*$", f"  workspace: {opts['workspace']}", text, count=1, flags=re.M)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)

    index = os.path.join(ctx.bundle_dir(), "index.md")
    text = open(index, encoding="utf-8").read()
    text = re.sub(r"^title:.*$", lambda _: f"title: {new.quote(opts['title'])}", text, count=1, flags=re.M)
    text = re.sub(r"^description:.*$", lambda _: f"description: {new.quote(opts['description'])}", text, count=1, flags=re.M)
    text = re.sub(r"^# .*$", lambda _: f"# {opts['title']}", text, count=1, flags=re.M)
    with open(index, "w", encoding="utf-8") as handle:
        handle.write(text)

    subprocess.run([sys.executable, os.path.join(ctx.ROOT, "scripts", "build.py")], check=True)
    print(f"This repository is now \"{opts['title']}\", of human:{opts['owner-id']}.")
    print("Next: read AGENTS.md, fill its tables of actors and surfaces, and run python3 scripts/check.py")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
