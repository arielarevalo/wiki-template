#!/usr/bin/env python3
"""Mint a page of a kind, or give a page a directory.

  python3 scripts/new.py KIND SLUG --title "..." --description "..." --by ACTOR [--dir] [--resource URL]
  python3 scripts/new.py initiatives|projects SLUG ... --unbound "the reason"
  python3 scripts/new.py promote KIND/SLUG

KIND is a kind of wiki.yaml. SLUG is lower case words with hyphens. ACTOR is
the actor that writes the page, for example `claude-code/<model>`. The
environment variable WIKI_ACTOR can hold it.

A page is one file, `<kind>/<slug>.md`. With --dir it is a directory,
`<kind>/<slug>/<slug>.md`, and its files go next to it. Use --dir for a page
that has a file: a copy of a source, the files of a kit, a LaTeX project.

`promote` moves a page that is one file into a directory, because the page now
has a file. It changes each link of the repository to the new path. It leaves
a deprecated page at the old path, with `superseded_by`, as OKF says.

A page of `initiatives/` or `projects/` is bound to Linear. Mint it with
scripts/linear.py, which makes the two halves together. If it has no Linear
object yet, mint it here with --unbound and the reason. The page then states
the reason in `x-<producer>-unbound`, and `scripts/linear.py bind` makes the
object later.

Run `python3 scripts/build.py` after this command.
"""
import datetime
import os
import re
import sys

import ctx


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def quote(text):
    return '"' + str(text).replace("\\", "\\\\").replace('"', '\\"') + '"'


def options(args):
    opts, flags, rest = {}, set(), []
    i = 0
    while i < len(args):
        if args[i] == "--dir":
            flags.add("dir")
        elif args[i].startswith("--") and i + 1 < len(args):
            opts[args[i][2:]] = args[i + 1]
            i += 1
        else:
            rest.append(args[i])
        i += 1
    return opts, flags, rest


def create(kind, slug, title, description, by, directory=False, resource=None, cfg=None, unbound=None):
    """Write a new page and return its path below ROOT."""
    cfg = cfg or ctx.config()
    if kind not in cfg["kinds"]:
        raise SystemExit(f"new.py: `{kind}` is not a kind of wiki.yaml. The kinds: {', '.join(cfg['kinds'])}")
    if not ctx.SLUG.match(slug):
        raise SystemExit(f"new.py: `{slug}` is not lower case words with hyphens")
    spec = cfg["kinds"][kind]
    base = os.path.join(ctx.bundle_dir(cfg), kind)
    flat, inside = os.path.join(base, slug + ".md"), os.path.join(base, slug, slug + ".md")
    if os.path.exists(flat) or os.path.exists(inside):
        raise SystemExit(f"new.py: `{kind}/{slug}` is there. One thing has one page")
    if spec.get("writer") == "person" and not by.startswith("human:"):
        raise SystemExit(f"new.py: a page of `{kind}/` is the text of a person. --by must be `human:<id>`")
    path = inside if directory else flat
    os.makedirs(os.path.dirname(path), exist_ok=True)
    front = ["---", f"type: {spec['type']}", f"title: {quote(title)}", f"description: {quote(description)}",
             "tags: []", "status: draft"]
    if resource:
        front.append(f"resource: {resource}")
    if unbound:  # one line, because `linear.py bind` removes the key as one line
        front.append(f'x-{cfg["producer"]}-unbound: {quote(" ".join(unbound.split()))}')
    front.append(f"generated: {{ by: {quote(by) if by.startswith('human:') else by}, at: \"{now()}\" }}")
    if kind == "intakes":
        front += [f'x-{cfg["producer"]}-watermark: "{now()}"', f'x-{cfg["producer"]}-every: 1d']
    front += ["---", "", f"# {title}", "", description, ""]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(front))
    return os.path.relpath(path, ctx.ROOT)


def promote(name, cfg):
    kind, _, slug = name.strip("/").partition("/")
    slug = slug[:-3] if slug.endswith(".md") else slug
    base = os.path.join(ctx.bundle_dir(cfg), kind)
    old, new = os.path.join(base, slug + ".md"), os.path.join(base, slug, slug + ".md")
    if not os.path.isfile(old) or os.path.exists(new):
        raise SystemExit(f"new.py: `{kind}/{slug}.md` is not a page that is one file")
    front, body = ctx.read(old)
    if ctx.is_human(front or {}) or (front or {}).get("verified"):
        raise SystemExit("new.py: the page has a seal. Only a person moves it")
    text = open(old, encoding="utf-8").read()
    os.makedirs(os.path.dirname(new), exist_ok=True)

    def shift(match):  # a link of the page itself is now one directory lower
        target = match.group(1)
        if ctx.EXTERNAL.match(target) or target.startswith(("#", "/")):
            return match.group(0)
        return match.group(0).replace(target, os.path.normpath(os.path.join("..", target)), 1)

    with open(new, "w", encoding="utf-8") as handle:
        handle.write(ctx.LINK.sub(shift, text))

    old_rel, new_rel = os.path.relpath(old, ctx.ROOT), os.path.relpath(new, ctx.ROOT)
    changed = 0
    for directory, subdirs, names in os.walk(ctx.ROOT):
        subdirs[:] = [d for d in subdirs if d not in (".git", ".cache")]
        for file_name in names:
            path = os.path.join(directory, file_name)
            if not file_name.endswith(".md") or path in (old, new):
                continue
            content = open(path, encoding="utf-8").read()

            def repoint(match, directory=directory):
                target = match.group(1)
                if ctx.EXTERNAL.match(target) or target.startswith(("#", "/")):
                    return match.group(0)
                file_part, sep, fragment = target.partition("#")
                if os.path.normpath(os.path.join(os.path.relpath(directory, ctx.ROOT), file_part)) != old_rel:
                    return match.group(0)
                return match.group(0).replace(target, os.path.relpath(new, directory) + sep + fragment, 1)

            updated = ctx.LINK.sub(repoint, content)
            if updated != content:
                changed += 1
                with open(path, "w", encoding="utf-8") as handle:
                    handle.write(updated)
    spec = cfg["kinds"][kind]
    stub = ["---", f"type: {spec['type']}", f"title: {quote((front or {}).get('title') or slug)}",
            f"description: {quote('Moved to ' + slug + '/' + slug + '.md.')}", "status: deprecated",
            f"superseded_by: {slug}/{slug}.md",
            f"generated: {{ by: {os.environ.get('WIKI_ACTOR') or 'process:new.py'}, at: \"{now()}\" }}", "---", "",
            f"This page moved to [{slug}/{slug}.md]({slug}/{slug}.md).", ""]
    with open(old, "w", encoding="utf-8") as handle:
        handle.write("\n".join(stub))
    print(f"{old_rel} -> {new_rel}. {changed} files with a link changed. A deprecated page is at the old path")


def main(argv):
    cfg = ctx.config()
    opts, flags, rest = options(argv)
    if len(rest) == 2 and rest[0] == "promote":
        promote(rest[1], cfg)
        return 0
    if len(rest) != 2 or "title" not in opts or "description" not in opts:
        print(__doc__)
        return 2
    kind, slug = rest
    by = opts.get("by") or os.environ.get("WIKI_ACTOR")
    if not by:
        raise SystemExit("new.py: state the actor with --by, or set WIKI_ACTOR. Each page states who wrote it")
    linear = (cfg["kinds"].get(kind) or {}).get("linear")
    if "unbound" in opts:
        if kind in cfg["kinds"] and not linear:
            raise SystemExit(f"new.py: a page of `{kind}/` is not bound to Linear, so --unbound has no meaning")
        if "resource" in opts:
            raise SystemExit("new.py: use --resource or --unbound, not the two together")
        if not opts["unbound"].strip():
            raise SystemExit("new.py: --unbound needs the reason why the page has no Linear object")
    elif linear and "resource" not in opts:
        raise SystemExit(f"new.py: a page of `{kind}/` is bound to Linear. Run: python3 scripts/linear.py mint "
                         f"{linear} {slug} --title ... --description ... --by ...\n"
                         f"With no Linear object yet, run this command again with --unbound \"the reason\"")
    print(create(kind, slug, opts["title"], opts["description"], by, "dir" in flags, opts.get("resource"), cfg,
                 opts.get("unbound")))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
