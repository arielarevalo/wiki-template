#!/usr/bin/env python3
"""Write each derived block of the repository: the reverse links, the indexes, the bindings table.

  python3 scripts/build.py           write the blocks
  python3 scripts/build.py --check   change no file. Exit code 1 if a block is not current

What it writes:

1. The reverse links of each page, in two forms. A link is directed, and
   this is the reverse direction. A path field (`resource`, `superseded_by`,
   the `resource` of a source) counts as a link.
   a. The frontmatter key `x-<producer>-linked-from`: the paths, from the
      bundle root, with the `/` at the start that OKF gives such a path. This is the structured form.
   b. "Linked from", between the markers `<!-- backlinks -->`, at the end of
      the page. The build makes it from the key, and from nothing else.
   In the same way it makes "In Linear", between the markers
   `<!-- linear -->`, from the key `x-<producer>-linear`. scripts/linear.py
   writes that key.
2. `index.md` in the bundle root (only between the markers `<!-- catalog -->`),
   in each kind, and in the directory of each page that has one.
3. The table of bindings in AGENTS.md, between the markers `<!-- bindings -->`,
   from wiki.yaml.

No person and no agent writes between these markers.
"""
import os
import re
import sys

import ctx

BACK = re.compile(r"\n*<!-- (backlinks|linear) -->.*?<!-- /\1 -->\n?", re.S)
CATALOG = re.compile(r"<!-- catalog -->.*?<!-- /catalog -->", re.S)
BINDINGS = re.compile(r"<!-- bindings -->.*?<!-- /bindings -->", re.S)
GROUPS = [("world", "The world"), ("inquiry", "The inquiry"), ("work", "The work, in the words of Linear"),
          ("made", "What the work makes"), ("upkeep", "Upkeep"), ("instance", "Kinds of this instance")]


def label(kind):
    return kind.replace("-", " ").capitalize()


def title_of(path, pages):
    front = pages[path][0]
    return str(front.get("title") or os.path.basename(path)[:-3])


def line(title, target, description):
    description = " ".join(str(description or "").split())
    return f"* [{title}]({target})" + (f" - {description}" if description else "")


def body_blocks(front, path, pages, cfg):
    """The derived blocks of the body of a page, from its frontmatter only."""
    here, out = os.path.dirname(path), ""

    def ref(item):
        page = str(item.get("page") or "").lstrip("/")
        return f"[{item['name']}]({os.path.relpath(page, here)})" if page in pages else f"[{item['name']}]({item['url']})"

    linear = front.get(ctx.derived_key(cfg, "linear"))
    if isinstance(linear, dict):
        rows = [f"- {word.capitalize()}: " + ", ".join(ref(item) for item in linear[word])
                for word in ("initiatives", "projects") if linear.get(word)]
        if linear.get("milestones"):
            rows.append("- Milestones: " + ", ".join(
                str(m["name"]) + (f" ({m['date']})" if m.get("date") else "") for m in linear["milestones"]))
        if rows:
            out += "\n<!-- linear -->\n## In Linear\n\n" + "\n".join(rows) + "\n<!-- /linear -->\n"
    linked = front.get(ctx.derived_key(cfg, "linked-from"))
    if isinstance(linked, list) and linked:
        linked = [str(p).lstrip("/") for p in linked]  # a path from the bundle root, in the form of OKF
        name = lambda p: title_of(p, pages) if p in pages else p
        items = "\n".join(f"- [{name(p)}]({os.path.relpath(p, here)})"
                          for p in sorted(linked, key=lambda p: (name(p).lower(), p)))
        out += f"\n<!-- backlinks -->\n## Linked from\n\n{items}\n<!-- /backlinks -->\n"
    return out


def render(cfg):
    """Return each derived file: path below ROOT -> the text that it must have."""
    bundle = cfg["bundle"]
    pages = ctx.concepts(cfg)
    out = {}

    # 1. The reverse links.
    back = {path: set() for path in pages}
    for path, (front, body, *_rest) in pages.items():
        targets = [target for target, _ in ctx.links(ctx.prose(BACK.sub("\n", body)))] + ctx.path_fields(front)
        for target in targets:
            resolved = ctx.resolve(path, target, cfg)
            if resolved in pages and resolved != path:
                back[resolved].add(path)
    for path in pages:
        full = os.path.join(ctx.ROOT, bundle, path)
        text = open(full, encoding="utf-8").read()
        # First the structured form, in the frontmatter. Then the body, from the frontmatter.
        text = ctx.set_front(text, ctx.derived_key(cfg, "linked-from"), [f"  - /{p}" for p in sorted(back[path])])
        new = BACK.sub("\n", text).rstrip() + "\n" + body_blocks(ctx.front_of(text), path, pages, cfg)
        out[os.path.join(bundle, path)] = new

    # 2. The indexes.
    by_kind = {kind: [] for kind in cfg["kinds"]}
    for path, (_front, _body, role, kind, _slug) in pages.items():
        if role == "page":
            by_kind[kind].append(path)
    catalog = ["<!-- catalog -->"]
    for group, heading in GROUPS:
        kinds = [k for k, v in cfg["kinds"].items()
                 if (("instance" if v.get("instance") else v.get("group")) == group)]
        if not kinds:
            continue
        catalog += [f"# {heading}", ""]
        catalog += [line(label(k), f"{k}/", f"{cfg['kinds'][k]['holds']} ({len(by_kind[k])})") for k in kinds]
        catalog.append("")
    catalog.append("<!-- /catalog -->")
    root_index = os.path.join(bundle, "index.md")
    out[root_index] = CATALOG.sub(lambda _: "\n".join(catalog), open(os.path.join(ctx.ROOT, root_index), encoding="utf-8").read())

    for kind, paths in by_kind.items():
        current = [p for p in paths if pages[p][0].get("status") != "deprecated"]
        old = [p for p in paths if pages[p][0].get("status") == "deprecated"]
        text = [f"# {label(kind)}", ""]
        for path in sorted(current, key=lambda p: (title_of(p, pages).lower(), p)):
            text.append(line(title_of(path, pages), os.path.relpath(path, kind), pages[path][0].get("description")))
        if old:
            text += ["", "# Deprecated", ""]
            text += [line(title_of(p, pages), os.path.relpath(p, kind), pages[p][0].get("description")) for p in sorted(old)]
        out[os.path.join(bundle, kind, "index.md")] = "\n".join(text).rstrip() + "\n"

    for path, (front, _body, role, kind, slug) in pages.items():
        if role != "page" or path.count("/") != 2:
            continue
        directory = os.path.join(bundle, kind, slug)
        text = [f"# {title_of(path, pages)}", "", line(title_of(path, pages), slug + ".md", front.get("description"))]
        for name in ctx.files(directory):
            inner = os.path.relpath(name, directory)
            if inner in (slug + ".md", "index.md"):
                continue
            other = os.path.relpath(name, bundle)
            if other in pages:
                text.append(line(title_of(other, pages), inner, pages[other][0].get("description")))
            else:
                text.append(line(inner, inner, "File"))
        out[os.path.join(directory, "index.md")] = "\n".join(text) + "\n"

    # 3. The table of bindings in AGENTS.md.
    agents = os.path.join(ctx.ROOT, "AGENTS.md")
    if os.path.isfile(agents):
        added = [f"`{k}/` ({v['holds']})" for k, v in cfg["kinds"].items() if v.get("instance")]
        rows = [
            "<!-- bindings -->",
            "| Binding | Value |",
            "|---|---|",
            f"| Title | {cfg['title']} |",
            f"| Subject | {cfg['description']} |",
            f"| Owner | {cfg['owner_name']}, the actor `{cfg['owner']}` |",
            f"| Bundle | [`{bundle}/`]({bundle}/index.md) |",
            f"| Extension keys | `x-{cfg['producer']}-<name>` |",
            f"| Linear workspace | `{cfg['linear']['workspace']}` |",
            f"| Kinds that this instance added | {', '.join(added) if added else 'None'} |",
            "<!-- /bindings -->",
        ]
        out["AGENTS.md"] = BINDINGS.sub(lambda _: "\n".join(rows), open(agents, encoding="utf-8").read())
    return out


def main(argv):
    cfg = ctx.config()
    stale = []
    for path, text in sorted(render(cfg).items()):
        full = os.path.join(ctx.ROOT, path)
        old = open(full, encoding="utf-8").read() if os.path.isfile(full) else None
        if old == text:
            continue
        stale.append(path)
        if "--check" not in argv:
            os.makedirs(os.path.dirname(full), exist_ok=True)  # a kind with no page yet
            with open(full, "w", encoding="utf-8") as handle:
                handle.write(text)
    if "--check" in argv:
        for path in stale:
            print(f"NOT CURRENT {path}. Run: python3 scripts/build.py")
        print(f"{len(stale)} derived files are not current")
        return 1 if stale else 0
    print(f"{len(stale)} derived files written")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
