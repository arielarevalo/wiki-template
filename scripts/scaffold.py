#!/usr/bin/env python3
"""Give a project repository its link to this wiki.

  python3 scripts/scaffold.py PROJECT_DIR [--page projects/SLUG.md]

PROJECT_DIR is the working copy of a different repository: the repository of
one project. --page is the page of that project in this wiki, below the bundle
root.

A project does not extend this wiki and holds no copy of it. The command
writes three things in the project, and the project commits them:

1. `.claude/wiki/`: a hook that gets this wiki into a cache at the start of
   each session, a command that sends a capture to the inbox of this wiki,
   and `wiki.json`, which names this wiki.
2. `.claude/settings.json`: the hook, and the official `okf` plugin, which has
   the `okf-consume` skill. The command keeps each other setting of the file.
3. `AGENTS.md`: a short block, between the markers `<!-- wiki -->`, that says
   where facts live. Each session of the project loads it.

Run it again to bring a project up to date. It needs no package.
"""
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCK = re.compile(r"<!-- wiki -->.*?<!-- /wiki -->\n?", re.S)
COMMAND = 'python3 "$CLAUDE_PROJECT_DIR"/.claude/wiki/fetch.py'


def setting(name):
    text = open(os.path.join(ROOT, "kinds.yaml"), encoding="utf-8").read()
    return re.search(rf"^{name}:\s*\"?([^\"#\n]+?)\"?\s*(#.*)?$", text, re.M).group(1).strip()


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    page = argv[argv.index("--page") + 1] if "--page" in argv else None
    if len(args) != (2 if page else 1):
        print(__doc__)
        return 2
    target = os.path.abspath(args[0])
    if not os.path.isdir(target) or os.path.samefile(target, ROOT):
        raise SystemExit("scaffold.py: PROJECT_DIR must be the directory of a different repository")
    remote = subprocess.run(["git", "-C", ROOT, "remote", "get-url", "origin"], capture_output=True, text=True).stdout
    match = re.search(r"github\.com[:/](.+?)(\.git)?\s*$", remote)
    if not match:
        raise SystemExit("scaffold.py: this wiki has no GitHub remote named origin")
    repo, bundle = match.group(1), setting("bundle")
    if page and not os.path.isfile(os.path.join(ROOT, bundle, page)):
        raise SystemExit(f"scaffold.py: no page {bundle}/{page} in this wiki. Mint it first")

    wiki_dir = os.path.join(target, ".claude", "wiki")
    os.makedirs(wiki_dir, exist_ok=True)
    for name in ("fetch.py", "capture.py"):
        shutil.copy(os.path.join(ROOT, "scaffold", name), os.path.join(wiki_dir, name))
    with open(os.path.join(wiki_dir, "wiki.json"), "w", encoding="utf-8") as handle:
        json.dump({"repo": repo, "bundle": bundle, "page": page}, handle, indent=2)
        handle.write("\n")

    path = os.path.join(target, ".claude", "settings.json")
    settings = json.load(open(path, encoding="utf-8")) if os.path.isfile(path) else {}
    starts = settings.setdefault("hooks", {}).setdefault("SessionStart", [])
    if not any(h.get("command") == COMMAND for group in starts for h in group.get("hooks", [])):
        starts.append({"hooks": [{"type": "command", "command": COMMAND, "timeout": 120,
                                  "statusMessage": "Getting the wiki"}]})
    settings.setdefault("extraKnownMarketplaces", {})["open-knowledge-format"] = {
        "source": {"source": "github", "repo": "open-knowledge-format/open-knowledge-format"}}
    settings.setdefault("enabledPlugins", {})["okf@open-knowledge-format"] = True
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(settings, handle, indent=2)
        handle.write("\n")

    block = "\n".join([
        "<!-- wiki -->",
        "## The wiki",
        "",
        f"Facts about the world, about the owner and about the inquiry are in the wiki, `{repo}`. They are not here.",
        "",
        "- At the start of a session, a hook puts the wiki in a cache and states its path. Read it there, with your "
        "file tools. It is read-only.",
        *([f"- The page of this project in the wiki is `{bundle}/{page}`. Read it first."] if page else []),
        "- This repository holds only what nothing outside this project would cite. Do not copy a page of the wiki "
        "here. Link to it by its path in the wiki.",
        "- When you learn a fact that the wiki must have, send it: `python3 .claude/wiki/capture.py SLUG < file`.",
        "- The work of this project is tracked in Linear, not in a file.",
        "<!-- /wiki -->",
        "",
    ])
    agents = os.path.join(target, "AGENTS.md")
    text = open(agents, encoding="utf-8").read() if os.path.isfile(agents) else f"# {os.path.basename(target)}\n\n"
    text = BLOCK.sub(lambda _: block, text) if BLOCK.search(text) else text.rstrip() + "\n\n" + block
    with open(agents, "w", encoding="utf-8") as handle:
        handle.write(text)
    print(f"{target}: .claude/wiki/, .claude/settings.json and AGENTS.md written. The wiki is {repo}. Commit them there.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
