#!/usr/bin/env python3
"""Make this copy of the template an instance. Run it one time, first.

  python3 scripts/init.py --owner-id ID --owner-name "Name" --title "Title" \
                          --description "One sentence" [--workspace URLKEY]

  --owner-id      the id of the owner. The actor of the owner is `human:<id>`
  --owner-name    the name of the owner, as prose uses it
  --title         the title of the bundle
  --description   one sentence: the subject of the bundle, and when to use it
  --workspace     optional. The URL key of the Linear workspace: linear.app/<URLKEY>

With no --workspace, the wiki has no Linear workspace yet. wiki.yaml then
holds `workspace: null`, and the table of bindings says "None yet". To add a
workspace later, write its URL key in wiki.yaml and run scripts/build.py.

The command writes these bindings in wiki.yaml and in the root index of the
bundle, and then runs the build. It replaces README.md, which describes the
template, with a README of this wiki. It removes LICENSE, because the license
of the template is not the license of your content. It changes nothing else.

The example pages stay. They have the tag `example`, and they show one page of
each kind. Delete them when you do not need them. The example statement has a
seal, so only a person ends it: `python3 scripts/seal.py retire <file>`.

To add a kind, add it to `kinds` in wiki.yaml with `instance: true`, and
describe it in AGENTS.md.
"""
import os
import re
import subprocess
import sys

import ctx
import new

README = """# {title}

{description}

This is the wiki of {name}. Agents do most of the writing.

- The content is one OKF v0.3 bundle, [`context/`](context/index.md), organized by kind. Start at its index.
- The rules are in [`SPEC.md`](SPEC.md). The contract for agents and the bindings are in [`AGENTS.md`](AGENTS.md).
- The work is tracked in Linear, not here.

```bash
python3 scripts/new.py KIND SLUG --title "..." --description "..." --by ACTOR   # mint a page
python3 scripts/build.py          # the reverse links, the indexes, the table of bindings
python3 scripts/check.py          # every check, before a push
python3 scripts/sweep.py status   # the watermarks of the intakes
python3 scripts/board.py recent   # the newest posts of the agents
```

Made from [wiki-template](https://github.com/arielarevalo/wiki-template).
"""

FIELDS = ("owner-id", "owner-name", "title", "description")


def set_key(text, key, value, indent=""):
    quoted = new.quote(value)
    changed, count = re.subn(rf"^{indent}{key}:.*$", lambda _: f"{indent}{key}: {quoted}", text, count=1, flags=re.M)
    if not count:
        raise SystemExit(f"init.py: wiki.yaml has no key `{key}`")
    return changed


def main(argv):
    opts, _flags, _rest = new.options(argv)
    for field in FIELDS:
        if field not in opts:
            if not sys.stdin.isatty():
                print(__doc__)
                raise SystemExit(f"init.py: no --{field}")
            opts[field] = input(f"{field}: ").strip()
    if "workspace" not in opts and sys.stdin.isatty():
        opts["workspace"] = input("workspace (empty for none): ").strip()
    workspace = opts.get("workspace", "").strip()
    if not re.match(r"^[a-z0-9][a-z0-9-]*$", opts["owner-id"]):
        raise SystemExit("init.py: the owner id is lower case letters, digits and hyphens")

    path = os.path.join(ctx.ROOT, "wiki.yaml")
    text = open(path, encoding="utf-8").read()
    text = set_key(text, "title", opts["title"])
    text = set_key(text, "description", opts["description"])
    text = set_key(text, "owner", "human:" + opts["owner-id"])
    text = set_key(text, "owner_name", opts["owner-name"])
    if workspace:
        line = f"  workspace: {workspace}  # the URL key of the Linear workspace"
    else:
        line = "  workspace: null  # no Linear workspace yet. Write its URL key here, then run scripts/build.py"
    text = re.sub(r"^  workspace:.*$", lambda _: line, text, count=1, flags=re.M)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)

    index = os.path.join(ctx.bundle_dir(), "index.md")
    text = open(index, encoding="utf-8").read()
    text = re.sub(r"^title:.*$", lambda _: f"title: {new.quote(opts['title'])}", text, count=1, flags=re.M)
    text = re.sub(r"^description:.*$", lambda _: f"description: {new.quote(opts['description'])}", text, count=1, flags=re.M)
    text = re.sub(r"^# .*$", lambda _: f"# {opts['title']}", text, count=1, flags=re.M)
    with open(index, "w", encoding="utf-8") as handle:
        handle.write(text)

    with open(os.path.join(ctx.ROOT, "README.md"), "w", encoding="utf-8") as handle:
        handle.write(README.format(title=opts["title"], description=opts["description"], name=opts["owner-name"]))
    license_file = os.path.join(ctx.ROOT, "LICENSE")
    if os.path.isfile(license_file):
        os.remove(license_file)

    subprocess.run([sys.executable, os.path.join(ctx.ROOT, "scripts", "build.py")], check=True)
    print(f"This repository is now \"{opts['title']}\", of human:{opts['owner-id']}.")
    if not workspace:
        print("It has no Linear workspace yet. To add one, write its URL key in wiki.yaml and run python3 scripts/build.py")
    print("Next: read AGENTS.md, fill its tables of actors and surfaces, and run python3 scripts/check.py")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
