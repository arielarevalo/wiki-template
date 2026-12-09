#!/usr/bin/env python3
"""Keep the pages of `initiatives/` and `projects/` and the objects of Linear in agreement.

  python3 scripts/linear.py mint initiative|project SLUG --title "..." --description "..." --by ACTOR
  python3 scripts/linear.py bind initiative|project SLUG
  python3 scripts/linear.py link PROJECT_SLUG INITIATIVE_SLUG
  python3 scripts/linear.py sync
  python3 scripts/linear.py check

Linear is the source of truth for the work: what is to do, its order and its
state. A Linear object is thin. Its thick side is a page of the bundle.

mint   Makes the two halves together. It makes the object in Linear, then the
       page with the URL of the object in `resource`, then a link in Linear
       back to the page. Never make one half by hand.
bind   For a page that is there with no object, and says so in
       `x-<producer>-unbound`. It makes the object in Linear from the title
       and the description of the page, and puts its URL in `resource`.
link   Puts a project in an initiative, in Linear. Then run sync.
sync   Reads the structure from Linear and writes it in the frontmatter of
       each bound page, in the key `x-<producer>-linear`: the initiatives of
       a project, its milestones, the projects of an initiative. Then it runs
       the build, which makes the block "In Linear" of the body from the key.
       It writes no state, because a state changes too frequently for a file.
check  Fails when the object of a page is not in Linear, when an initiative or
       a project of the workspace has no page, and when a key of sync is
       not current. A page with the tag `example` is not compared with Linear.

The commands need the environment variable LINEAR_API_KEY, a personal API key
of the Linear workspace. With no key, `check` passes with a notice: the form
of each binding is checked by scripts/check.py. Never write the key in a file.
"""
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

import build
import ctx
import new

API = "https://api.linear.app/graphql"
KIND_OF = {"initiative": "initiatives", "project": "projects"}


def gql(query, variables=None):
    key = os.environ.get("LINEAR_API_KEY")
    if not key:
        raise SystemExit("linear.py: no LINEAR_API_KEY in the environment")
    request = urllib.request.Request(API, data=json.dumps({"query": query, "variables": variables or {}}).encode(),
                                     headers={"Content-Type": "application/json", "Authorization": key})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            reply = json.load(response)
    except urllib.error.HTTPError as error:
        raise SystemExit(f"linear.py: Linear answered {error.code}: {error.read().decode()[:300]}")
    if reply.get("errors"):
        raise SystemExit(f"linear.py: {reply['errors'][0].get('message')}")
    return reply["data"]


def every(field, inner):
    """Each node of a root connection of Linear, through each page of results."""
    nodes, cursor = [], None
    while True:
        data = gql(f"query($after: String) {{ {field}(first: 50, after: $after) "
                   f"{{ nodes {{ {inner} }} pageInfo {{ hasNextPage endCursor }} }} }}", {"after": cursor})[field]
        nodes += data["nodes"]
        if not data["pageInfo"]["hasNextPage"]:
            return nodes
        cursor = data["pageInfo"]["endCursor"]


def structure():
    # Linear refuses a query that is too complex, so each inner list has a limit.
    initiatives = every("initiatives", "id name url slugId projects(first: 50) { nodes { id } }")
    projects = every("projects", "id name url slugId initiatives(first: 25) { nodes { id } } "
                                 "projectMilestones(first: 25) { nodes { name targetDate } }")
    return initiatives, projects


def page_url(path):
    remote = subprocess.run(["git", "-C", ctx.ROOT, "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    match = re.search(r"github\.com[:/](.+?)(\.git)?$", remote)
    return f"https://github.com/{match.group(1)}/blob/main/{path}" if match else path


def bound(cfg):
    """Each page that is bound to Linear: path below the bundle root -> (kind, frontmatter)."""
    out = {}
    for path, (front, _body, role, kind, _slug) in ctx.concepts(cfg).items():
        if front.get(f"x-{cfg['producer']}-unbound"):
            continue  # the page says that it has no object yet
        if role == "page" and cfg["kinds"][kind].get("linear") and front.get("status") != "deprecated":
            out[path] = (kind, front)
    return out


def match(front, objects):
    resource = str(front.get("resource") or "")
    for item in objects:
        if resource == item["url"] or (item.get("slugId") and resource.endswith(item["slugId"])):
            return item
    return None


def blocks(cfg):
    """The lines of the key of each bound page, and each problem. Returns (path -> lines, errors)."""
    initiatives, projects = structure()
    pages = bound(cfg)
    errors, out, page_of = [], {}, {}
    for path, (kind, front) in pages.items():
        if "example" in (front.get("tags") or []):
            continue
        item = match(front, initiatives if kind == "initiatives" else projects)
        if item is None:
            errors.append(f"{cfg['bundle']}/{path}: the Linear object of `resource` is not in the workspace")
        else:
            page_of[item["id"]] = path
    for label, objects in (("initiative", initiatives), ("project", projects)):
        for item in objects:
            if item["id"] not in page_of:
                errors.append(f"The Linear {label} \"{item['name']}\" ({item['url']}) has no page. "
                              f"Make it with scripts/new.py and `--resource`, or remove the object")

    def ref(identifier, objects):
        item = next(o for o in objects if o["id"] == identifier)
        out = {"name": item["name"], "url": item["url"]}
        if identifier in page_of:
            out["page"] = "/" + page_of[identifier]  # from the bundle root, in the form of OKF
        return out

    def lines(data):
        """The YAML lines of the key. One object on each line, which is also JSON."""
        rows = []
        for word in ("initiatives", "projects", "milestones"):
            if data.get(word):
                rows.append(f"  {word}:")
                rows += ["    - " + json.dumps(item, ensure_ascii=False) for item in data[word]]
        return rows

    by_name = lambda item: item["name"].lower()
    for item in initiatives:
        path = page_of.get(item["id"])
        if path:
            out[path] = lines({"projects": sorted((ref(p["id"], projects) for p in item["projects"]["nodes"]), key=by_name)})
    for item in projects:
        path = page_of.get(item["id"])
        if path:
            stones = [dict(name=m["name"], **({"date": m["targetDate"]} if m.get("targetDate") else {}))
                      for m in item["projectMilestones"]["nodes"]]
            out[path] = lines({"initiatives": sorted((ref(i["id"], initiatives) for i in item["initiatives"]["nodes"]),
                                                     key=by_name), "milestones": stones})
    return out, errors


def sync(cfg, write=True):
    """Write the key of each bound page. Returns the pages whose key was not current, and each problem."""
    found, errors = blocks(cfg)
    stale = []
    for path, rows in found.items():
        full = os.path.join(ctx.bundle_dir(cfg), path)
        old = open(full, encoding="utf-8").read()
        text = ctx.set_front(old, ctx.derived_key(cfg, "linear"), rows)
        if text != old:
            stale.append(path)
            if write:
                with open(full, "w", encoding="utf-8") as handle:
                    handle.write(text)
    if write and stale:
        build.main([])  # the body block "In Linear" is made from the key
    return stale, errors


def make(kind_word, title, description):
    """Make the object in Linear. Returns its id and its URL."""
    payload = {"name": title[:80], "description": description[:255]}
    if kind_word == "initiative":
        return gql("mutation($input: InitiativeCreateInput!) { initiativeCreate(input: $input) "
                   "{ initiative { id url } } }", {"input": payload})["initiativeCreate"]["initiative"]
    # Linear puts each project in a team. This repository does not use teams, so it takes the first one.
    teams = gql("{ teams(first: 1) { nodes { id } } }")["teams"]["nodes"]
    if not teams:
        raise SystemExit("linear.py: the workspace has no team. Linear needs one for a project")
    payload["teamIds"] = [teams[0]["id"]]
    return gql("mutation($input: ProjectCreateInput!) { projectCreate(input: $input) "
               "{ project { id url } } }", {"input": payload})["projectCreate"]["project"]


def back_link(kind_word, item, path):
    gql("mutation($input: EntityExternalLinkCreateInput!) { entityExternalLinkCreate(input: $input) { success } }",
        {"input": {"label": "Page in the wiki", "url": page_url(path), kind_word + "Id": item["id"]}})


def mint(kind_word, slug, opts, cfg):
    kind = KIND_OF[kind_word]
    if os.path.exists(os.path.join(ctx.bundle_dir(cfg), kind, slug + ".md")):
        raise SystemExit(f"linear.py: `{kind}/{slug}` is there")
    by = opts.get("by") or os.environ.get("WIKI_ACTOR")
    if not by or "title" not in opts or "description" not in opts:
        raise SystemExit("linear.py: mint needs --title, --description and --by")
    item = make(kind_word, opts["title"], opts["description"])
    path = new.create(kind, slug, opts["title"], opts["description"], by, resource=item["url"], cfg=cfg)
    back_link(kind_word, item, path)
    print(f"{path} <-> {item['url']}")


def bind(kind_word, slug, cfg):
    kind, key = KIND_OF[kind_word], f"x-{cfg['producer']}-unbound"
    found = [(path, front) for path, (front, _b, role, k, s) in ctx.concepts(cfg).items()
             if role == "page" and k == kind and s == slug]
    if not found:
        raise SystemExit(f"linear.py: no page `{kind}/{slug}`")
    path, front = found[0]
    if not front.get(key) or str(front.get("resource") or "").startswith("https://linear.app/"):
        raise SystemExit(f"linear.py: `{kind}/{slug}` does not state `{key}`, or it has an object")
    item = make(kind_word, str(front["title"]), str(front.get("description") or front["title"]))
    full = os.path.join(ctx.bundle_dir(cfg), path)
    text = open(full, encoding="utf-8").read()
    head, rest = text.split("\n---\n", 1)
    lines = [line for line in head.split("\n") if not line.startswith((key + ":", "resource:"))]
    lines.append(f"resource: {item['url']}")
    with open(full, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n---\n" + rest)
    relative = os.path.join(cfg["bundle"], path)
    back_link(kind_word, item, relative)
    print(f"{relative} <-> {item['url']}")


def link(project_slug, initiative_slug, cfg):
    initiatives, projects = structure()
    pages = bound(cfg)

    def find(kind, slug, objects):
        front = pages.get(f"{kind}/{slug}.md", (None, None))[1]
        item = match(front, objects) if front else None
        if item is None:
            raise SystemExit(f"linear.py: `{kind}/{slug}` is not a page with an object in Linear")
        return item

    project, initiative = find("projects", project_slug, projects), find("initiatives", initiative_slug, initiatives)
    gql("mutation($input: InitiativeToProjectCreateInput!) { initiativeToProjectCreate(input: $input) { success } }",
        {"input": {"initiativeId": initiative["id"], "projectId": project["id"]}})
    print(f"{project['name']} is in {initiative['name']}. Run: python3 scripts/linear.py sync")


def main(argv):
    cfg = ctx.config()
    opts, _flags, rest = new.options(argv)
    command = rest[0] if rest else ""
    if command == "check":
        if not os.environ.get("LINEAR_API_KEY"):
            print("NOTICE no LINEAR_API_KEY: the pages were not compared with Linear")
            return 0
        stale, errors = sync(cfg, write=False)
        errors += [f"{cfg['bundle']}/{path}: the key of Linear is not current. Run: python3 scripts/linear.py sync"
                   for path in stale]
        for line in errors:
            print("ERROR", line)
        print(f"{len(bound(cfg))} bound pages, {len(errors)} errors")
        return 1 if errors else 0
    if command == "sync":
        stale, errors = sync(cfg)
        for line in errors:
            print("ERROR", line)
        print(f"{len(stale)} pages written, {len(errors)} errors")
        return 1 if errors else 0
    if command == "mint" and len(rest) == 3 and rest[1] in KIND_OF:
        mint(rest[1], rest[2], opts, cfg)
        return 0
    if command == "bind" and len(rest) == 3 and rest[1] in KIND_OF:
        bind(rest[1], rest[2], cfg)
        return 0
    if command == "link" and len(rest) == 3:
        link(rest[1], rest[2], cfg)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
