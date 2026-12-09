#!/usr/bin/env python3
"""Send the wiki something that this project learned: one file for its inbox, as a pull request.

  python3 .claude/wiki/capture.py SLUG < file
  python3 .claude/wiki/capture.py SLUG "the text"

SLUG is lower case words with hyphens. The text is Markdown: the fact, where
it comes from, and which page of the wiki it is for, if you know it.

The command writes nothing on this machine. It uses the GitHub login of the
machine to make a branch in the wiki, to add `inbox/<date>-<slug>.md` there,
and to open a pull request. A session in the wiki ingests the file later.
Never write a credential value in the text.
"""
import base64
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def gh(*args, data=None):
    done = subprocess.run(["gh", *args], input=data, capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(f"capture.py: gh {' '.join(args[:3])} failed: {done.stderr.strip()[:300]}")
    return done.stdout


def main(argv):
    if not argv or not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", argv[0]):
        print(__doc__)
        return 2
    slug = argv[0]
    text = argv[1] if len(argv) > 1 else sys.stdin.read()
    if not text.strip():
        raise SystemExit("capture.py: no text")
    cfg = json.load(open(os.path.join(HERE, "wiki.json"), encoding="utf-8"))
    repo = cfg["repo"]
    origin = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    now = datetime.datetime.now(datetime.timezone.utc)
    name = f"{now:%Y-%m-%d-%H%M}-{slug}"
    body = f"From the project {origin or os.path.basename(os.getcwd())}, {now:%Y-%m-%dT%H:%MZ}.\n\n{text.strip()}\n"

    default = json.loads(gh("api", f"repos/{repo}"))["default_branch"]
    sha = json.loads(gh("api", f"repos/{repo}/git/ref/heads/{default}"))["object"]["sha"]
    branch = f"inbox/{name}"
    gh("api", "-X", "POST", f"repos/{repo}/git/refs", "--input", "-",
       data=json.dumps({"ref": f"refs/heads/{branch}", "sha": sha}))
    gh("api", "-X", "PUT", f"repos/{repo}/contents/inbox/{name}.md", "--input", "-",
       data=json.dumps({"message": f"Inbox: {slug}", "branch": branch,
                        "content": base64.b64encode(body.encode()).decode()}))
    url = gh("pr", "create", "--repo", repo, "--head", branch, "--base", default, "--title", f"Inbox: {slug}",
             "--body", "A capture from a project. Ingest the file, then delete it.").strip()
    print(url)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
