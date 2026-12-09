#!/usr/bin/env python3
"""A SessionStart hook of a project: put the wiki within reach of the agent.

A project holds only what nothing outside the project would cite. Each fact
about the world is in the wiki, a different repository. This hook gets the
wiki into a cache directory with the GitHub login of the machine, and tells
the agent where it is. The agent then reads it with its file tools.

The cache is not state. Delete it, and the next session makes it again. No
person and no agent writes in it. `.claude/wiki/wiki.json` names the wiki.

The hook never stops a session. When it cannot get the wiki, it says so, and
it names the way to read one file with `gh`.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_INDEX = 6000


def run(*args, timeout=90):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)


def fetch(repo, cache):
    """Make the cache equal to the default branch of the wiki. Return an error text, or None."""
    if os.path.isdir(os.path.join(cache, ".git")):
        done = run("git", "-C", cache, "fetch", "--quiet", "--depth", "1", "origin", "HEAD")
        if done.returncode == 0:
            done = run("git", "-C", cache, "reset", "--quiet", "--hard", "FETCH_HEAD")
        return done.stderr.strip()[:300] if done.returncode else None
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    done = run("gh", "repo", "clone", repo, cache, "--", "--quiet", "--depth", "1")
    return done.stderr.strip()[:300] if done.returncode else None


def main():
    json.load(sys.stdin)
    cfg = json.load(open(os.path.join(HERE, "wiki.json"), encoding="utf-8"))
    repo, bundle, page = cfg["repo"], cfg["bundle"], cfg.get("page")
    base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    cache = os.path.join(base, "wiki", repo.replace("/", "--"))
    try:
        error = fetch(repo, cache)
    except (OSError, subprocess.TimeoutExpired) as problem:
        error = f"{type(problem).__name__}: {problem}"
    root = os.path.join(cache, bundle)
    if not os.path.isfile(os.path.join(root, "index.md")):
        text = (f"The wiki `{repo}` is not available in this session ({error or 'no index.md'}). Facts about the world "
                f"are there, not in this repository. To read one file: `gh api repos/{repo}/contents/{bundle}/index.md "
                f"-H 'Accept: application/vnd.github.raw'`. Start at that index.")
    else:
        when = run("git", "-C", cache, "log", "-1", "--format=%cI").stdout.strip()
        lines = [
            f"The wiki `{repo}` is at `{root}`, as of its commit of {when}"
            + (f" (the fetch of this session failed: {error}; this is an older copy)." if error else "."),
            "Each fact about the world, about the owner and about the inquiry is there. This repository holds only "
            "what nothing outside this project would cite. Do not copy a page of the wiki into this repository.",
            "Read it with your file tools: open `index.md`, then the `index.md` of a kind, then the page. Search with "
            "grep. The block \"Linked from\" at the end of a page has its reverse links. The `okf-consume` skill, if "
            "it is installed, reports the trust and the freshness of each page that you use.",
            "Never write in that directory. To send the wiki a fact that you learned here, run "
            "`python3 .claude/wiki/capture.py SLUG < file`. It opens a pull request that adds the file to the inbox "
            "of the wiki.",
        ]
        if page:
            lines.append(f"The page of this project is `{os.path.join(root, page)}`. Read it first.")
        index = open(os.path.join(root, "index.md"), encoding="utf-8").read()
        if len(index) <= MAX_INDEX:
            lines.append("The root index of the wiki:\n\n" + index)
        text = "\n".join(lines)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # a fault of this hook must not stop a session
        print(f"wiki fetch: {type(error).__name__}: {error}", file=sys.stderr)
    sys.exit(0)
